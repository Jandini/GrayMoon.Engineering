#!/usr/bin/env python3
"""Deterministic, local engineering records and provisioning. No Git mutations or AI calls."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
SHA = re.compile(r"[0-9a-f]{40,64}\Z")
STATES = {
    "draft": {"awaiting-approval", "abandoned"},
    "awaiting-approval": {"approved", "draft", "abandoned"},
    "approved": {"implementing", "awaiting-approval", "abandoned"},
    "implementing": {"reviewing", "awaiting-approval", "blocked"},
    "reviewing": {"implementing", "verifying", "awaiting-approval", "blocked"},
    "verifying": {"implementing", "reconciling", "blocked", "awaiting-approval"},
    "reconciling": {"implementing", "ready-for-integration", "blocked", "awaiting-approval"},
    "ready-for-integration": {"reconciling", "integrating", "awaiting-approval", "blocked"},
    "integrating": {"partially-integrated", "delivered", "blocked"},
    "partially-integrated": {"integrating", "blocked"},
    "blocked": {"implementing", "reviewing", "verifying", "reconciling", "awaiting-approval", "integrating", "partially-integrated"},
    "delivered": set(), "abandoned": set()
}
GATES = ("spec-review", "technical-review", "tests", "build", "ci",
         "native-aot", "architecture", "decisions", "document-disposition", "upstream")
# Gates with genuinely context-dependent applicability; not a blanket waiver.
OPTIONAL_GATES = {"ci", "native-aot", "decisions"}
MODEL = {"opus", "sonnet", "haiku", "inherit"}

class Invalid(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise Invalid(message)

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")

def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()

def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

def safe(root, relative):
    root = Path(root).resolve()
    relative = Path(relative)
    require(not relative.is_absolute() and ".." not in relative.parts and bool(relative.parts), "unsafe relative path")
    p = root
    for part in relative.parts:
        p = p / part
        require(not p.is_symlink(), f"symlink not allowed: {p}")
    require(p.resolve().is_relative_to(root), "path escapes root")
    return p

def atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

@contextmanager
def lock(path):
    path = Path(path)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise Invalid(f"lock exists: {path}; inspect owner and recovery before removing")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(str(os.getpid()))
        yield
    finally:
        path.unlink()

def git_read(root, *args):
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                           text=True, timeout=20, check=False, env={**os.environ,"GIT_OPTIONAL_LOCKS":"0"})
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None

def scan_project(path, repo_root):
    # Static XML only: no imports, scripts, builds or evaluated claims.
    require(not path.is_symlink(), f"symlink project: {path}")
    result = {"path": path.relative_to(repo_root).as_posix(), "properties": {}, "references": []}
    try:
        if path.stat().st_size > 2_000_000:
            raise Invalid("project too large")
        node = ET.parse(path).getroot()
        for e in node.iter():
            name = e.tag.rsplit("}", 1)[-1]
            if name in {"TargetFramework", "TargetFrameworks", "PublishAot", "IsAotCompatible", "RuntimeIdentifier", "RuntimeIdentifiers"}:
                result["properties"].setdefault(name, []).append((e.text or "").strip())
            if name in {"ProjectReference", "PackageReference"}:
                result["references"].append({"kind": name, "include": e.attrib.get("Include", ""), "version": e.attrib.get("Version", "")})
    except (ET.ParseError, OSError, Invalid) as e:
        result["error"] = str(e)
    return result

def inventory(workspace):
    workspace = Path(workspace).resolve()
    manifest = safe(workspace, "graymoon.json")
    require(manifest.is_file(), "graymoon.json required for static inventory; use MCP/read-only discovery for other layouts")
    m = read(manifest)
    require(isinstance(m.get("repositories"), list), "repositories must be a list")
    result = {"schemaVersion": 1, "workspace": str(workspace), "manifestSha": file_hash(manifest),
              "graphConfigPresent": safe(workspace,"codegraph.json").exists(),
              "graphIndexPresent": safe(workspace,".codegraph/codegraph.db").is_file(),
              "graphReadiness": "unverified", "repositories": [], "excluded": [],
              "limitations": ["Static project XML; verify effective MSBuild, CI, graph freshness and MCP context."]}
    names = set()
    for row in m["repositories"]:
        name = row["name"]
        require(isinstance(name, str) and name not in {"",".",".."} and "/" not in name and "\\" not in name, "invalid repository name")
        require(name.casefold() not in names, "duplicate repository name")
        names.add(name.casefold())
        url = str(row.get("repositoryUrl","")).rstrip("/").lower()
        if name.casefold() == "graymoon.engineering" or url.endswith("/graymoon.engineering.git") or url.endswith("/graymoon.engineering"):
            result["excluded"].append({"name":name,"reason":"engineering foundation"})
            continue
        root = safe(workspace,name)
        r = {"name":name,"reference":bool(row.get("reference",False)),"present":root.is_dir(),
             "revision":None,"dirty":None,"projects":[],"documents":[]}
        if root.is_dir():
            head = git_read(root,"rev-parse","HEAD") if (root/".git").exists() else None
            r["revision"] = head
            status = git_read(root,"status","--porcelain","--untracked-files=normal") if head else None
            r["dirty"] = None if status is None else bool(status)
            for folder, dirs, names_ in os.walk(root, followlinks=False):
                dirs[:] = sorted(d for d in dirs if d not in {".git",".codegraph","bin","obj","node_modules",".vs","packages"} and not (Path(folder)/d).is_symlink())
                for f in sorted(names_):
                    p = Path(folder)/f
                    if p.is_symlink():
                        continue
                    if p.suffix.lower() in {".csproj",".fsproj",".vbproj"}:
                        r["projects"].append(scan_project(p,root))
                    if f in {"AGENTS.md","CLAUDE.md","global.json","Directory.Build.props","Directory.Packages.props"} or ("docs" in p.relative_to(root).parts and p.suffix.lower()==".md"):
                        r["documents"].append(p.relative_to(root).as_posix())
        result["repositories"].append(r)
    return result

def foundation():
    return read(ROOT/"foundation.json")

def managed_source():
    # Include only distributed files, not local drafts or Git metadata.
    paths = [ROOT/"foundation.json",ROOT/"REFRESH.md",ROOT/"UPDATE.md",ROOT/"tools/engineering.py"]
    for folder in ("base","catalogue","schemas","templates","providers"):
        paths.extend(p for p in (ROOT/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return {p.relative_to(ROOT).as_posix():file_hash(p) for p in sorted(paths)}

def validate_foundation():
    f = foundation()
    skills = f["coreSkills"]+f["optionalSkills"]
    require(len(set(skills)) == len(skills), "duplicate skill")
    for s in skills:
        require(SLUG.fullmatch(s), "invalid skill identifier")
        p = safe(ROOT,f"base/skills/{s}/SKILL.md")
        require(p.is_file() and f"name: {s}\n" in p.read_text(encoding="utf-8"),f"missing/invalid skill {s}")
    for id_ in f["agents"]:
        a = read(safe(ROOT,f"base/agents/{id_}.json"))
        require(a["id"] == id_ and a["model"] in MODEL and set(a["skills"]) <= set(skills),f"invalid agent {id_}")
    for id_ in f["workflows"]:
        w = read(safe(ROOT,f"base/workflows/{id_}.json"))
        require(w["id"] == id_ and len({s["id"] for s in w["steps"]})==len(w["steps"]),f"invalid workflow {id_}")
        require(all(s["role"] in f["agents"] for s in w["steps"]),f"unknown role in {id_}")
    dev = read(ROOT/"base/workflows/develop.json")["steps"]
    ids = [s["id"] for s in dev]
    required = ["approve","implement","spec-review","review","verify","reconcile","ready-for-integration","integrate","close"]
    require(all(s in ids for s in required) and [ids.index(s) for s in required] == sorted(ids.index(s) for s in required),"development gate order")
    for s in read(ROOT/"catalogue/catalogue.json")["sources"]:
        require(SHA.fullmatch(s["revision"]) and s["mode"]=="reference-only","invalid catalogue pin")
    return f

def draft(inv):
    f=validate_foundation()
    # Static findings only suggest optional skills. Explicit confirmation needed.
    projects=[p for r in inv["repositories"] for p in r["projects"]]
    props=[p["properties"] for p in projects]
    suggested=[]
    if any("true" in [v.lower() for v in p.get("PublishAot",[])+p.get("IsAotCompatible",[])] for p in props):
        suggested.append("gm-native-aot")
    if any("net11" in v for p in props for v in p.get("TargetFramework",[])+p.get("TargetFrameworks",[])):
        suggested.append("gm-dotnet11")
    return {"schemaVersion":1,"foundationVersion":f["version"],"foundationDigest":digest(managed_source()),
            "inventoryDigest":digest(inv),"manifestSha":inv["manifestSha"],
            "repositories":[{"name":r["name"],"reference":r["reference"],"revision":r["revision"]} for r in inv["repositories"]],
            "providers":["claude","cursor"],"optionalSkills":suggested,
            "models":{a:read(ROOT/f"base/agents/{a}.json")["model"] for a in f["agents"]},
            "tracker":{"provider":"local"},"domains":[],"specializations":[],"workflowExtensions":[],
            "analysis":{"status":"draft","coverage":[],"gaps":inv["limitations"],
                        "graph":"unverified","documentationAudit":"pending"}}

def validate_profile(p):
    f=validate_foundation()
    require(p["schemaVersion"]==1 and p["foundationVersion"]==f["version"],"wrong profile version")
    require(p["foundationDigest"]==digest(managed_source()),"foundation changed; regenerate and approve")
    require(re.fullmatch(r"[0-9a-f]{64}",p["manifestSha"]),"invalid manifest digest")
    require(len(p["providers"])>0 and set(p["providers"])<=set(f["providers"]),"unsupported provider")
    require(set(p["optionalSkills"])<=set(f["optionalSkills"]),"unknown optional skill")
    require(set(p["models"])<=set(f["agents"]) and set(p["models"].values())<=MODEL,"unsupported model or role")
    require(p["tracker"]["provider"] in {"local","github","jira","azure-devops","other"},"unknown tracker")
    require(p["tracker"]["provider"]=="local" or "gm-tracker" in p["optionalSkills"],"tracker skill required")
    names={r["name"] for r in p["repositories"]}
    require(len(names)==len(p["repositories"]),"duplicate repositories")
    for r in p["repositories"]:
        require(isinstance(r["name"],str) and r["name"].casefold()!="graymoon.engineering" and "/" not in r["name"] and "\\" not in r["name"] and r["name"] not in {"",".",".."},"invalid product repository")
        require(r["revision"] is None or SHA.fullmatch(r["revision"]),"invalid repository revision")
    domain_ids=set()
    for d in p["domains"]:
        require(SLUG.fullmatch(d["id"]) and d["id"] not in domain_ids,"duplicate/invalid domain")
        domain_ids.add(d["id"])
        require(d["owner"] in names|{"$workspace"} and d.get("evidence"),"domain owner/evidence required")
        path=Path(d["architecture"])
        require(not path.is_absolute() and ".." not in path.parts and path.parts,"invalid architecture path")
    roles=set(f["agents"])
    selected=set(f["coreSkills"]+p["optionalSkills"])
    for s in p["specializations"]:
        require(SLUG.fullmatch(s["id"]) and s["id"] not in roles,"invalid specialist id")
        require(s["extends"] in f["agents"] and set(s.get("skills",[]))<=selected,"invalid specialist base/skill")
        require(s.get("instructions") and s.get("evidence") and s.get("activation") and s.get("gates"),"specialist evidence, activation and gates required")
        roles.add(s["id"])
    inserts=set()
    for e in p["workflowExtensions"]:
        require(e["workflow"] in f["workflows"] and e["role"] in roles and SLUG.fullmatch(e["id"]),"invalid workflow extension")
        base=read(ROOT/f'base/workflows/{e["workflow"]}.json')
        ids={s["id"] for s in base["steps"]}
        require(e["after"] in ids and e["id"] not in ids and (e["workflow"],e["id"]) not in inserts and e.get("reason"),"invalid workflow extension anchor/id/reason")
        inserts.add((e["workflow"],e["id"]))
    require(p["analysis"]["status"] in {"draft","reviewed"},"invalid analysis state")
    return p

def native_agent(a, provider):
    # YAML scalar values via JSON encoding, compatible with native frontmatter.
    lines=["---",f'name: gm-{a["id"]}',f'description: {json.dumps(a["description"])}']
    if provider=="claude":
        lines.append("model: "+a["model"])
        if a["permissionIntent"]=="read-only":
            lines.append("tools: Read, Grep, Glob")
        lines.append("skills:")
        lines.extend("  - "+s for s in a["skills"])
    else:
        if a["permissionIntent"]=="read-only":
            lines.append("readonly: true")
    lines.extend(["---","",a["instructions"],"","Assigned skills: "+", ".join(a["skills"]),
                  "Permission intent: "+a["permissionIntent"]+". Enforce through native runtime configuration; do not expand your scope.",
                  "Read .engineering/constitution.md and the current feature context."])
    return ("\n".join(lines)+"\n").encode()

def provision_files(p):
    f=foundation()
    files={}
    def put(name,value):
        require(name not in files,f"duplicate managed path {name}")
        files[name]=value
    def copy(source,dest):
        put(dest,safe(ROOT,source).read_bytes())
    for name in ("constitution.md","policies/policies.json"):
        copy("base/"+name,".engineering/"+name)
    for name in ("REFRESH.md","UPDATE.md","foundation.json","catalogue/catalogue.json","tools/engineering.py"):
        copy(name,".engineering/"+name)
    for folder in ("templates","schemas"):
        for path in sorted((ROOT/folder).rglob("*")):
            if path.is_file():
                rel=path.relative_to(ROOT).as_posix()
                copy(rel,".engineering/"+rel)
    selected=f["coreSkills"]+p["optionalSkills"]
    for s in selected:
        source=f"base/skills/{s}/SKILL.md"
        copy(source,f".engineering/skills/{s}/SKILL.md")
        for provider in p["providers"]:
            copy(source,f".{provider}/skills/{s}/SKILL.md")
    agents={}
    for id_ in f["agents"]:
        a=read(ROOT/f"base/agents/{id_}.json")
        a["model"]=p["models"].get(id_,a["model"])
        agents[id_]=a
    for s in p["specializations"]:
        a=dict(agents[s["extends"]])
        a.update(id=s["id"],title=s["id"],description=s["activation"],
                 skills=list(dict.fromkeys(a["skills"]+s.get("skills",[]))),
                 instructions=a["instructions"]+"\n\nSpecialisation:\n"+s["instructions"]+
                 "\nGates: "+json.dumps(s["gates"])+"\nEvidence: "+json.dumps(s["evidence"]))
        agents[a["id"]]=a
    for id_,a in agents.items():
        put(f".engineering/agents/{id_}.json",encoded(a))
        for provider in p["providers"]:
            put(f".{provider}/agents/gm-{id_}.md",native_agent(a,provider))
    for id_ in f["workflows"]:
        w=read(ROOT/f"base/workflows/{id_}.json")
        steps=[]
        for step in w["steps"]:
            steps.append(step)
            for e in p["workflowExtensions"]:
                if e["workflow"]==id_ and e["after"]==step["id"]:
                    steps.append({"id":e["id"],"role":e["role"],"requiresHuman":bool(e.get("requiresHuman",False)),"reason":e["reason"]})
        w["steps"]=steps
        put(f".engineering/workflows/{id_}.json",encoded(w))
    if "cursor" in p["providers"]:
        put(".cursor/rules/gm-engineering.mdc",b"---\ndescription: Workspace engineering governance\nalwaysApply: true\n---\nRead .engineering/constitution.md, profile.json and applicable repository instructions. Use feature-scoped workflows; no unauthorized mutations.\n")
    put(".engineering/profile.json",encoded(p))
    put(".engineering/documentation-map.json",encoded({"domains":p["domains"]}))
    put(".engineering/foundation.lock.json",encoded({"version":f["version"],"profileDigest":digest(p),"foundationDigest":p["foundationDigest"],
        "managed":{n:hashlib.sha256(b).hexdigest() for n,b in sorted(files.items())}}))
    return files

def provision(workspace,p,approval):
    workspace=Path(workspace).resolve()
    validate_profile(p)
    require(digest(p)==approval,"approval digest mismatch")
    require(p["analysis"]["status"]=="reviewed","profile analysis not reviewed")
    require(p["analysis"]["documentationAudit"] in {"reviewed","not-applicable"},"documentation audit incomplete")
    require({r["name"] for r in p["repositories"]}==set(p["analysis"]["coverage"]),"repository coverage incomplete")
    require(file_hash(safe(workspace,"graymoon.json"))==p["manifestSha"],"workspace manifest changed")
    current=inventory(workspace)
    require(digest(current)==p["inventoryDigest"],"inventory changed; review and approve again")
    require({r["name"]:r["revision"] for r in current["repositories"]}=={r["name"]:r["revision"] for r in p["repositories"]},"workspace revision changed")
    files=provision_files(p)
    # Conflict preflight. Exclusive creates prevent overwrite on concurrent modification.
    for n,b in files.items():
        path=safe(workspace,n)
        require(not path.exists() or path.is_file() and path.read_bytes()==b,f"conflict: {n}")
    written=[]
    for n,b in files.items():
        path=safe(workspace,n)
        if path.exists():
            require(path.is_file() and path.read_bytes()==b,f"conflict during provision: {n}")
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as out:
            out.write(b)
        written.append(n)
    return {"written":written,"managedCount":len(files),"profileDigest":digest(p),"note":"Validate actual client discovery and permissions; root instructions are not overwritten."}

def work_root(workspace):
    return safe(workspace,"docs/engineering/work-items")

def new_item(workspace,slug,title):
    require(SLUG.fullmatch(slug),"invalid descriptive slug")
    root=work_root(workspace)
    root.mkdir(parents=True,exist_ok=True)
    target=safe(root,slug)
    target.mkdir()
    record={"schemaVersion":1,"id":str(uuid.uuid4()),"slug":slug,"title":title,"status":"draft","created":now(),
            "externalReferences":[],"repositories":[],"revisions":{},"tasks":[],"approvals":{},"gates":{},"assumptions":[],
            "dispositions":[],"integration":{},"history":[]}
    for name in ("spec.md","design.md","plan.md","delivery.md"):
        shutil.copyfile(ROOT/"templates/work-item"/name,target/name)
    atomic(target/"work-item.json",encoded(record))
    return record

def validate_tasks(tasks):
    ids=[t["id"] for t in tasks]
    require(len(ids)==len(set(ids)),"duplicate task")
    graph={t["id"]:set(t.get("dependsOn",[])) for t in tasks}
    require(all(d<=set(ids) for d in graph.values()),"unknown task dependency")
    remaining={k:set(v) for k,v in graph.items()}
    while remaining:
        ready=[k for k,d in remaining.items() if not d]
        require(ready,"cyclic task graph")
        for k in ready:
            del remaining[k]
        for d in remaining.values():
            d.difference_update(ready)
    done={t["id"] for t in tasks if t.get("status")=="done"}
    for t in tasks:
        require(t.get("status") in {"pending","running","done","blocked","parked"},"invalid task state")
        if t["status"] in {"done","running"}:
            require(graph[t["id"]]<=done,f"task {t['id']} has unfinished dependency")
    return [t["id"] for t in tasks if t["status"]=="pending" and graph[t["id"]]<=done]

def scope_digest(folder):
    return digest({n:file_hash(safe(folder,n)) for n in ("spec.md","design.md")})

def approval_check(folder,r):
    approval=r.get("approvals",{}).get("scope",{})
    require(approval.get("digest")==scope_digest(folder) and approval.get("approvedBy") and approval.get("evidence"),"scope approval missing or stale")
    require(not any(a.get("risk")=="high" and a.get("status") not in {"approved","rejected","resolved"} for a in r.get("assumptions",[])),"unresolved high-risk assumption")
    return approval

def readiness(folder,r):
    approval_check(folder,r)
    validate_tasks(r["tasks"])
    require(r["tasks"] and all(t["status"]=="done" for t in r["tasks"]),"implementation tasks incomplete")
    repositories=r["repositories"]
    require(repositories and len(set(repositories))==len(repositories) and set(repositories)==set(r["revisions"]),"repository/revision coverage incomplete")
    require(all(SHA.fullmatch(v) for v in r["revisions"].values()),"invalid revision")
    for name in GATES:
        g=r["gates"].get(name,{})
        require(g.get("revisions")==r["revisions"] and g.get("evidence"),f"missing or stale {name} evidence")
        require(g.get("status")=="pass" or name in OPTIONAL_GATES and g.get("status")=="not-applicable" and g.get("reason"),f"gate not passed: {name}")
        if name in {"spec-review","technical-review","architecture"}:
            require(g.get("reviewedBy") and g.get("reviewedBy")!=g.get("implementedBy") and g.get("implementedBy"),f"independent review missing: {name}")
    require(r["dispositions"] and all(x.get("path") and x.get("action") in {"promote","retain","retire","not-applicable"} and x.get("evidence") for x in r["dispositions"]),"document dispositions missing")
    require((folder/"delivery.md").is_file(),"delivery record missing")

def integration_check(r):
    a=r.get("approvals",{}).get("integration",{})
    require(a.get("revisions")==r["revisions"] and a.get("approvedBy") and a.get("evidence"),"integration authorization missing/stale")

def closure(r):
    integration_check(r)
    for repo in r["repositories"]:
        receipt=r.get("integration",{}).get(repo,{})
        require(receipt.get("status")=="integrated" and receipt.get("sourceRevision")==r["revisions"][repo] and receipt.get("receipt") and SHA.fullmatch(receipt.get("mergedRevision","")),f"integration receipt missing: {repo}")
    require(all(d.get("completed") is True for d in r["dispositions"]),"document dispositions not finalized")
    require(r.get("retentionEvidence"),"retention evidence missing")

def transition(folder,expected,target):
    folder=Path(folder).resolve()
    path=safe(folder,"work-item.json")
    with lock(safe(folder,".state.lock")):
        r=read(path)
        old=r["status"]
        require(old==expected,"state changed; reread")
        require(target in STATES.get(old,set()),f"illegal transition {old} -> {target}")
        if target in {"approved","implementing","reviewing","verifying","reconciling"}:
            approval_check(folder,r)
        if target in {"ready-for-integration","integrating","delivered"}:
            readiness(folder,r)
        if target in {"integrating","delivered"}:
            integration_check(r)
        if target=="delivered":
            closure(r)
        r["status"]=target
        r["history"].append({"from":old,"to":target,"at":now()})
        atomic(path,encoded(r))
    return r

def status(workspace):
    root=work_root(workspace)
    if not root.exists():
        return []
    return [{"slug":r["slug"],"id":r["id"],"title":r["title"],"status":r["status"],
             "readyTasks":validate_tasks(r["tasks"]),"openAssumptions":[a for a in r.get("assumptions",[]) if a.get("status")=="open"]}
            for d in sorted(root.iterdir()) if d.is_dir() and not d.is_symlink()
            for p in [safe(d,"work-item.json")] if p.is_file() for r in [read(p)]]

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    sub.add_parser("validate-foundation")
    a=sub.add_parser("inventory");a.add_argument("--workspace",required=True);a.add_argument("--out",required=True)
    a=sub.add_parser("draft");a.add_argument("--inventory",required=True);a.add_argument("--out",required=True)
    a=sub.add_parser("validate-profile");a.add_argument("--profile",required=True)
    a=sub.add_parser("provision");a.add_argument("--workspace",required=True);a.add_argument("--profile",required=True);a.add_argument("--approval-sha",required=True)
    a=sub.add_parser("new-work-item");a.add_argument("--workspace",required=True);a.add_argument("--slug",required=True);a.add_argument("--title",required=True)
    a=sub.add_parser("status");a.add_argument("--workspace",required=True)
    a=sub.add_parser("transition");a.add_argument("--item",required=True);a.add_argument("--from",dest="expected",required=True);a.add_argument("--to",required=True)
    a=sub.add_parser("scope-digest");a.add_argument("--item",required=True)
    a=sub.add_parser("validate-delivery");a.add_argument("--item",required=True);a.add_argument("--closure",action="store_true")
    args=parser.parse_args(argv)
    try:
        if args.cmd=="validate-foundation":
            f=validate_foundation(); result={"version":f["version"],"skills":len(f["coreSkills"]+f["optionalSkills"]),"agents":len(f["agents"]),"workflows":len(f["workflows"])}
        elif args.cmd=="inventory":
            result=inventory(args.workspace);atomic(args.out,encoded(result))
        elif args.cmd=="draft":
            result=draft(read(args.inventory));atomic(args.out,encoded(result))
        elif args.cmd=="validate-profile":
            p=validate_profile(read(args.profile));result={"digest":digest(p),"managedPaths":sorted(provision_files(p)),"analysis":p["analysis"]}
        elif args.cmd=="provision":
            result=provision(args.workspace,read(args.profile),args.approval_sha)
        elif args.cmd=="new-work-item":
            result=new_item(args.workspace,args.slug,args.title)
        elif args.cmd=="status":
            result=status(args.workspace)
        elif args.cmd=="scope-digest":
            result={"digest":scope_digest(Path(args.item))}
        elif args.cmd=="transition":
            result=transition(args.item,args.expected,args.to)
        else:
            folder=Path(args.item);r=read(safe(folder,"work-item.json"));readiness(folder,r)
            if args.closure: closure(r)
            result={"recordValidation":"passed","note":"Evidence presence validated; independently confirm actual receipts and approvals."}
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0
    except (Invalid,KeyError,TypeError,ValueError,OSError) as e:
        print(f"engineering: {e}",file=sys.stderr)
        return 1

if __name__=="__main__":
    sys.exit(main())
