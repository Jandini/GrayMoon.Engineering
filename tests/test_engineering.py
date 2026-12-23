# REFERENCE ONLY. Tests of tools/engineering.py, kept with it until it is retired.
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("engineering",ROOT/"tools/engineering.py")
e=importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/"Product").mkdir()
        (self.root/"GrayMoon.Engineering").mkdir()
        (self.root/"Product/app.csproj").write_text("<Project><PropertyGroup><TargetFramework>net10.0</TargetFramework><PublishAot>true</PublishAot></PropertyGroup></Project>",encoding="utf-8")
        (self.root/"graymoon.json").write_text(json.dumps({"repositories":[{"name":"Product"},{"name":"GrayMoon.Engineering","reference":True}]}),encoding="utf-8")
    def review_assessment(self,p):
        a=p["workspaceAssessment"]
        a["status"]="reviewed"
        for area in a["areas"].values():
            area.update(status="assessed",evidence=["fixture"],strengths=["fixture"],limitations=[])
        a["gitPolicy"]["rationale"]="Fixture reviewed"
        return p
    def reviewed(self):
        p=e.draft(e.inventory(self.root))
        p["analysis"].update(status="reviewed",coverage=["Product"],documentationAudit="reviewed")
        p["analysis"]["instructionAudit"]["status"]="reviewed"
        return self.review_assessment(p)
    def test_foundation(self):
        f=e.validate_foundation()
        self.assertEqual(len(f["agents"]),14)
        self.assertEqual(len(f["coreSkills"]+f["optionalSkills"]),28)
        self.assertFalse(set(f["coreSkills"]+f["optionalSkills"])&{"gm-"+w for w in f["workflows"]})
    def test_inventory_excludes_foundation(self):
        i=e.inventory(self.root)
        self.assertEqual([r["name"] for r in i["repositories"]],["Product"])
        self.assertEqual(i["excluded"][0]["name"],"GrayMoon.Engineering")
        self.assertIn("gm-native-aot",e.draft(i)["optionalSkills"])
        self.assertEqual(i["graphReadiness"],"unverified")
    def test_independent_graymoon_repositories_without_submodules(self):
        def git(root,*args):
            return subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True,text=True).stdout.strip()
        git(self.root,"init","-q")
        (self.root/".gitignore").write_text("/Product/\n/FeatureCheckout/\n/EngineeringReference/\n/Unmanaged/\n/GrayMoon.Engineering/\n",encoding="utf-8")
        git(self.root,"add",".gitignore","graymoon.json")
        git(self.root,"-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","workspace")
        product=self.root/"Product"
        git(product,"init","-q")
        git(product,"add","app.csproj")
        git(product,"-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","product")
        git(product,"worktree","add","--detach",str(self.root/"FeatureCheckout"))
        (self.root/"EngineeringReference").mkdir()
        (self.root/"Unmanaged").mkdir()
        git(self.root/"Unmanaged","init","-q")
        manifest={"version":2,"repositories":[{"name":"Product"},{"name":"FeatureCheckout"},{"name":"EngineeringReference","reference":True,"repositoryUrl":"https://github.com/Jandini/GrayMoon.Engineering.git"}]}
        (self.root/"graymoon.json").write_text(json.dumps(manifest),encoding="utf-8")
        i=e.inventory(self.root)
        self.assertEqual([r["name"] for r in i["repositories"]],["Product","FeatureCheckout"])
        self.assertEqual([r["name"] for r in i["excluded"]],["EngineeringReference"])
        self.assertEqual(i["repositories"][0]["revision"],git(product,"rev-parse","HEAD"))
        self.assertEqual(i["repositories"][1]["revision"],git(self.root/"FeatureCheckout","rev-parse","HEAD"))
        self.assertTrue((self.root/"FeatureCheckout/.git").is_file())
        p=e.draft(i)
        p["analysis"].update(status="reviewed",coverage=["Product","FeatureCheckout"],documentationAudit="reviewed")
        p["analysis"]["instructionAudit"]["status"]="reviewed"
        self.review_assessment(p)
        e.provision(self.root,p,e.digest(p))
        self.assertFalse((self.root/".gitmodules").exists())
        self.assertFalse(any(line.startswith("160000 ") for line in git(self.root,"ls-files","--stage").splitlines()))
        self.assertTrue((self.root/"Product/.git").is_dir())
        self.assertTrue((self.root/"FeatureCheckout/.git").is_file())

    def test_provision_and_idempotence(self):
        p=self.reviewed()
        r=e.provision(self.root,p,e.digest(p))
        self.assertGreater(r["managedCount"],100)
        self.assertTrue((self.root/".claude/agents/gm-lead.md").is_file())
        self.assertTrue((self.root/".cursor/skills/gm-develop/SKILL.md").is_file())
        self.assertTrue((self.root/".engineering/tools/engineering.py").is_file())
        self.assertEqual(e.provision(self.root,p,e.digest(p))["written"],[])
    def test_provision_refuses_draft_stale_and_conflict(self):
        p=e.draft(e.inventory(self.root))
        with self.assertRaises(e.Invalid): e.provision(self.root,p,e.digest(p))
        p=self.reviewed()
        with self.assertRaises(e.Invalid): e.provision(self.root,p,"wrong")
        path=self.root/".claude/agents/gm-lead.md"
        path.parent.mkdir(parents=True);path.write_text("existing",encoding="utf-8")
        with self.assertRaises(e.Invalid): e.provision(self.root,p,e.digest(p))
        self.assertFalse((self.root/".engineering").exists())
        self.assertEqual(path.read_text(encoding="utf-8"),"existing")
    def test_specialization_preserves_base(self):
        p=self.reviewed()
        p["specializations"]=[{"id":"aot-reviewer","extends":"technical-reviewer","skills":["gm-native-aot"],"instructions":"Inspect native output.","evidence":["Product/app.csproj"],"activation":"AOT target","gates":["native-publish"]}]
        p["workflowExtensions"]=[{"workflow":"develop","id":"aot-check","after":"verify","role":"aot-reviewer","skill":"gm-native-aot","reason":"Native verification"}]
        e.validate_profile(p)
        fs=e.provision_files(p)
        w=json.loads(fs[".engineering/workflows/develop.json"])
        ids=[x["id"] for x in w["steps"]]
        self.assertLess(ids.index("verify"),ids.index("aot-check"))
        self.assertLess(ids.index("aot-check"),ids.index("reconcile"))
        self.assertIn("gm-native-aot",json.loads(fs[".engineering/agents/aot-reviewer.json"])["skills"])
        self.assertEqual(json.loads(fs[".engineering/agents/aot-reviewer.json"])["permissionIntent"],"read-only")
    def make_item(self,slug="risk-work",tasks=None):
        e.new_item(self.root,slug,slug)
        folder=e.work_root(self.root)/slug
        r=e.read(folder/"work-item.json")
        r["tasks"]=tasks or [{"id":"a","status":"pending"},{"id":"b","dependsOn":["a"],"status":"pending"},{"id":"independent","status":"pending"}]
        r["approvals"]["scope"]={"digest":e.scope_digest(folder),"approvedBy":"owner","evidence":"fixture"}
        r["status"]="implementing"
        e.atomic(folder/"work-item.json",e.encoded(r))
        return folder
    def test_assumption_parks_only_dependent_work_and_rework(self):
        folder=self.make_item()
        a=e.record_assumption(folder,{"question":"Change public API?","proposedAnswer":"Keep it","rationale":"Compatibility","reversibility":"low","risk":"high","affectedTasks":["a"]})
        self.assertEqual(set(a["blockedTasks"]),{"a","b"})
        self.assertEqual(a["readyTasks"],["independent"])
        with self.assertRaises(e.Invalid): e.task_transition(folder,"a","pending","running")
        e.task_transition(folder,"independent","pending","running")
        with self.assertRaises(e.Invalid): e.task_transition(folder,"independent","running","done")
        e.task_transition(folder,"independent","running","done","test receipt")
        result=e.resolve_assumption(folder,a["assumption"]["id"],"rejected","user decision")
        self.assertEqual(result["status"],"awaiting-approval")
        self.assertNotIn("scope",e.read(folder/"work-item.json")["approvals"])
    def test_projection_and_event_integrity(self):
        folder=self.make_item()
        p=e.project_context(folder,"Criterion 1, source-linked summary.")
        self.assertEqual(e.check_projection(folder)["scopeDigest"],p["scopeDigest"])
        e.record_event(folder,{"step":"build","status":"started","model":"sonnet"})
        e.record_event(folder,{"step":"build","status":"passed","tokens":10,"durationMs":20,"evidence":["receipt"]})
        s=e.execution_status(folder)
        self.assertEqual(s["eventCount"],2)
        self.assertEqual(s["steps"][0]["status"],"passed")
        self.assertEqual(s["reportedTokens"],10)
        (folder/"design.md").write_text("changed",encoding="utf-8")
        with self.assertRaises(e.Invalid): e.check_projection(folder)
    def test_batch_dependency_and_budget(self):
        a=self.make_item("first");b=self.make_item("second")
        for f in (a,b):
            r=e.read(f/"work-item.json");r["status"]="approved";e.atomic(f/"work-item.json",e.encoded(r))
        ar=e.read(a/"work-item.json");br=e.read(b/"work-item.json")
        record={"authorizationEvidence":"fixture","testFloor":"full","budget":{"maxTokens":1000},"maxParallel":1,"items":[{"id":ar["id"],"workspace":str(self.root),"slug":"first"},{"id":br["id"],"workspace":str(self.root),"slug":"second","dependsOn":[ar["id"]]}]}
        batch=e.create_batch(record,self.root/"batch.json")
        self.assertEqual(e.batch_state(batch)["dispatchable"],[ar["id"]])
        ar["status"]="delivered";e.atomic(a/"work-item.json",e.encoded(ar))
        self.assertEqual(e.batch_state(batch)["dispatchable"],[br["id"]])
    def test_installed_integrity_and_update_conflict(self):
        p=self.reviewed()
        e.provision(self.root,p,e.digest(p))
        self.assertTrue(e.validate_installed(self.root)["valid"])
        self.assertFalse(any(x["action"]=="conflict" for x in e.update_plan(self.root,p)["changes"]))
        path=self.root/".claude/agents/gm-lead.md"
        path.write_text("locally edited",encoding="utf-8")
        with self.assertRaises(e.Invalid): e.validate_installed(self.root)
        plan=e.update_plan(self.root,p)
        self.assertTrue(any(x["action"]=="conflict" for x in plan["changes"]))
        with self.assertRaises(e.Invalid): e.apply_update(self.root,p,plan["digest"])
        self.assertEqual(path.read_text(encoding="utf-8"),"locally edited")
    def test_custom_skill_and_duplicate_owner(self):
        p=self.reviewed()
        p["domains"]=[{"id":"worker","owner":"Product","architecture":"docs/worker.md","evidence":["Product/app.csproj"]}]
        s={"id":"workspace-worker-protocol","responsibility":"worker-protocol-contract","domain":"worker","activation":"Worker protocol change","instructions":"Verify the protocol.","output":"Protocol evidence","evidence":["Product/app.csproj"]}
        p["customSkills"]=[s]
        e.validate_profile(p)
        self.assertIn(".claude/skills/workspace-worker-protocol/SKILL.md",e.provision_files(p))
        s["responsibility"]="symbol-discovery"
        with self.assertRaises(e.Invalid): e.validate_profile(p)
    def test_checkpoint_detects_changed_source(self):
        repo=self.root/"Product"
        def git(*args):
            subprocess.run(["git","-C",str(repo),*args],check=True,capture_output=True)
        git("init","-q")
        git("config","user.name","Fixture")
        git("config","user.email","fixture@example.invalid")
        git("add","app.csproj");git("commit","-qm","fixture")
        f=self.make_item("checkpoint-feature")
        r=e.read(f/"work-item.json");r["repositories"]=["Product"];e.atomic(f/"work-item.json",e.encoded(r))
        cp=e.checkpoint(self.root,f,{"phase":"implement","nextAction":"run tests","evidence":["fixture"],"operationReceipts":[]})
        self.assertEqual(e.resume_check(self.root,f,cp["id"])["checkpoint"]["id"],cp["id"])
        (repo/"app.csproj").write_text("<Project/>",encoding="utf-8")
        with self.assertRaises(e.Invalid):e.resume_check(self.root,f,cp["id"])
    def test_installed_cli_and_reference_selection(self):
        p=self.reviewed()
        e.provision(self.root,p,e.digest(p))
        tool=self.root/".engineering/tools/engineering.py"
        x=subprocess.run([sys.executable,str(tool),"validate-installed","--workspace",str(self.root)],capture_output=True,text=True)
        self.assertEqual(x.returncode,0,x.stderr)
        x=subprocess.run([sys.executable,str(tool),"new-work-item","--workspace",str(self.root),"--slug","standalone","--title","Standalone"],capture_output=True,text=True)
        self.assertEqual(x.returncode,0,x.stderr)
        self.assertTrue((self.root/".engineering/catalogue/upstream/usualexpat/LICENSE").is_file())
        self.assertTrue((self.root/".claude/skills/gm-develop/SKILL.md").is_file())
        self.assertIn("disable-model-invocation: true",(self.root/".claude/skills/gm-develop/SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("catalogue/upstream/usualexpat",(self.root/".claude/skills/gm-context/SKILL.md").read_text(encoding="utf-8"))
        self.assertFalse((self.root/".engineering/catalogue/upstream/dotnet/plugins/dotnet11/skills/system-text-json-net11/REFERENCE.md").exists())
        self.assertFalse((self.root/".engineering/catalogue/upstream/dotnet/plugins/dotnet-blazor/skills/author-component/REFERENCE.md").exists())
    def test_clean_update_applies_new_reviewed_model(self):
        p=self.reviewed()
        e.provision(self.root,p,e.digest(p))
        p["models"]["lead"]="sonnet"
        plan=e.update_plan(self.root,p)
        with self.assertRaises(e.Invalid):e.apply_update(self.root,p,"wrong")
        e.apply_update(self.root,p,plan["digest"])
        self.assertTrue(e.validate_installed(self.root)["valid"])
        self.assertIn("model: sonnet",(self.root/".claude/agents/gm-lead.md").read_text(encoding="utf-8"))
    def test_legacy_instruction_audit_and_migration(self):
        product=self.root/"Product"
        (self.root/"AGENTS.md").write_text("# Workspace\n\n## Shared\nUse graph first.\n\n## Policy\nRequire approval.\n",encoding="utf-8")
        (product/"AGENTS.md").write_text("# Product\n\n## Shared\nUse graph first.\n\n## Local\nBuild own solution.\n",encoding="utf-8")
        (product/"CLAUDE.md").write_text("# Claude\n\n## Shared\nUse graph first.\n\n## Local\nBuild another solution.\n",encoding="utf-8")
        (product/"GEMINI.md").write_text("# Gemini\n\n## Shared\nUse graph first.\n\n## Local\nBuild own solution.\n",encoding="utf-8")
        rules=self.root/".cursor/rules";rules.mkdir(parents=True)
        (rules/"local.mdc").write_text("## Shared\nUse graph first.\n",encoding="utf-8")
        (self.root/"GrayMoon.Engineering"/"AGENTS.md").write_text("Must not be included",encoding="utf-8")
        audit=e.inventory(self.root)["instructionAudit"]
        self.assertEqual(len(audit["files"]),5)
        self.assertTrue(any(x["heading"]=="shared" and len(x["locations"])==5 for x in audit["exactRepeatedSections"]))
        self.assertTrue(any(x["heading"]=="local" for x in audit["sameHeadingDifferentContent"]))
        self.assertTrue(audit["clientVariants"][0]["differentBodies"])
        p=self.reviewed()
        original=(product/"CLAUDE.md").read_bytes()
        e.validate_instruction_migration(p,audit)
        bad=copy.deepcopy(p);bad["instructionMigration"].pop()
        with self.assertRaises(e.Invalid): e.validate_instruction_migration(bad,audit)
        e.provision(self.root,p,e.digest(p))
        self.assertEqual((product/"CLAUDE.md").read_bytes(),original)
        self.assertEqual(e.inventory(self.root)["instructionAudit"],audit)
        (product/"GEMINI.md").write_text("different policy",encoding="utf-8")
        with self.assertRaises(e.Invalid): e.provision(self.root,p,e.digest(p))
    def test_reference_instructions_cannot_be_migrated(self):
        r=self.root/"External";r.mkdir();(r/"AGENTS.md").write_text("## Rule\nExternal",encoding="utf-8")
        m=e.read(self.root/"graymoon.json");m["repositories"].append({"name":"External","reference":True})
        e.atomic(self.root/"graymoon.json",e.encoded(m))
        inv=e.inventory(self.root);p=e.draft(inv)
        p["analysis"]["instructionAudit"]["status"]="reviewed"
        self.assertTrue(e.validate_instruction_migration(p,inv["instructionAudit"]))
        p["instructionMigration"][0]["action"]="retire"
        with self.assertRaises(e.Invalid): e.validate_instruction_migration(p,inv["instructionAudit"])

    def test_assessment_required_and_legacy_policy_safe(self):
        p=self.reviewed()
        self.assertEqual(set(p["workspaceAssessment"]["areas"]),set(e.ASSESSMENT_AREAS))
        self.assertEqual(p["autonomyPolicy"]["mode"],"interactive")
        self.assertEqual(p["autonomyPolicy"]["allowedOperations"],[])
        bad=copy.deepcopy(p);bad["workspaceAssessment"]["areas"].pop("git-autonomy")
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
        bad=copy.deepcopy(p);bad["workspaceAssessment"]["areas"]["build-ci"]["evidence"]=[]
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
        bad=copy.deepcopy(p);bad["workspaceAssessment"]["inventoryDigest"]="wrong"
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
        bad=copy.deepcopy(p);bad["autonomyPolicy"]["mode"]="autonomous-delivery"
        bad["autonomyPolicy"]["allowedOperations"]=["commit"]
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
        p["autonomyPolicy"].update(mode="supervised-autonomous",allowedOperations=["commit"],migrationStatus="completed",migrationEvidence=["fixture"],runtimeEvidence=["fixture"])
        e.validate_profile(p)
        bad=copy.deepcopy(p);bad["autonomyPolicy"]["allowedOperations"].append("merge-eligible-prs")
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
        bad=copy.deepcopy(p);bad["autonomyPolicy"]["allowedOperations"].append("force-push")
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
        bad=copy.deepcopy(p);bad["workspaceAssessment"]["gitPolicy"]["legacyRules"]=[{"source":"AGENTS.md","action":"defer","reason":"unresolved"}]
        with self.assertRaises(e.Invalid):e.validate_profile(bad)
    def autonomy_fixture(self,mode="autonomous-delivery"):
        product=self.root/"Product"
        def git(*args):
            return subprocess.run(["git","-C",str(product),*args],check=True,capture_output=True,text=True).stdout.strip()
        git("init","-q");git("add","app.csproj")
        git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","source")
        p=self.reviewed()
        ops=["commit","push"]+(["merge-eligible-prs"] if mode=="autonomous-delivery" else [])
        p["autonomyPolicy"].update(mode=mode,allowedOperations=ops,migrationStatus="completed",migrationEvidence=["fixture"],runtimeEvidence=["fixture"])
        e.provision(self.root,p,e.digest(p))
        f=self.make_item("autonomy-feature")
        r=e.read(f/"work-item.json");r["repositories"]=["Product"];r["revisions"]={"Product":git("rev-parse","HEAD")}
        r["approvals"]["workflow"]={"featureId":r["id"],"scopeDigest":e.scope_digest(f),"profileDigest":e.digest(p),"featureRoot":str(self.root),"repositories":["Product"],"operations":ops,"approvedBy":"owner","evidence":"fixture explicit workflow consent","expiresAt":"2099-01-01T00:00:00Z","revoked":False}
        e.atomic(f/"work-item.json",e.encoded(r))
        return f,r
    def test_workflow_grant_scope_expiry_reference_and_drift(self):
        f,r=self.autonomy_fixture()
        self.assertEqual(e.check_operation(f,"commit","Product")["recordValidation"],"passed")
        for op,repo in [("force-push","Product"),("commit","Other"),("merge-eligible-prs","Product")]:
            with self.assertRaises(e.Invalid):e.check_operation(f,op,repo)
        for key,value in [("expiresAt","2000-01-01T00:00:00Z"),("revoked",True),("featureRoot",str(self.root/"Other")),("profileDigest","wrong"),("scopeDigest","wrong")]:
            bad=copy.deepcopy(r);bad["approvals"]["workflow"][key]=value;e.atomic(f/"work-item.json",e.encoded(bad))
            with self.assertRaises(e.Invalid):e.check_operation(f,"commit","Product")
        e.atomic(f/"work-item.json",e.encoded(r))
        manifest=e.read(self.root/"graymoon.json");manifest["repositories"][0]["reference"]=True
        e.atomic(self.root/"graymoon.json",e.encoded(manifest))
        with self.assertRaises(e.Invalid):e.check_operation(f,"commit","Product")
        manifest["repositories"][0]["reference"]=False;e.atomic(self.root/"graymoon.json",e.encoded(manifest))
        (f/"spec.md").write_text("material change",encoding="utf-8")
        with self.assertRaises(e.Invalid):e.check_operation(f,"commit","Product")
    def test_autonomous_binding_requires_verified_revisions(self):
        f,r=self.autonomy_fixture()
        scope=e.scope_digest(f)
        r["tasks"]=[{"id":"one","status":"done","completionEvidence":"fixture","scopeDigest":scope}]
        r["status"]="ready-for-integration"
        r["gates"]={g:{"status":"pass","revisions":copy.deepcopy(r["revisions"]),"scopeDigest":scope,"evidence":"fixture","reviewedBy":"reviewer","implementedBy":"developer"} for g in e.GATES}
        r["dispositions"]=[{"path":n,"action":"retain","evidence":"fixture","completed":True} for n in ("spec.md","design.md","plan.md")]
        (f/"delivery.md").write_text("# Verified delivery",encoding="utf-8")
        e.atomic(f/"work-item.json",e.encoded(r))
        with self.assertRaises(e.Invalid):e.check_operation(f,"merge-eligible-prs","Product")
        b=e.bind_integration(f)["integration"]
        self.assertEqual(b["evidence"],r["approvals"]["workflow"]["evidence"])
        self.assertEqual(b["revisions"],r["revisions"])
        e.check_operation(f,"merge-eligible-prs","Product")
        e.transition(f,"ready-for-integration","integrating")
        r=e.read(f/"work-item.json");r["approvals"]["workflow"]["revoked"]=True;e.atomic(f/"work-item.json",e.encoded(r))
        with self.assertRaises(e.Invalid):e.check_operation(f,"merge-eligible-prs","Product")
    def test_supervised_cannot_bind_merge(self):
        f,r=self.autonomy_fixture("supervised-autonomous")
        e.check_operation(f,"push","Product")
        with self.assertRaises(e.Invalid):e.workflow_grant(f,r,"merge-eligible-prs","Product",binding=True)

    def test_path_escape(self):
        with self.assertRaises(e.Invalid):e.safe(self.root,"../escape")
    def test_task_cycle_and_ready(self):
        with self.assertRaises(e.Invalid): e.validate_tasks([{"id":"a","dependsOn":["b"],"status":"pending"},{"id":"b","dependsOn":["a"],"status":"pending"}])
        self.assertEqual(e.validate_tasks([{"id":"a","status":"done"},{"id":"b","dependsOn":["a"],"status":"pending"},{"id":"c","status":"parked"}]),["b"])
        self.assertEqual(e.validate_tasks([{"id":"a","status":"pending"},{"id":"b","dependsOn":["a"],"status":"pending"}]),["a"])
        with self.assertRaises(e.Invalid): e.validate_tasks([{"id":"a","status":"pending"},{"id":"b","dependsOn":["a"],"status":"done"}])
    def test_approval_invalidated_and_illegal_transition(self):
        e.new_item(self.root,"feature-one","Feature one")
        folder=e.work_root(self.root)/"feature-one"
        e.transition(folder,"draft","awaiting-approval")
        with self.assertRaises(e.Invalid): e.transition(folder,"awaiting-approval","approved")
        r=e.read(folder/"work-item.json")
        r["approvals"]["scope"]={"digest":e.scope_digest(folder),"approvedBy":"owner","evidence":"fixture"}
        e.atomic(folder/"work-item.json",e.encoded(r))
        e.transition(folder,"awaiting-approval","approved")
        (folder/"spec.md").write_text("changed",encoding="utf-8")
        with self.assertRaises(e.Invalid):e.transition(folder,"approved","implementing")
        with self.assertRaises(e.Invalid):e.transition(folder,"approved","delivered")
    def test_partial_delivery_and_stale_gates(self):
        e.new_item(self.root,"feature-two","Feature two")
        folder=e.work_root(self.root)/"feature-two"
        r=e.read(folder/"work-item.json")
        r["repositories"]=["Product","Other"];r["revisions"]={"Product":"a"*40,"Other":"b"*40}
        r["tasks"]=[{"id":"one","status":"done","completionEvidence":"fixture","scopeDigest":e.scope_digest(folder)}]
        r["approvals"]["scope"]={"digest":e.scope_digest(folder),"approvedBy":"owner","evidence":"fixture"}
        r["approvals"]["integration"]={"revisions":r["revisions"],"scopeDigest":e.scope_digest(folder),"approvedBy":"owner","evidence":"fixture"}
        r["gates"]={g:{"status":"pass","revisions":copy.deepcopy(r["revisions"]),"scopeDigest":e.scope_digest(folder),"evidence":"fixture","reviewedBy":"reviewer","implementedBy":"developer"} for g in e.GATES}
        r["dispositions"]=[{"path":n,"action":"retain","evidence":"fixture","completed":True} for n in ("spec.md","design.md","plan.md")]
        r["retentionEvidence"]="fixture"
        (folder/"delivery.md").write_text("# Delivery\nVerified behavior and receipts.",encoding="utf-8")
        e.readiness(folder,r)
        r["integration"]={"Product":{"status":"integrated","sourceRevision":"a"*40,"mergedRevision":"c"*40,"receipt":"fixture"}}
        with self.assertRaises(e.Invalid):e.closure(r)
        r["integration"]["Other"]={"status":"integrated","sourceRevision":"b"*40,"mergedRevision":"d"*40,"receipt":"fixture"}
        e.closure(r)
        r["revisions"]["Product"]="e"*40
        with self.assertRaises(e.Invalid):e.readiness(folder,r)

if __name__=="__main__":
    unittest.main()
