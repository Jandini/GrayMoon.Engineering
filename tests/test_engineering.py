import copy
import importlib.util
import json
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
    def reviewed(self):
        p=e.draft(e.inventory(self.root))
        p["analysis"].update(status="reviewed",coverage=["Product"],documentationAudit="reviewed")
        return p
    def test_foundation(self):
        f=e.validate_foundation()
        self.assertEqual(len(f["agents"]),14)
        self.assertEqual(len(f["coreSkills"]+f["optionalSkills"]),36)
    def test_inventory_excludes_foundation(self):
        i=e.inventory(self.root)
        self.assertEqual([r["name"] for r in i["repositories"]],["Product"])
        self.assertEqual(i["excluded"][0]["name"],"GrayMoon.Engineering")
        self.assertIn("gm-native-aot",e.draft(i)["optionalSkills"])
        self.assertEqual(i["graphReadiness"],"unverified")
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
        p["workflowExtensions"]=[{"workflow":"develop","id":"aot-check","after":"verify","role":"aot-reviewer","reason":"Native verification"}]
        e.validate_profile(p)
        fs=e.provision_files(p)
        w=json.loads(fs[".engineering/workflows/develop.json"])
        ids=[x["id"] for x in w["steps"]]
        self.assertLess(ids.index("verify"),ids.index("aot-check"))
        self.assertLess(ids.index("aot-check"),ids.index("reconcile"))
        self.assertIn("gm-native-aot",json.loads(fs[".engineering/agents/aot-reviewer.json"])["skills"])
        self.assertEqual(json.loads(fs[".engineering/agents/aot-reviewer.json"])["permissionIntent"],"read-only")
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
        r["tasks"]=[{"id":"one","status":"done"}]
        r["approvals"]["scope"]={"digest":e.scope_digest(folder),"approvedBy":"owner","evidence":"fixture"}
        r["approvals"]["integration"]={"revisions":r["revisions"],"approvedBy":"owner","evidence":"fixture"}
        r["gates"]={g:{"status":"pass","revisions":copy.deepcopy(r["revisions"]),"evidence":"fixture","reviewedBy":"reviewer","implementedBy":"developer"} for g in e.GATES}
        r["dispositions"]=[{"path":"design.md","action":"retain","evidence":"fixture","completed":True}]
        r["retentionEvidence"]="fixture"
        e.readiness(folder,r)
        r["integration"]={"Product":{"status":"integrated","sourceRevision":"a"*40,"mergedRevision":"c"*40,"receipt":"fixture"}}
        with self.assertRaises(e.Invalid):e.closure(r)
        r["integration"]["Other"]={"status":"integrated","sourceRevision":"b"*40,"mergedRevision":"d"*40,"receipt":"fixture"}
        e.closure(r)
        r["revisions"]["Product"]="e"*40
        with self.assertRaises(e.Invalid):e.readiness(folder,r)

if __name__=="__main__":
    unittest.main()
