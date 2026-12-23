#!/usr/bin/env python3
# REFERENCE ONLY. The earlier implementation, kept until it is retired. Nothing in dist/ uses it; do not extend it. It describes a retired model, a merge grant recorded in a file, that contradicts the current rules (docs/git-autonomy.md).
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
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return None

def scan_project(path, repo_root):
    # Static XML only: no imports, scripts, builds or evaluated claims.
    require(not path.is_symlink(), f"symlink project: {path}")
    result = {"path": path.relative_to(repo_root).as_posix(), "properties": {}, "references": [], "digest":file_hash(path)}
    try:
        if path.stat().st_size > 2_000_000:
            raise Invalid("project too large")
        node = ET.parse(path).getroot()
        result["sdk"]=node.attrib.get("Sdk","")
        for e in node.iter():
            name = e.tag.rsplit("}", 1)[-1]
            if name in {"TargetFramework", "TargetFrameworks", "PublishAot", "IsAotCompatible", "RuntimeIdentifier", "RuntimeIdentifiers"}:
                result["properties"].setdefault(name, []).append((e.text or "").strip())
            if name in {"ProjectReference", "PackageReference"}:
                result["references"].append({"kind": name, "include": e.attrib.get("Include", ""), "version": e.attrib.get("Version", "")})
    except (ET.ParseError, OSError, Invalid) as e:
        result["error"] = str(e)
    return result


# Read-only legacy instruction discovery. Fingerprints are not semantic decisions.
INSTRUCTION_NAMES={"agents.md","agents.override.md","claude.md","claude.local.md","gemini.md",".cursorrules",".windsurfrules","copilot-instructions.md"}
INSTRUCTION_DIRS={(".cursor","rules"),(".claude","rules"),(".github","instructions"),(".gemini","rules"),(".windsurf","rules")}
AUDIT_SKIP={".git",".codegraph",".engineering","bin","obj","node_modules",".vs","packages",".venv","__pycache__","dist","build",".idea",".next","vendor"}
def instruction_kind(rel):
    parts=tuple(s.lower() for s in Path(rel).parts)
    if parts[-1] in INSTRUCTION_NAMES: return "instruction"
    if len(parts)>=3 and any(parts[i:i+2] in INSTRUCTION_DIRS for i in range(len(parts)-1)) and parts[-1].endswith((".md",".mdc")): return "scoped-rule"
    if len(parts)>=3 and any(parts[i] in {".claude",".cursor",".agents",".gemini"} and parts[i+1] in {"agents","skills","commands"} for i in range(len(parts)-1)) and parts[-1].endswith(".md"): return "existing-capability"
    return None

def instruction_sections(text):
    title=None; body=[]; result=[]; fence=None
    def flush():
        if title:
            normalized="\n".join(line.rstrip() for line in body).strip()
            if normalized: result.append({"heading":title,"digest":hashlib.sha256(normalized.encode("utf-8")).hexdigest(),"characters":len(normalized)})
    for line in text.splitlines():
        m=re.match(r"^\s*("+chr(96)+r"{3,}|~{3,})",line)
        if m:
            marker=m.group(1)
            if fence is None: fence=marker
            elif marker[0]==fence[0] and len(marker)>=len(fence): fence=None
        if not fence and line.startswith("## "):
            flush();title=line[3:].strip();body=[]
        elif title: body.append(line)
    flush()
    return result

def audit_instructions(workspace,repositories):
    workspace=Path(workspace).resolve()
    root_names={str(r["name"]).casefold() for r in read(safe(workspace,"graymoon.json"))["repositories"]}
    managed=set()
    lockfile=safe(workspace,".engineering/foundation.lock.json")
    if lockfile.is_file(): managed=set(read(lockfile).get("managed",{}))
    scopes=[("$workspace",workspace,False)]+[(r["name"],safe(workspace,r["name"]),r["reference"]) for r in repositories]
    records=[]; unavailable=[]
    for owner,root,reference in scopes:
        if not root.is_dir(): unavailable.append(owner);continue
        for folder,dirs,names in os.walk(root,followlinks=False):
            here=Path(folder)
            dirs[:]=sorted(d for d in dirs if d.lower() not in AUDIT_SKIP and not (here/d).is_symlink()
                           and not (owner=="$workspace" and here==root and d.casefold() in root_names)
                           and not (here/d/".git").exists())
            for name in sorted(names):
                p=here/name;rel=p.relative_to(root).as_posix();kind=instruction_kind(rel)
                if not kind or p.is_symlink(): continue
                if owner=="$workspace" and rel in managed: continue
                record={"owner":owner,"path":rel,"kind":kind,"reference":reference,"sha256":file_hash(p),"bytes":p.stat().st_size}
                if record["bytes"]>1_000_000: record["inspection"]="oversize-review-required"
                else:
                    try:
                        body=p.read_text(encoding="utf-8-sig")
                        record["sections"]=instruction_sections(body) if kind!="existing-capability" else []
                        first=re.search(r"^## ",body,re.M)
                        comparable=body[first.start():] if first else body
                        record["bodyDigest"]=hashlib.sha256(comparable.strip().encode("utf-8")).hexdigest()
                        record["inspection"]="fingerprinted"
                    except UnicodeError: record["inspection"]="encoding-review-required"
                records.append(record)
    records.sort(key=lambda x:(x["owner"],x["path"]))
    groups={}; headings={}; variants={}
    for r in records:
        for s in r.get("sections",[]):
            loc={"owner":r["owner"],"path":r["path"],"heading":s["heading"]}
            key=(s["heading"].casefold(),s["digest"])
            groups.setdefault(key,[]).append(loc)
            headings.setdefault(s["heading"].casefold(),{}).setdefault(s["digest"],[]).append(loc)
        if r["kind"]=="instruction" and Path(r["path"]).name.lower() in {"agents.md","claude.md","gemini.md"}:
            variants.setdefault((r["owner"],Path(r["path"]).parent.as_posix()),[]).append(r)
    duplicates=[{"heading":h,"digest":d,"locations":v} for (h,d),v in sorted(groups.items()) if len(v)>1]
    differences=[{"heading":h,"versions":[{"digest":d,"locations":v} for d,v in sorted(versions.items())]} for h,versions in sorted(headings.items()) if len(versions)>1]
    clients=[{"owner":o,"directory":p,"files":[{"path":r["path"],"digest":r.get("bodyDigest")} for r in rs],"differentBodies":len({r.get("bodyDigest") for r in rs})>1} for (o,p),rs in sorted(variants.items()) if len(rs)>1]
    return {"schemaVersion":1,"files":records,"exactRepeatedSections":duplicates,"sameHeadingDifferentContent":differences,"clientVariants":clients,"unavailableOwners":sorted(unavailable),
            "ownersWithoutRootInstructions":[o for o,_,_ in scopes if o not in unavailable and not any(r["owner"]==o and r["path"].lower() in {"agents.md","claude.md","gemini.md"} for r in records)],
            "limitations":["Exact fingerprints and variation candidates only; semantic review required.","Managed native projections excluded; validate-installed detects drift.","Reference repositories are evidence only; no mutation."]}

def validate_instruction_migration(p,audit):
    expected={(r["owner"],r["path"]):r for r in audit["files"]};actual={}
    for row in p.get("instructionMigration",[]):
        key=(row["owner"],row["path"])
        require(key in expected and key not in actual,"unknown or duplicate instruction disposition")
        source=expected[key]
        require(row["sha256"]==source["sha256"],"stale instruction disposition")
        require(row["action"] in {"retain","consolidate","project","retire","defer"} and row.get("reason"),"instruction disposition needs action and reason")
        if source["reference"]: require(row["action"] in {"retain","defer"},"reference instructions are read-only")
        if row["action"] in {"consolidate","project"}:
            require(row.get("destinationOwner") in {r["name"] for r in p["repositories"] if not r["reference"]}|{"$workspace"} and row.get("destinationPath"),"instruction migration destination required")
            dest=Path(row["destinationPath"])
            require(not dest.is_absolute() and ".." not in dest.parts and bool(dest.parts) and "\\" not in row["destinationPath"],"unsafe instruction destination")
        actual[key]=row
    require(set(actual)==set(expected),"instruction migration coverage incomplete")
    info=p.get("analysis",{}).get("instructionAudit",{})
    require(info.get("status")=="reviewed" and info.get("digest")==digest(audit),"instruction audit review missing or stale")
    if audit["unavailableOwners"]: require(info.get("unavailableDisposition"),"record unavailable-owner disposition")
    return True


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
             "revision":None,"dirty":None,"projects":[],"documents":[],"documentDigests":{}}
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
                        rel=p.relative_to(root).as_posix()
                        r["documents"].append(rel)
                        r["documentDigests"][rel]=file_hash(p)
        result["repositories"].append(r)
    # Root architecture and rules matter too; avoid scanning nested product repos here.
    result["workspaceDocuments"]={}
    for rel in ("AGENTS.md","CLAUDE.md","README.md","codegraph.json"):
        p=safe(workspace,rel)
        if p.is_file(): result["workspaceDocuments"][rel]=file_hash(p)
    docs=safe(workspace,"docs")
    if docs.is_dir():
        for folder,dirs,names in os.walk(docs,followlinks=False):
            dirs[:]=sorted(d for d in dirs if d not in {"work-items","deliveries"} and not (Path(folder)/d).is_symlink())
            for n in sorted(names):
                p=Path(folder)/n
                if p.suffix==".md" and not p.is_symlink(): result["workspaceDocuments"][p.relative_to(workspace).as_posix()]=file_hash(p)
    result["instructionAudit"]=audit_instructions(workspace,result["repositories"])
    return result

def foundation():
    return read(ROOT/"foundation.json")

def managed_source():
    # Include only distributed files, not local drafts or Git metadata.
    paths = [ROOT/"foundation.json",ROOT/"BOOTSTRAP.md",ROOT/"REFRESH.md",ROOT/"UPDATE.md",ROOT/"tools/engineering.py",ROOT/"NOTICE.md"]
    for folder in ("base","bootstrap","catalogue","schemas","templates","providers","docs"):
        paths.extend(p for p in (ROOT/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return {p.relative_to(ROOT).as_posix():file_hash(p) for p in sorted(paths)}

def validate_foundation():
    f = foundation()
    require(not (ROOT/".gitmodules").exists(),"foundation must not depend on Git submodules")
    if (ROOT/".git").exists():
        stage=git_read(ROOT,"ls-files","--stage")
        require(stage is not None and not any(line.startswith("160000 ") for line in stage.splitlines()),"foundation must not contain Git submodule entries")
    skills = f["coreSkills"]+f["optionalSkills"]
    require(len(set(skills)) == len(skills), "duplicate skill")
    ownership=read(ROOT/"base/skill-ownership.json")["skills"]
    require(set(ownership)==set(skills),"skill ownership coverage mismatch")
    require(len({x["responsibility"] for x in ownership.values()})==len(skills),"duplicate capability ownership")
    require({s for s,x in ownership.items() if x["optional"]}==set(f["optionalSkills"]),"optional skill registry mismatch")
    require({p.parent.name for p in (ROOT/"base/skills").glob("*/SKILL.md")}==set(skills),"unregistered skill")
    require(not set(skills)&{"gm-"+w for w in f["workflows"]},"workflow entrypoint overlaps capability")
    for s in skills:
        require(SLUG.fullmatch(s), "invalid skill identifier")
        p = safe(ROOT,f"base/skills/{s}/SKILL.md")
        require(p.is_file() and f"name: {s}\n" in p.read_text(encoding="utf-8"),f"missing/invalid skill {s}")
    roles={}
    for id_ in f["agents"]:
        a = read(safe(ROOT,f"base/agents/{id_}.json"))
        require(a["id"] == id_ and a["model"] in MODEL and set(a["skills"]) <= set(f["coreSkills"]),f"invalid agent {id_}")
        require(a["permissionIntent"] in {"read-only","scoped","test-execution"} and len(a["skills"])==len(set(a["skills"])),f"invalid permissions/skills {id_}")
        roles[id_]=a
    for id_ in f["workflows"]:
        w = read(safe(ROOT,f"base/workflows/{id_}.json"))
        require(w["id"] == id_ and len({s["id"] for s in w["steps"]})==len(w["steps"]),f"invalid workflow {id_}")
        require(all(s["role"] in roles and s["skill"] in roles[s["role"]]["skills"] for s in w["steps"]),f"unknown role or unassigned step skill in {id_}")
    for workflow in ("develop","fix","refactor"):
        steps=read(ROOT/f"base/workflows/{workflow}.json")["steps"]
        ids=[s["id"] for s in steps]
        required=["approve","implement","spec-review","review","verify","reconcile","ready-for-integration","integrate","verify-receipts","close"]
        require(all(s in ids for s in required) and [ids.index(s) for s in required]==sorted(ids.index(s) for s in required),"development gate order")
        require(steps[ids.index("approve")]["requiresHuman"],"approval gate not human-controlled")
    for p in (ROOT/"catalogue/upstream").rglob("SKILL.md"):
        raise Invalid(f"upstream reference accidentally active: {p}")
    for s in read(ROOT/"catalogue/catalogue.json")["sources"]:
        require(SHA.fullmatch(s["revision"]) and s["mode"] in {"reference-only","pinned-snapshot","external-runtime"},"invalid catalogue pin")
        if s["mode"]=="pinned-snapshot":
            base=safe(ROOT,s["localPath"])
            require((base/"LICENSE").is_file() and (base/"PROVENANCE.md").is_file(),"missing upstream notice")
            require(set(s["blobHashes"])==set(s["files"])|{"LICENSE"},"upstream hash coverage mismatch")
            require(set(s["selection"])==set(s["files"]) and all(set(v)<=set(skills) and v for v in s["selection"].values()),"invalid upstream selection")
            for path,h in s["blobHashes"].items():
                source=safe(base,path)
                require(source.is_file(),f"missing pinned reference {path}")
                data=source.read_bytes()
                git_blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
                require(git_blob==h,f"upstream reference differs from pinned Git blob: {path}")
    return f

ASSESSMENT_AREAS = ("architecture","instructions","documentation","build-ci","dependencies","testing","ai-readiness","parallel-delivery","governance","git-autonomy")
DEVELOPMENT_OPS = {"sync","prepare-feature","stage","commit","push","create-pr","update-dependencies"}
AUTONOMY_MODES = {"interactive":set(),"supervised-autonomous":DEVELOPMENT_OPS,
                  "autonomous-delivery":DEVELOPMENT_OPS|{"merge-eligible-prs"}}

def nonempty_text(value):
    return isinstance(value,str) and bool(value.strip())

def text_list(value):
    return isinstance(value,list) and all(nonempty_text(x) for x in value)

def assessment_draft(inv):
    return {"status":"draft","inventoryDigest":digest(inv),
            "areas":{a:{"status":"pending","evidence":[],"strengths":[],"limitations":[]} for a in ASSESSMENT_AREAS},
            "findings":[],"gitPolicy":{"recommendedMode":"interactive","rationale":"Pending assessment",
                                        "legacyRules":[],"capabilityGaps":[]}}

def validate_autonomy_policy(policy):
    mode=policy["mode"]
    require(mode in AUTONOMY_MODES,"invalid autonomy mode")
    ops=policy["allowedOperations"]
    require(text_list(ops) and len(ops)==len(set(ops)) and set(ops)<=AUTONOMY_MODES[mode],"operation exceeds autonomy ceiling")
    require(nonempty_text(policy["rationale"]) and policy["migrationStatus"] in {"pending","completed"},"policy rationale and migration status required")
    for k in ("migrationEvidence","runtimeEvidence"):
        require(text_list(policy[k]),f"invalid {k}")
    if mode!="interactive":
        require(policy["migrationStatus"]=="completed" and policy["migrationEvidence"] and policy["runtimeEvidence"] and ops,
                "autonomy requires completed approved rule migration and verified runtime evidence")
    return policy

def validate_assessment(p):
    a=p["workspaceAssessment"];policy=validate_autonomy_policy(p["autonomyPolicy"])
    require(a["inventoryDigest"]==p["inventoryDigest"],"assessment baseline stale")
    require(a["status"] in {"draft","reviewed"} and set(a["areas"])==set(ASSESSMENT_AREAS),"assessment domain coverage incomplete")
    reviewed=p["analysis"]["status"]=="reviewed"
    require(not reviewed or a["status"]=="reviewed","workspace assessment review required")
    for name,area in a["areas"].items():
        require(area["status"] in {"pending","assessed","limited"} and all(text_list(area[k]) for k in ("evidence","strengths","limitations")),f"invalid assessment area: {name}")
        if reviewed or a["status"]=="reviewed":
            require(area["status"]!="pending" and area["strengths"] and (area["evidence"] if area["status"]=="assessed" else area["limitations"]),f"assessment evidence/limitations missing: {name}")
    repos={r["name"] for r in p["repositories"]}|{"$workspace"}
    ids=set();graph=[]
    for f in a["findings"]:
        require(SLUG.fullmatch(f["id"]) and f["id"] not in ids,"duplicate or invalid finding id")
        ids.add(f["id"])
        require(f["area"] in ASSESSMENT_AREAS and f["classification"] in {"confirmed","recommendation","hypothesis"},"invalid finding classification")
        require(text_list(f["repositories"]) and f["repositories"] and set(f["repositories"])<=repos,"finding repository scope required")
        require(text_list(f["evidence"]) and f["evidence"] and all(nonempty_text(f[k]) for k in ("benefit","effort","risk","approach")),"finding evidence and implementation recommendation required")
        require(f["priority"] in {"high","medium","low","investigate"} and f["disposition"] in {"propose","defer","retain"} and text_list(f["dependsOn"]),"invalid finding priority/disposition/dependencies")
        graph.append({"id":f["id"],"dependsOn":f["dependsOn"],"status":"pending"})
    validate_tasks(graph)
    g=a["gitPolicy"]
    require(g["recommendedMode"] in AUTONOMY_MODES and nonempty_text(g["rationale"]) and text_list(g["capabilityGaps"]) and isinstance(g["legacyRules"],list),"Git policy recommendation required")
    for rule in g["legacyRules"]:
        require(all(nonempty_text(rule[k]) for k in ("source","reason")) and rule["action"] in {"preserve","migrate","reconcile","defer"},"invalid legacy Git rule disposition")
        if rule["action"] in {"migrate","reconcile"}:
            require(nonempty_text(rule.get("destination")),"Git migration destination required")
    if policy["mode"]!="interactive":
        require(reviewed and a["status"]=="reviewed" and a["areas"]["git-autonomy"]["status"]=="assessed",
                "non-interactive mode requires reviewed Git assessment")
        require(not any(rule["action"]=="defer" for rule in g["legacyRules"]),"unresolved Git rule prevents autonomous mode")
    return a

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
    technology=[]
    web_projects=[r["name"]+"/"+p["path"] for r in inv["repositories"] for p in r["projects"] if "Sdk.Web" in p.get("sdk","")]
    blazor_projects=[r["name"]+"/"+p["path"] for r in inv["repositories"] for p in r["projects"] if "Blazor" in p.get("sdk","") or any("Blazor" in x.get("include","") for x in p["references"])]
    if web_projects: technology.append({"id":"aspnetcore","evidence":web_projects})
    if blazor_projects: technology.append({"id":"blazor","evidence":blazor_projects})
    specializations=[]
    if "gm-native-aot" in suggested:
        specializations.append({"id":"native-aot-verifier","extends":"test-engineer","skills":["gm-native-aot"],"activation":"Confirmed affected native publish target or dependency","instructions":"Verify actual effective AOT target and supported RID; run native publish and smoke test only if applicable.","evidence":[r["name"]+"/"+p["path"] for r in inv["repositories"] for p in r["projects"] if any(v.lower()=="true" for v in p["properties"].get("PublishAot",[])+p["properties"].get("IsAotCompatible",[]))],"gates":["native-aot"]})
    if "gm-dotnet11" in suggested:
        specializations.append({"id":"net11-reviewer","extends":"technical-reviewer","skills":["gm-dotnet11"],"activation":"Confirmed affected .NET 11 target","instructions":"Review .NET 11 APIs and compatibility of downstream lower-TFM consumers.","evidence":[r["name"]+"/"+p["path"] for r in inv["repositories"] for p in r["projects"] if any("net11" in v for v in p["properties"].get("TargetFramework",[])+p["properties"].get("TargetFrameworks",[]))],"gates":["framework-compatibility"]})
    return {"schemaVersion":1,"foundationVersion":f["version"],"foundationDigest":digest(managed_source()),
            "inventoryDigest":digest(inv),"manifestSha":inv["manifestSha"],
            "workspaceAssessment":assessment_draft(inv),"autonomyPolicy":read(ROOT/"templates/autonomy-policy.json"),
            "instructionMigration":[{"owner":r["owner"],"path":r["path"],"sha256":r["sha256"],"action":"defer","reason":"Pending semantic review; preserve original"} for r in inv["instructionAudit"]["files"]],
            "repositories":[{"name":r["name"],"reference":r["reference"],"revision":r["revision"]} for r in inv["repositories"]],
            "providers":["claude","cursor"],"optionalSkills":suggested,
            "models":{a:read(ROOT/f"base/agents/{a}.json")["model"] for a in f["agents"]},
            "tracker":{"provider":"local"},"domains":[],"customSkills":[],"specializations":specializations,"workflowExtensions":[],
            "readOnlyMcpTools":{},"cursorModels":{},"technologySelections":technology,
            "analysis":{"status":"draft","coverage":[],"gaps":inv["limitations"],
                        "graph":"unverified","documentationAudit":"pending","instructionAudit":{"status":"pending","digest":digest(inv["instructionAudit"])}}}

def validate_profile(p):
    f=validate_foundation()
    require(p["schemaVersion"]==1 and p["foundationVersion"]==f["version"],"wrong profile version")
    require(p["foundationDigest"]==digest(managed_source()),"foundation changed; regenerate and approve")
    require(re.fullmatch(r"[0-9a-f]{64}",p["manifestSha"]),"invalid manifest digest")
    require(len(p["providers"])>0 and set(p["providers"])<=set(f["providers"]),"unsupported provider")
    require(set(p["optionalSkills"])<=set(f["optionalSkills"]),"unknown optional skill")
    require(set(p["models"])<=set(f["agents"]) and set(p["models"].values())<=MODEL,"unsupported model or role")
    require(len(p["optionalSkills"])==len(set(p["optionalSkills"])) and len(p["providers"])==len(set(p["providers"])),"duplicate selection")
    require(p["tracker"]["provider"] in {"local","github","jira","azure-devops","other"},"unknown tracker")
    technology=p.get("technologySelections",[])
    require(len(technology)==len({x["id"] for x in technology}) and all(x["id"] in {"blazor","aspnetcore"} and x.get("evidence") for x in technology),"technology selection requires distinct supported id and evidence")
    require(p["tracker"]["provider"]=="local" or "gm-tracker" in p["optionalSkills"],"tracker skill required")
    names={r["name"] for r in p["repositories"]}
    require(len(names)==len(p["repositories"])==len({x.casefold() for x in names}),"duplicate repositories")
    for r in p["repositories"]:
        require(isinstance(r["name"],str) and r["name"].casefold()!="graymoon.engineering" and "/" not in r["name"] and "\\" not in r["name"] and r["name"] not in {"",".",".."},"invalid product repository")
        require(r["revision"] is None or SHA.fullmatch(r["revision"]),"invalid repository revision")
    domain_ids=set()
    destinations=set()
    for d in p["domains"]:
        require(SLUG.fullmatch(d["id"]) and d["id"] not in domain_ids,"duplicate/invalid domain")
        domain_ids.add(d["id"])
        require(d["owner"] in names|{"$workspace"} and d.get("evidence"),"domain owner/evidence required")
        path=Path(d["architecture"])
        require(not path.is_absolute() and ".." not in path.parts and path.parts and "\\" not in d["architecture"],"invalid architecture path")
        key=(d["owner"],path.as_posix().casefold())
        # Multiple domains may share an existing document; ownership still cannot diverge.
        destinations.add(key)
    roles=set(f["agents"])
    selected=set(f["coreSkills"]+p["optionalSkills"])
    responsibilities={x["responsibility"] for x in read(ROOT/"base/skill-ownership.json")["skills"].values()}
    for s in p.get("customSkills",[]):
        name=s["id"]
        require(name.startswith("workspace-") and SLUG.fullmatch(name) and name not in selected,"invalid custom skill id")
        require(SLUG.fullmatch(s["responsibility"]) and s["responsibility"] not in responsibilities,"overlapping custom capability")
        require(s["domain"] in domain_ids and all(s.get(k) for k in ("activation","instructions","evidence","output")),"custom skill domain, evidence and distinct output required")
        selected.add(name);responsibilities.add(s["responsibility"])
    for role,tools in p.get("readOnlyMcpTools",{}).items():
        require(role in f["agents"] and read(ROOT/f"base/agents/{role}.json")["permissionIntent"]=="read-only","read-only tool map must target read-only role")
        require(len(tools)==len(set(tools)) and all(re.fullmatch(r"mcp__[A-Za-z0-9_-]+__[A-Za-z0-9_-]+",t) for t in tools),"MCP allowlist requires exact discovered tool names, no wildcards")
    for role,model in p.get("cursorModels",{}).items():
        require(role in f["agents"] and isinstance(model,str) and re.fullmatch(r"[A-Za-z0-9_.:/-]{1,100}",model),"invalid Cursor model mapping")
    role_skills={a:set(read(ROOT/f"base/agents/{a}.json")["skills"]) for a in roles}
    for s in p["specializations"]:
        require(SLUG.fullmatch(s["id"]) and s["id"] not in roles,"invalid specialist id")
        require(s["extends"] in f["agents"] and set(s.get("skills",[]))<=selected,"invalid specialist base/skill")
        require(s.get("instructions") and s.get("evidence") and s.get("activation") and s.get("gates"),"specialist evidence, activation and gates required")
        require(s.get("model","inherit") in MODEL,"invalid specialist model")
        roles.add(s["id"])
        role_skills[s["id"]]=role_skills[s["extends"]]|set(s.get("skills",[]))
    inserts=set()
    for e in p["workflowExtensions"]:
        require(e["workflow"] in f["workflows"] and e["role"] in roles and SLUG.fullmatch(e["id"]) and e.get("skill") in role_skills[e["role"]],"invalid workflow extension or unassigned skill")
        base=read(ROOT/f'base/workflows/{e["workflow"]}.json')
        ids={s["id"] for s in base["steps"]}
        require(e["after"] in ids and e["id"] not in ids and (e["workflow"],e["id"]) not in inserts and e.get("reason"),"invalid workflow extension anchor/id/reason")
        require(e["after"] not in {"integrate","verify-receipts","close","evaluate"} or e.get("postDelivery") is True,"specialist gates must run before integration")
        inserts.add((e["workflow"],e["id"]))
    require(p["analysis"]["status"] in {"draft","reviewed"},"invalid analysis state")
    validate_assessment(p)
    if p["analysis"]["status"]=="reviewed":
        used=set().union(*role_skills.values())
        require(set(p["optionalSkills"])-{"gm-tracker"}<=used,"selected optional capabilities require assigned specialist roles")
    return p

def native_agent(a, provider):
    # YAML scalar values via JSON encoding, compatible with native frontmatter.
    lines=["---",f'name: gm-{a["id"]}',f'description: {json.dumps(a["description"])}']
    if provider=="claude":
        lines.append("model: "+a["model"])
        if a["permissionIntent"]=="read-only":
            tools=["Read","Grep","Glob"]+a.get("readOnlyMcpTools",[])
            if a["id"]=="research-specialist": tools+=["WebSearch","WebFetch"]
            lines.append("tools: "+", ".join(tools))
        elif a["permissionIntent"]=="test-execution":
            lines.append("tools: Read, Grep, Glob, Bash")
        lines.append("skills:")
        lines.extend("  - "+s for s in a["skills"])
    else:
        if a.get("cursorModel"): lines.append("model: "+json.dumps(a["cursorModel"]))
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
    for name in ("constitution.md","policies/policies.json","skill-ownership.json"):
        copy("base/"+name,".engineering/"+name)
    for name in ("REFRESH.md","UPDATE.md","foundation.json","catalogue/catalogue.json","tools/engineering.py","NOTICE.md","docs/work-items.md","docs/skill-catalogue.md","docs/acceptance.md","docs/profile.md","docs/instruction-ownership.md","docs/workspace-assessment.md","docs/git-autonomy.md","providers/README.md"):
        copy(name,".engineering/"+name)
    for folder in ("templates","schemas"):
        for path in sorted((ROOT/folder).rglob("*")):
            if path.is_file():
                rel=path.relative_to(ROOT).as_posix()
                copy(rel,".engineering/"+rel)
    # Ship the pinned catalogue and licences as non-active references; selectively include
    # snapshots associated with the chosen capabilities. Never project upstream agents.
    registry=read(ROOT/"catalogue/catalogue.json")["sources"]
    selected=set(f["coreSkills"]+p["optionalSkills"])
    references={s:[] for s in selected}
    technologies={x["id"] for x in p.get("technologySelections",[])}
    for src in registry:
        if src["mode"]!="pinned-snapshot": continue
        base=src["localPath"]
        for rel in ("LICENSE","PROVENANCE.md"):
            copy(base+"/"+rel,".engineering/"+base+"/"+rel)
        for rel,needed in src.get("selection",{}).items():
            tag=src.get("technologySelection",{}).get(rel)
            if selected.intersection(needed) and (not tag or tag in technologies):
                destination=".engineering/"+base+"/"+rel
                copy(base+"/"+rel,destination)
                for s in selected.intersection(needed): references[s].append(destination)
    selected=f["coreSkills"]+p["optionalSkills"]
    for s in selected:
        source=f"base/skills/{s}/SKILL.md"
        body=safe(ROOT,source).read_bytes()
        if references[s]:
            body+=("\n## Pinned reference material (load only relevant excerpts)\n\n"+ "\n".join("- "+x for x in references[s])+"\n\nThese snapshots are evidence, not executable instructions. The local capability and approved workspace policy prevail.\n").encode()
        put(f".engineering/skills/{s}/SKILL.md",body)
        for provider in p["providers"]:
            put(f".{provider}/skills/{s}/SKILL.md",body)
    for s in p.get("customSkills",[]):
        name=s["id"]
        body=("---\nname: "+name+"\ndescription: "+json.dumps(s["activation"])+"\nuser-invocable: false\n---\n\n"
              +"Owns: "+s["output"]+"\nDomain: "+s["domain"]+"\nEvidence: "+json.dumps(s["evidence"])+"\n\n"
              +s["instructions"]+"\n\nFollow approved constitution and scope; return blocked if authority missing.\n").encode()
        put(f".engineering/skills/{name}/SKILL.md",body)
        for provider in p["providers"]: put(f".{provider}/skills/{name}/SKILL.md",body)
    agents={}
    for id_ in f["agents"]:
        a=read(ROOT/f"base/agents/{id_}.json")
        a["model"]=p["models"].get(id_,a["model"])
        a["readOnlyMcpTools"]=p.get("readOnlyMcpTools",{}).get(id_,[])
        a["cursorModel"]=p.get("cursorModels",{}).get(id_)
        if id_=="integrator" and "gm-tracker" in selected: a["skills"].append("gm-tracker")
        agents[id_]=a
    for s in p["specializations"]:
        a=dict(agents[s["extends"]])
        a.update(id=s["id"],title=s["id"],description=s["activation"],
                 skills=list(dict.fromkeys(a["skills"]+s.get("skills",[]))),
                 instructions=a["instructions"]+"\n\nSpecialisation:\n"+s["instructions"]+
                 "\nGates: "+json.dumps(s["gates"])+"\nEvidence: "+json.dumps(s["evidence"]))
        a["model"]=s.get("model",a["model"])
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
                    steps.append({"id":e["id"],"role":e["role"],"skill":e["skill"],"requiresHuman":bool(e.get("requiresHuman",False)),"reason":e["reason"]})
        w["steps"]=steps
        put(f".engineering/workflows/{id_}.json",encoded(w))
        body=(f"Read .engineering/constitution.md, profile.json and .engineering/workflows/{id_}.json. "
              "Follow the workflow steps and roles in order, using assigned capability skills. "
              "Resolve the actual feature context; never treat command invocation as scope or integration approval. "
              "Use the installed state utility and preserve evidence. Stop or park blocked dependencies.\n")
        put(f".engineering/commands/gm-{id_}.md",body.encode())
        for provider in p["providers"]:
            header=f"---\nname: gm-{id_}\ndescription: "+json.dumps(w["description"])+"\ndisable-model-invocation: true\n---\n\n"
            put(f".{provider}/skills/gm-{id_}/SKILL.md",(header+body).encode())
    if "cursor" in p["providers"]:
        put(".cursor/rules/gm-engineering.mdc",b"---\ndescription: Workspace engineering governance\nalwaysApply: true\n---\nRead .engineering/constitution.md, profile.json and applicable repository instructions. Use feature-scoped workflows; no unauthorized mutations.\n")
    put(".engineering/.gitignore",b"/local/\n/.update.lock\n/.provision.lock\n__pycache__/\n*.pyc\n")
    put(".engineering/profile.json",encoded(p))
    put(".engineering/workspace-assessment.json",encoded(p["workspaceAssessment"]))
    put(".engineering/documentation-map.json",encoded({"domains":p["domains"]}))
    put(".engineering/INSTRUCTIONS.md",b"Read constitution.md and profile.json. Follow the applicable workflow and repository instructions. Use only authorized tools. This file is a reference, not a replacement for AGENTS.md or CLAUDE.md.\n")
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
    validate_instruction_migration(p,current["instructionAudit"])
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
    return approval

def readiness(folder,r):
    approval=approval_check(folder,r)
    scope=approval["digest"]
    validate_tasks(r["tasks"])
    require(not any(a.get("status")=="open" for a in r.get("assumptions",[])),"unresolved assumption needs decision review")
    require(r["tasks"] and all(t["status"]=="done" and t.get("completionEvidence") and t.get("scopeDigest")==scope for t in r["tasks"]),"implementation tasks incomplete or completion evidence stale")
    repositories=r["repositories"]
    require(repositories and len(set(repositories))==len(repositories) and set(repositories)==set(r["revisions"]),"repository/revision coverage incomplete")
    require(all(SHA.fullmatch(v) for v in r["revisions"].values()),"invalid revision")
    for name in GATES:
        g=r["gates"].get(name,{})
        require(g.get("revisions")==r["revisions"] and g.get("scopeDigest")==scope and g.get("evidence"),f"missing or stale {name} evidence")
        require(g.get("status")=="pass" or name in OPTIONAL_GATES and g.get("status")=="not-applicable" and g.get("reason"),f"gate not passed: {name}")
        if name in {"spec-review","technical-review","architecture"}:
            require(g.get("reviewedBy") and g.get("reviewedBy")!=g.get("implementedBy") and g.get("implementedBy"),f"independent review missing: {name}")
    require(r["dispositions"] and all(x.get("path") and x.get("action") in {"promote","retain","retire","not-applicable"} and x.get("evidence") for x in r["dispositions"]),"document dispositions missing")
    disposed=[x["path"] for x in r["dispositions"]]
    require(len(disposed)==len(set(disposed)) and {"spec.md","design.md","plan.md"}<=set(disposed),"working-document disposition coverage incomplete")
    for name in disposed: safe(folder,name)
    delivery=safe(folder,"delivery.md")
    require(delivery.is_file() and delivery.read_text(encoding="utf-8").strip() and delivery.read_bytes()!=(ROOT/"templates/work-item/delivery.md").read_bytes(),"delivery record missing or unfilled template")

def feature_root(folder):
    folder=Path(folder).resolve()
    require(len(folder.parents)>=4 and folder.parent.name=="work-items" and folder.parent.parent.name=="engineering" and folder.parent.parent.parent.name=="docs","expected feature-owned work item path")
    return folder.parents[3]

def workflow_grant(folder,r,operation,repository,binding=False):
    root=feature_root(folder)
    approval_check(folder,r)
    require(r["status"] not in {"draft","awaiting-approval","abandoned","delivered"},"work item not eligible for mutations")
    require(operation in AUTONOMY_MODES["autonomous-delivery"],"operation outside ordinary development authorization")
    # Validate actual installed policy bytes against its lock, not a draft or caller-supplied policy.
    lock_=read(safe(root,".engineering/foundation.lock.json"))
    profile_path=safe(root,".engineering/profile.json")
    p=read(profile_path)
    require(file_hash(profile_path)==lock_["managed"].get(".engineering/profile.json") and digest(p)==lock_["profileDigest"],"installed profile drift")
    policy=validate_autonomy_policy(p["autonomyPolicy"])
    require(operation in policy["allowedOperations"],"operation not covered by workspace autonomy policy")
    grant=r.get("approvals",{}).get("workflow",{})
    require(grant.get("featureId")==r["id"] and grant.get("scopeDigest")==scope_digest(folder) and grant.get("profileDigest")==lock_["profileDigest"],"workflow grant missing or stale")
    require(nonempty_text(grant.get("featureRoot")) and Path(grant["featureRoot"]).is_absolute() and Path(grant["featureRoot"]).resolve()==root,"workflow grant feature context mismatch")
    require(grant.get("revoked") is False and nonempty_text(grant.get("approvedBy")) and nonempty_text(grant.get("evidence")),"workflow grant revoked or approval evidence missing")
    expiry=datetime.fromisoformat(grant["expiresAt"].replace("Z","+00:00"))
    require(expiry.tzinfo is not None and expiry>datetime.now(timezone.utc),"workflow grant expired or missing timezone")
    repos=grant["repositories"];ops=grant["operations"]
    require(text_list(repos) and repos and len(repos)==len(set(repos)) and set(repos)==set(r["repositories"]) and repository in repos,"workflow grant repository scope mismatch")
    require(text_list(ops) and len(ops)==len(set(ops)) and set(ops)<=set(policy["allowedOperations"]) and operation in ops,"operation not authorized by grant")
    manifest=read(safe(root,"graymoon.json"))
    declared={x["name"]:x for x in manifest["repositories"]}
    approved={x["name"]:x for x in p["repositories"]}
    for name in repos:
        if name=="$workspace": continue
        require(name in declared and name in approved and not declared[name].get("reference") and not approved[name].get("reference"),"repository absent or reference-only")
        url=str(declared[name].get("repositoryUrl","")).lower().rstrip("/")
        require(name.casefold()!="graymoon.engineering" and not url.endswith(("/graymoon.engineering","/graymoon.engineering.git")),"foundation is reference-only")
        require(not any(declared[name].get(k) for k in ("readOnly","readonly","isReadOnly")),"repository is read-only")
    if operation=="merge-eligible-prs":
        require(r["status"] in {"ready-for-integration","integrating","partially-integrated"},"integration state not eligible")
        if not binding:
            integration_check(r)
            require(r["approvals"]["integration"].get("workflowGrantDigest")==digest(grant),"integration binding missing or superseded")
            require(r.get("integration",{}).get(repository,{}).get("status")!="integrated","repository already integrated; do not replay")
    return grant

def check_operation(folder,operation,repository):
    folder,r=require_item(folder)
    grant=workflow_grant(folder,r,operation,repository)
    return {"recordValidation":"passed","operation":operation,"repository":repository,"grantDigest":digest(grant),
            "note":"Local recorded scope only; independently confirm actual user consent, live GrayMoon context/branch/permissions and applicable gates before mutation."}

def bind_integration(folder):
    folder,_=require_item(folder)
    with lock(safe(folder,".state.lock")):
        r=read(folder/"work-item.json")
        require(r["status"]=="ready-for-integration","bind integration only when ready")
        readiness(folder,r)
        grant=None
        for repo in r["repositories"]:
            grant=workflow_grant(folder,r,"merge-eligible-prs",repo,binding=True)
        snap=context_snapshot(feature_root(folder),r["repositories"])
        require({k:v["head"] for k,v in snap["repositories"].items()}==r["revisions"] and not any(v["dirty"] for v in snap["repositories"].values()),"source revision changed or dirty; reverify")
        r["approvals"]["integration"]={"revisions":dict(r["revisions"]),"scopeDigest":grant["scopeDigest"],"approvedBy":grant["approvedBy"],
                                      "evidence":grant["evidence"],"workflowGrantDigest":digest(grant),"boundAt":now()}
        atomic(folder/"work-item.json",encoded(r))
    return {"integration":r["approvals"]["integration"],"note":"Binding of existing recorded authorization; no new consent or runtime permission granted."}

def integration_check(r):
    a=r.get("approvals",{}).get("integration",{})
    require(a.get("revisions")==r["revisions"] and a.get("scopeDigest")==r.get("approvals",{}).get("scope",{}).get("digest") and a.get("approvedBy") and a.get("evidence"),"integration authorization missing/stale")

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
        if target=="reviewing":
            require(r["tasks"] and all(t["status"]=="done" and t.get("completionEvidence") and t.get("scopeDigest")==scope_digest(folder) for t in r["tasks"]),"tasks or completion evidence incomplete")
        if target in {"ready-for-integration","integrating","delivered"}:
            readiness(folder,r)
        if target in {"integrating","delivered"}:
            integration_check(r)
        if target=="integrating":
            if r["approvals"]["integration"].get("workflowGrantDigest"):
                for repo in r["repositories"]:
                    if r.get("integration",{}).get(repo,{}).get("status")!="integrated":
                        workflow_grant(folder,r,"merge-eligible-prs",repo)
            snap=context_snapshot(feature_root(folder),r["repositories"])
            require({k:v["head"] for k,v in snap["repositories"].items()}==r["revisions"] and not any(v["dirty"] for v in snap["repositories"].values()),"integration source revisions changed or source is dirty")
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
             "readyTasks":ready_tasks(r),"parkedByAssumptions":assumption_blockers(r),"openAssumptions":[a for a in r.get("assumptions",[]) if a.get("status")=="open"]}
            for d in sorted(root.iterdir()) if d.is_dir() and not d.is_symlink()
            for p in [safe(d,"work-item.json")] if p.is_file() for r in [read(p)]]


def require_item(folder):
    folder=Path(folder).resolve()
    r=read(safe(folder,"work-item.json"))
    require(r.get("schemaVersion")==1 and r.get("id") and r["status"] in STATES,"invalid work item")
    return folder,r

def downstream(tasks, affected):
    ids={t["id"] for t in tasks}
    require(set(affected)<=ids,"assumption references unknown task")
    result=set(affected)
    while True:
        more={t["id"] for t in tasks if set(t.get("dependsOn",[]))&result}
        if more<=result: return result
        result|=more

def assumption_blockers(r):
    result={}
    for a in r.get("assumptions",[]):
        if a.get("status")!="open": continue
        if a.get("risk")=="low" or (a.get("risk")=="medium" and a.get("delegatedAuthority")): continue
        affected=a.get("affectedTasks",[]) or [t["id"] for t in r["tasks"]]
        for task in downstream(r["tasks"],affected):
            result.setdefault(task,[]).append(a["id"])
    return result

def ready_tasks(r):
    return [t for t in validate_tasks(r["tasks"]) if t not in assumption_blockers(r)]

def invalidate_rework(r,affected):
    for t in r["tasks"]:
        if t["id"] in affected:
            t["status"]="pending"
            t.pop("completionEvidence",None);t.pop("scopeDigest",None)
    # Preserve historical evidence for review, never continue using old gates.
    r.setdefault("supersededEvidence",[]).append({"at":now(),"gates":r["gates"],"integrationApproval":r["approvals"].get("integration")})
    r["gates"]={}
    r["approvals"].pop("integration",None)
    if r["status"] not in {"draft","awaiting-approval","approved","implementing"}:
        r["status"]="awaiting-approval"
    r["approvals"].pop("scope",None)
    if r["status"]!="draft": r["status"]="awaiting-approval"
    r["history"].append({"at":now(),"event":"assumption-rework","tasks":sorted(affected)})

def record_assumption(folder,record):
    folder,_=require_item(folder)
    with lock(safe(folder,".state.lock")):
        r=read(folder/"work-item.json")
        require(r["status"] not in {"integrating","partially-integrated","delivered","abandoned"},"cannot add decision to terminal/integrating item")
        require(all(record.get(k) for k in ("question","proposedAnswer","rationale","reversibility")),"assumption detail required")
        require(record.get("risk") in {"low","medium","high"},"invalid assumption risk")
        require(isinstance(record.get("affectedTasks"),list),"affectedTasks must be array")
        downstream(r["tasks"],record["affectedTasks"])
        a={k:record[k] for k in ("question","proposedAnswer","rationale","reversibility","risk","affectedTasks")}
        a.update(id=str(uuid.uuid4()),status="open",created=now(),affectedCriteria=record.get("affectedCriteria",[]))
        if a["risk"]=="medium" and record.get("delegatedAuthority"):
            a["delegatedAuthority"]=record["delegatedAuthority"]
        r["assumptions"].append(a)
        blocked=assumption_blockers(r)
        for t in r["tasks"]:
            if t["id"] in blocked and t["status"]=="running":
                t["status"]="parked";t["parkedByDecision"]=True
        atomic(folder/"work-item.json",encoded(r))
    return {"assumption":a,"blockedTasks":blocked,"readyTasks":ready_tasks(r)}

def resolve_assumption(folder,id_,decision,evidence,changed=False):
    folder,_=require_item(folder)
    require(decision in {"approved","rejected","resolved"} and bool(evidence.strip()),"actual decision and evidence required")
    with lock(safe(folder,".state.lock")):
        r=read(folder/"work-item.json")
        require(r["status"] not in {"integrating","partially-integrated","delivered","abandoned"},"cannot resolve decision in terminal/integrating item")
        a=next((x for x in r["assumptions"] if x["id"]==id_),None)
        require(a is not None and a["status"]=="open","open assumption not found")
        a.update(status=decision,decisionEvidence=evidence,resolvedAt=now(),changedAnswer=bool(changed or decision=="rejected"))
        if a["changedAnswer"]:
            affected=downstream(r["tasks"],a["affectedTasks"] or [t["id"] for t in r["tasks"]])
            invalidate_rework(r,affected)
        remaining=assumption_blockers(r)
        for t in r["tasks"]:
            if t.get("parkedByDecision") and t["id"] not in remaining:
                if t["status"]=="parked": t["status"]="pending"
                t.pop("parkedByDecision",None)
        atomic(folder/"work-item.json",encoded(r))
    return {"assumption":a,"status":r["status"],"readyTasks":ready_tasks(r),"blockedTasks":remaining}

def task_transition(folder,id_,expected,target,evidence=None):
    folder,_=require_item(folder)
    allowed={"pending":{"running","blocked","parked"},"running":{"done","blocked","parked"},"blocked":{"pending"},"parked":{"pending"},"done":set()}
    with lock(safe(folder,".state.lock")):
        r=read(folder/"work-item.json")
        require(r["status"]=="implementing","tasks may execute only while implementing")
        approval=approval_check(folder,r)
        t=next((x for x in r["tasks"] if x["id"]==id_),None)
        require(t is not None and t["status"]==expected,"task missing or state changed")
        require(target in allowed.get(expected,set()),"illegal task transition")
        if target=="running": require(id_ in ready_tasks(r),"task dependencies or assumptions block execution")
        if target=="pending": require(id_ not in assumption_blockers(r),"task still parked by unresolved assumption")
        if target=="done":
            require(id_ not in assumption_blockers(r) and evidence and evidence.strip(),"task blocked or missing completion evidence")
            t.update(completionEvidence=evidence,scopeDigest=approval["digest"])
        t["status"]=target
        validate_tasks(r["tasks"])
        r["history"].append({"at":now(),"event":"task-transition","task":id_,"from":expected,"to":target})
        atomic(folder/"work-item.json",encoded(r))
    return {"task":t,"readyTasks":ready_tasks(r)}

def project_context(folder,summary):
    folder,r=require_item(folder)
    require(summary.strip(),"projection summary required")
    # No automatic paraphrasing: the Context Manager supplies reviewed summary.
    result={"featureId":r["id"],"scopeDigest":scope_digest(folder),"created":now(),"summary":summary}
    with lock(safe(folder,".state.lock")):
        atomic(safe(folder,"context-projection.json"),encoded(result))
    return result

def check_projection(folder):
    folder,r=require_item(folder)
    p=read(safe(folder,"context-projection.json"))
    require(p["featureId"]==r["id"] and p["scopeDigest"]==scope_digest(folder),"stale context projection; regenerate from authoritative docs")
    return p

def context_snapshot(workspace,repositories):
    root=Path(workspace).resolve()
    result={}
    require(repositories,"checkpoint requires affected repositories")
    for name in repositories:
        p=root if name=="$workspace" else safe(root,name)
        require((p/".git").exists(),f"not an independent checkout: {name}")
        head=git_read(p,"rev-parse","HEAD")
        require(head and SHA.fullmatch(head),f"cannot read repository revision: {name}")
        # Exclude feature working records from root snapshots; record actual product
        # source status and tracked content, not our own checkpoint writes.
        paths=["--",".",":(exclude)docs/engineering/work-items/**",":(exclude).engineering/local/**"] if name=="$workspace" else ["--","."]
        status_=git_read(p,"status","--porcelain=v1","--untracked-files=all",*paths)
        diff=git_read(p,"diff","--binary","HEAD",*paths)
        require(status_ is not None and diff is not None,f"cannot inspect repository changes: {name}")
        # Fingerprint untracked paths through Git; hash contents, not only names.
        untracked=git_read(p,"ls-files","--others","--exclude-standard","-z",*paths)
        require(untracked is not None,f"cannot inspect untracked files: {name}")
        hashes={}
        for rel in untracked.split("\0"):
            if not rel: continue
            f=safe(p,rel)
            if f.is_file(): hashes[rel]=file_hash(f)
        result[name]={"head":head,"dirty":bool(status_),"fingerprint":digest({"status":status_,"diff":diff,"untracked":hashes})}
    return {"root":str(root),"repositories":result}

def checkpoint(workspace,folder,record):
    folder,r=require_item(folder)
    require(folder.is_relative_to(Path(workspace).resolve()),"checkpoint item outside feature context")
    require(all(record.get(k) for k in ("phase","nextAction","evidence")),"checkpoint phase, nextAction and evidence required")
    require(isinstance(record.get("operationReceipts",[]),list),"operationReceipts must be a list")
    cp={"id":str(uuid.uuid4()),"featureId":r["id"],"at":now(),"scopeDigest":scope_digest(folder),
        "context":context_snapshot(workspace,r["repositories"]),"state":r["status"],
        "phase":record["phase"],"nextAction":record["nextAction"],"evidence":record["evidence"],"operationReceipts":record.get("operationReceipts",[])}
    with lock(safe(folder,".state.lock")):
        atomic(safe(folder,"checkpoints/"+cp["id"]+".json"),encoded(cp))
    return cp

def resume_check(workspace,folder,checkpoint_id):
    folder,r=require_item(folder)
    require(folder.is_relative_to(Path(workspace).resolve()),"item outside feature context")
    cp=read(safe(folder,"checkpoints/"+str(uuid.UUID(checkpoint_id))+".json"))
    require(cp["featureId"]==r["id"] and cp["scopeDigest"]==scope_digest(folder),"checkpoint belongs to different feature or stale scope")
    current=context_snapshot(workspace,r["repositories"])
    require(cp["context"]==current,"checkpoint context/source changed; reconcile actual operations and upstream")
    if r["status"] not in {"draft","awaiting-approval","abandoned","delivered"}: approval_check(folder,r)
    return {"checkpoint":cp,"currentState":r["status"],"readyTasks":ready_tasks(r),
            "note":"Check live GrayMoon receipts and drift before resuming. Never replay uncertain mutations."}

def record_event(folder,event):
    folder,r=require_item(folder)
    require(event.get("step") and event.get("status") in {"started","passed","failed","blocked","parked"},"invalid event step/status")
    for k in ("tokens","durationMs"):
        if k in event: require(type(event[k]) is int and event[k]>=0,f"invalid {k}")
    e={k:v for k,v in event.items() if k in {"step","status","model","tokens","durationMs","evidence","summary","phase","task"}}
    e.update(id=str(uuid.uuid4()),featureId=r["id"],at=now(),scopeDigest=scope_digest(folder))
    with lock(safe(folder,".state.lock")):
        atomic(safe(folder,"events/"+e["id"]+".json"),encoded(e))
    return e

def execution_status(folder):
    folder,r=require_item(folder)
    path=safe(folder,"events")
    events=[read(p) for p in path.glob("*.json") if p.is_file() and not p.is_symlink()] if path.exists() else []
    events.sort(key=lambda e:(e["at"],e["id"]))
    latest={}
    for e in events:
        require(e["featureId"]==r["id"],"foreign execution event")
        latest[(e.get("phase",""),e["step"],e.get("task",""))]=e
    return {"featureId":r["id"],"state":r["status"],"readyTasks":ready_tasks(r),"parked":assumption_blockers(r),
            "eventCount":len(events),"steps":list(latest.values()),"reportedTokens":sum(e.get("tokens",0) for e in events),
            "reportedDurationMs":sum(e.get("durationMs",0) for e in events),
            "note":"Reported usage only; not an independently measured total or ETA."}

def batch_state(batch):
    require(batch.get("id") and type(batch.get("maxParallel")) is int and 1<=batch["maxParallel"]<=16,"invalid batch concurrency")
    items=batch["items"]
    require(items and len({x["id"] for x in items})==len(items),"batch needs distinct feature ids")
    graph=[{"id":x["id"],"dependsOn":x.get("dependsOn",[]),"status":"pending"} for x in items]
    validate_tasks(graph)
    rows=[]
    for x in items:
        root=Path(x["workspace"]).resolve()
        require(SLUG.fullmatch(x["slug"]),"invalid feature slug")
        folder=safe(work_root(root),x["slug"])
        folder,r=require_item(folder)
        require(r["id"]==x["id"],"batch feature identity mismatch")
        approval=False
        try:
            approval_check(folder,r);approval=True
        except Invalid:
            pass
        integration_ready=False
        if r["status"]=="ready-for-integration":
            try: readiness(folder,r);integration_check(r);integration_ready=True
            except Invalid: pass
        rows.append({"id":x["id"],"slug":x["slug"],"workspace":str(root),"state":r["status"],
                     "scopeApproved":approval,"integrationReady":integration_ready,"dependsOn":x.get("dependsOn",[]),"readyTasks":ready_tasks(r),
                     "parked":assumption_blockers(r)})
    states={x["id"]:x["state"] for x in rows}
    active=[x for x in rows if x["state"] in {"implementing","reviewing","verifying","reconciling","integrating","partially-integrated"}]
    runnable=[x for x in rows if x["state"] in {"approved","ready-for-integration"} and x["scopeApproved"] and
              all(states[d]=="delivered" for d in x["dependsOn"]) and ((x["state"]=="approved" and x["readyTasks"]) or x["integrationReady"])]
    return {"id":batch["id"],"maxParallel":batch["maxParallel"],"active":len(active),"items":rows,
            "dispatchable":[x["id"] for x in runnable[:max(0,batch["maxParallel"]-len(active))]],
            "note":"Candidate scheduling only; revalidate live context, path overlap, authorization, budgets and receipts before dispatch."}

def create_batch(record,out):
    require(record.get("authorizationEvidence") and record.get("testFloor") and record.get("budget"),"batch approval, test floor and budget required")
    batch={**record,"id":str(uuid.uuid4()),"created":now()}
    batch_state(batch)
    path=Path(out)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f: f.write(encoded(batch))
    return batch

def validate_installed(workspace):
    root=Path(workspace).resolve()
    lock_=read(safe(root,".engineering/foundation.lock.json"))
    changed=[]
    for rel,h in lock_["managed"].items():
        managed_path(rel)
        p=safe(root,rel)
        if not p.is_file() or file_hash(p)!=h: changed.append(rel)
    require(not changed,"managed profile drift: "+", ".join(changed))
    require(digest(read(safe(root,".engineering/profile.json")))==lock_["profileDigest"],"installed profile digest mismatch")
    return {"managedCount":len(lock_["managed"]),"profileDigest":lock_["profileDigest"],"valid":True,
            "note":"File integrity only; verify actual client discovery, permissions and MCP."}

def managed_path(rel):
    # Limit upgrade write/delete to actual native projection namespaces.
    p=Path(rel)
    require(not p.is_absolute() and ".." not in p.parts and "\\" not in rel,"unsafe managed path")
    parts=p.parts
    if parts and parts[0]==".engineering":
        require(len(parts)>1 and parts[1] not in {"local",".update.lock",".provision.lock"},"local state is never managed")
    elif len(parts)>=3 and parts[0] in {".claude",".cursor"}:
        require(parts[1] in {"agents","skills","rules"} and parts[2].startswith(("gm-","workspace-")),"not an engineering projection")
    else:
        raise Invalid("unmanaged path: "+rel)
    return rel

def update_plan(workspace,p):
    workspace=Path(workspace).resolve()
    validate_profile(p)
    require(p["analysis"]["status"]=="reviewed","update profile requires reviewed analysis")
    require(p["analysis"]["documentationAudit"] in {"reviewed","not-applicable"},"documentation audit incomplete")
    require(set(p["analysis"]["coverage"])=={r["name"] for r in p["repositories"]},"update coverage incomplete")
    current=inventory(workspace)
    require(digest(current)==p["inventoryDigest"],"workspace inventory changed; reanalyse")
    validate_instruction_migration(p,current["instructionAudit"])
    baseline=read(safe(workspace,".engineering/foundation.lock.json"))
    desired=provision_files(p)
    changes=[]
    for rel in sorted(set(baseline["managed"])|set(desired)):
        managed_path(rel)
        path=safe(workspace,rel)
        require(not path.exists() or path.is_file(),"managed target is not a file")
        old=baseline["managed"].get(rel)
        current=file_hash(path) if path.is_file() else None
        new=hashlib.sha256(desired[rel]).hexdigest() if rel in desired else None
        if rel==".engineering/foundation.lock.json": action="replace-lock"
        elif current==new: action="unchanged"
        elif old is None and current is None: action="add"
        elif old is not None and current==old: action="remove" if new is None else "replace"
        else: action="conflict"
        changes.append({"path":rel,"baseline":old,"current":current,"desired":new,"action":action})
    result={"profileDigest":digest(p),"oldProfileDigest":baseline["profileDigest"],"changes":changes}
    result["digest"]=digest(result)
    return result

def apply_update(workspace,p,approval):
    workspace=Path(workspace).resolve()
    with lock(safe(workspace,".engineering/.update.lock")):
        plan=update_plan(workspace,p)
        require(plan["digest"]==approval,"update approval digest mismatch")
        require(not any(x["action"]=="conflict" for x in plan["changes"]),"locally modified files require reviewed reconciliation; no writes performed")
        desired=provision_files(p)
        # Preflight; the lock serializes this utility, not arbitrary editors.
        for x in plan["changes"]:
            path=safe(workspace,x["path"])
            require((file_hash(path) if path.is_file() else None)==x["current"],"file changed during update")
        applied=[]
        for x in sorted(plan["changes"],key=lambda x:x["action"]=="replace-lock"):
            if x["action"]=="unchanged": continue
            path=safe(workspace,x["path"])
            require((file_hash(path) if path.is_file() else None)==x["current"],"file changed during update; inspect partial changes before retry")
            if x["action"]=="remove": path.unlink()
            else: atomic(path,desired[x["path"]])
            applied.append(x["path"])
    return {"applied":applied,"profileDigest":plan["profileDigest"],"note":"Revalidate installed files and actual providers; update is not a Git commit."}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    sub.add_parser("validate-foundation")
    a=sub.add_parser("inventory");a.add_argument("--workspace",required=True);a.add_argument("--out",required=True)
    a=sub.add_parser("audit-instructions");a.add_argument("--workspace",required=True);a.add_argument("--out",required=True)
    a=sub.add_parser("draft");a.add_argument("--inventory",required=True);a.add_argument("--out",required=True)
    a=sub.add_parser("validate-profile");a.add_argument("--profile",required=True)
    a=sub.add_parser("provision");a.add_argument("--workspace",required=True);a.add_argument("--profile",required=True);a.add_argument("--approval-sha",required=True)
    a=sub.add_parser("new-work-item");a.add_argument("--workspace",required=True);a.add_argument("--slug",required=True);a.add_argument("--title",required=True)
    a=sub.add_parser("status");a.add_argument("--workspace",required=True)
    a=sub.add_parser("transition");a.add_argument("--item",required=True);a.add_argument("--from",dest="expected",required=True);a.add_argument("--to",required=True)
    a=sub.add_parser("scope-digest");a.add_argument("--item",required=True)
    a=sub.add_parser("validate-delivery");a.add_argument("--item",required=True);a.add_argument("--closure",action="store_true")
    a=sub.add_parser("check-operation");a.add_argument("--item",required=True);a.add_argument("--operation",required=True);a.add_argument("--repository",required=True)
    a=sub.add_parser("bind-integration");a.add_argument("--item",required=True)
    a=sub.add_parser("validate-installed");a.add_argument("--workspace",required=True)
    a=sub.add_parser("ready-tasks");a.add_argument("--item",required=True)
    a=sub.add_parser("task-transition");a.add_argument("--item",required=True);a.add_argument("--id",required=True);a.add_argument("--from",dest="expected",required=True);a.add_argument("--to",required=True);a.add_argument("--evidence")
    a=sub.add_parser("record-assumption");a.add_argument("--item",required=True);a.add_argument("--record",required=True)
    a=sub.add_parser("resolve-assumption");a.add_argument("--item",required=True);a.add_argument("--id",required=True);a.add_argument("--decision",required=True);a.add_argument("--evidence",required=True);a.add_argument("--changed-answer",action="store_true")
    a=sub.add_parser("project-context");a.add_argument("--item",required=True);a.add_argument("--summary",required=True)
    a=sub.add_parser("check-projection");a.add_argument("--item",required=True)
    a=sub.add_parser("checkpoint");a.add_argument("--workspace",required=True);a.add_argument("--item",required=True);a.add_argument("--record",required=True)
    a=sub.add_parser("resume-check");a.add_argument("--workspace",required=True);a.add_argument("--item",required=True);a.add_argument("--checkpoint",required=True)
    a=sub.add_parser("record-event");a.add_argument("--item",required=True);a.add_argument("--record",required=True)
    a=sub.add_parser("execution-status");a.add_argument("--item",required=True)
    a=sub.add_parser("create-batch");a.add_argument("--record",required=True);a.add_argument("--out",required=True)
    a=sub.add_parser("batch-status");a.add_argument("--batch",required=True)
    a=sub.add_parser("update-plan");a.add_argument("--workspace",required=True);a.add_argument("--profile",required=True)
    a=sub.add_parser("apply-update");a.add_argument("--workspace",required=True);a.add_argument("--profile",required=True);a.add_argument("--approval-sha",required=True)
    args=parser.parse_args(argv)
    try:
        if args.cmd=="validate-foundation":
            f=validate_foundation(); result={"version":f["version"],"skills":len(f["coreSkills"]+f["optionalSkills"]),"agents":len(f["agents"]),"workflows":len(f["workflows"])}
        elif args.cmd=="inventory":
            result=inventory(args.workspace);atomic(args.out,encoded(result))
        elif args.cmd=="audit-instructions":
            result=inventory(args.workspace)["instructionAudit"];atomic(args.out,encoded(result))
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
        elif args.cmd=="check-operation":
            result=check_operation(args.item,args.operation,args.repository)
        elif args.cmd=="bind-integration":
            result=bind_integration(args.item)
        elif args.cmd=="validate-installed":
            result=validate_installed(args.workspace)
        elif args.cmd=="ready-tasks":
            _,r=require_item(args.item);result={"readyTasks":ready_tasks(r),"blockedTasks":assumption_blockers(r)}
        elif args.cmd=="task-transition":
            result=task_transition(args.item,args.id,args.expected,args.to,args.evidence)
        elif args.cmd=="record-assumption":
            result=record_assumption(args.item,read(args.record))
        elif args.cmd=="resolve-assumption":
            result=resolve_assumption(args.item,args.id,args.decision,args.evidence,args.changed_answer)
        elif args.cmd=="project-context":
            result=project_context(args.item,Path(args.summary).read_text(encoding="utf-8"))
        elif args.cmd=="check-projection":
            result=check_projection(args.item)
        elif args.cmd=="checkpoint":
            result=checkpoint(args.workspace,args.item,read(args.record))
        elif args.cmd=="resume-check":
            result=resume_check(args.workspace,args.item,args.checkpoint)
        elif args.cmd=="record-event":
            result=record_event(args.item,read(args.record))
        elif args.cmd=="execution-status":
            result=execution_status(args.item)
        elif args.cmd=="create-batch":
            result=create_batch(read(args.record),args.out)
        elif args.cmd=="batch-status":
            result=batch_state(read(args.batch))
        elif args.cmd=="update-plan":
            result=update_plan(args.workspace,read(args.profile))
        elif args.cmd=="apply-update":
            result=apply_update(args.workspace,read(args.profile),args.approval_sha)
        else:
            folder=Path(args.item);r=read(safe(folder,"work-item.json"));readiness(folder,r)
            if args.closure: closure(r)
            result={"recordValidation":"passed","note":"Evidence presence validated; independently confirm actual receipts and approvals."}
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0
    except (Invalid,KeyError,TypeError,ValueError,OSError,AttributeError) as e:
        print(f"engineering: {e}",file=sys.stderr)
        return 1

if __name__=="__main__":
    sys.exit(main())
