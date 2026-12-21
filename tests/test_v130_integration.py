"""Offline release contracts. No registry, live VPS or paid provider requests."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from test_factory import H
import test_control
from factory import deployment_plan as dp, integrations, control_secrets, monitor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import bootstrap, factory_cli, factory_mcp

CAP={"root_free_mib":40000,"data_free_mib":24000,"docker_memory_mib":24000,"docker_cpus":8,"same_filesystem":False}
PRE={"tools_lock":True,"ollama_ready":True,"ollama_model_budget_mib":2048}

class ProfileTests(unittest.TestCase):
    def test_profiles_and_aliases(self):
        self.assertEqual(set(dp.PROFILES),{"mini","lite","core","standard","full-ai","full-components"})
        self.assertEqual(dp.normalize("Full Komponen"),"full-components")
        self.assertEqual(dp.normalize("full AI"),"full-ai")
        for key in dp.PROFILES:
            self.assertTrue(dp.plan(key,capacity=CAP,prerequisites=PRE)["complete_ready"],key)
        self.assertFalse(dp.plan("mini",capacity=CAP)["optional_ai"])
        self.assertTrue(dp.plan("lite",capacity=CAP)["optional_ai"])
        self.assertFalse(dp.plan("lite",capacity=CAP,skip_ai=True)["optional_ai"])
    def test_instabox_full_holds(self):
        cap=CAP|{"root_free_mib":11264,"data_free_mib":16384,"docker_memory_mib":7987,"docker_cpus":2}
        self.assertTrue(dp.plan("lite",capacity=cap)["capacity_ok"])
        self.assertFalse(dp.plan("standard",capacity=cap)["capacity_ok"])
        p=dp.plan("full-components",capacity=cap,prerequisites=PRE)
        self.assertFalse(p["capacity_ok"])
        self.assertGreater(p["root_budget_mib"],cap["root_free_mib"])
        self.assertIn("comfyui",[x["id"] for x in p["manual"]])
    def test_shared_and_separate_filesystems(self):
        x=dp.plan("full-components",capacity=CAP,prerequisites=PRE)
        cap=CAP|{"same_filesystem":True,"root_free_mib":x["root_budget_mib"]}
        y=dp.plan("full-components",capacity=cap,prerequisites=PRE)
        self.assertFalse(y["capacity_ok"])
        cap=CAP|{"same_filesystem":True,"data_free_mib":1}
        self.assertFalse(dp.plan("full-components",capacity=cap,prerequisites=PRE)["capacity_ok"])
        self.assertFalse(dp.plan("lite")["capacity_ok"])
    def test_prereqs_are_not_ignored(self):
        x=dp.plan("full-ai",capacity=CAP)
        self.assertEqual({r["id"] for r in x["blockers"]},{"ollama","tools-pack"})
        self.assertTrue(x["capacity_ok"])
        self.assertFalse(x["complete_ready"])
    def test_selection_and_skip_agent(self):
        x=dp.plan("lite",capacity=CAP,selection=["n8n","9router"],enabled=["n8n"],present=["n8n"])
        self.assertEqual({r["id"] for r in x["targets"]},{"n8n","9router"})
        self.assertEqual(next(r for r in x["targets"] if r["id"]=="n8n")["budget_mib"],0)
        with self.assertRaises(ValueError): dp.plan("standard",capacity=CAP,skip_host_agent=True)
        with self.assertRaises(ValueError): dp.plan("lite",capacity=CAP,selection=["drive"])
    def test_full_preflight_fails_before_provisioning(self):
        with patch.object(bootstrap,"doctor",return_value={"capacity":CAP|{"root_free_mib":1000}}),patch.object(bootstrap,"needs_build",return_value=True):
            with self.assertRaisesRegex(RuntimeError,"cumulative"):
                bootstrap.preflight({},"full-components",partial=True)

class N8NTests(unittest.TestCase):
    def test_pages_sanitize(self):
        pages=[("REACHABLE",{"data":[{"id":"1","name":"A","active":False,"nodes":[{"secret":"DO_NOT_RETURN"}]}],"nextCursor":"next"}),("REACHABLE",{"data":[{"id":"2","name":"B","active":True}],"nextCursor":None})]
        with patch.object(integrations,"request_n8n",side_effect=pages) as req:
            res=integrations.workflow_list()
        self.assertEqual(res,{"status":"CONNECTED","workflows":[{"id":"1","name":"A","active":False},{"id":"2","name":"B","active":True}],"complete":True})
        self.assertEqual(req.call_args.kwargs["params"]["cursor"],"next")
    def test_page_limit_and_auth(self):
        with patch.object(integrations,"request_n8n",return_value=("REACHABLE",{"data":[],"nextCursor":"next"})) as req:
            self.assertFalse(integrations.workflow_list()["complete"]); self.assertEqual(req.call_count,5)
        with patch.object(integrations,"request_n8n",return_value=("AUTH_REQUIRED",None)):
            self.assertEqual(integrations.workflow_list()["status"],"AUTH_REQUIRED")
    def test_internal_api_key_only(self):
        client=MagicMock();client.__enter__.return_value=client
        r=client.stream.return_value.__enter__.return_value
        r.status_code=200;r.iter_bytes.return_value=[b'{"data":[]}']
        with patch.object(control_secrets,"token",return_value="test-private"),patch.object(integrations.httpx,"Client",return_value=client):
            self.assertEqual(integrations.request_n8n()[0],"REACHABLE")
        args,kwargs=client.stream.call_args
        self.assertEqual(args,("GET",integrations.N8N))
        self.assertEqual(kwargs["headers"]["X-N8N-API-KEY"],"test-private")
        self.assertNotIn("Authorization",kwargs["headers"])
    def test_import_no_duplicate_and_no_activation(self):
        t=integrations.starter("02-schedule-draft.json")
        with patch.object(integrations,"workflow_list",return_value={"status":"CONNECTED","complete":True,"workflows":[{"name":t["name"]}]}),patch.object(integrations,"request_n8n") as req:
            self.assertEqual(integrations.import_starter("02-schedule-draft.json")["status"],"EXISTS")
            req.assert_not_called()
        with patch.object(integrations,"workflow_list",return_value={"status":"CONNECTED","complete":True,"workflows":[]}),patch.object(integrations,"request_n8n",return_value=("REACHABLE",{"id":"new","active":False})) as req:
            self.assertEqual(integrations.import_starter("02-schedule-draft.json")["status"],"CREATED")
            self.assertEqual(req.call_args.args,("POST",))
            self.assertEqual(set(req.call_args.kwargs["payload"]),{"name","nodes","connections","settings"})
        with patch.object(integrations,"workflow_list",return_value={"status":"CONNECTED","complete":False,"workflows":[]}):
            self.assertEqual(integrations.import_starter("01-manual-draft.json")["status"],"HOLD")

class BridgeTests(unittest.TestCase):
    def test_invalid_input_no_network(self):
        with patch.object(factory_cli,"build_opener") as opener:
            with self.assertRaises(ValueError): factory_cli.call("draft",{"confirm":False})
            with self.assertRaises(ValueError): factory_cli.call("status",{"job_id":"../../etc/passwd"})
            with self.assertRaises(ValueError): factory_cli.call("draft",{"confirm":True,"idempotency_key":"test","title":"a","brief":"b"})
            opener.assert_not_called()
    def test_only_local_and_privacy(self):
        opener=MagicMock();r=opener.open.return_value.__enter__.return_value
        r.read.return_value=b'{"id":"ok","state":"DRAFT_QUEUED","title":"private","brief":"private"}'
        with patch.object(factory_cli,"build_opener",return_value=opener):
            value=factory_cli.call("draft",{"confirm":True,"idempotency_key":"demo","title":"Test draft","brief":"Test brief"},port=18001,token="secret")
        req=opener.open.call_args.args[0]
        self.assertEqual(req.full_url,"http://127.0.0.1:18001/api/jobs")
        self.assertEqual(value,{"id":"ok","state":"DRAFT_QUEUED"})
        self.assertIsNone(factory_cli.NoRedirect().redirect_request(None,None,302,"",{}, "https://evil.invalid"))
    def test_mcp_allowlist(self):
        def msg(method,params={}): return {"jsonrpc":"2.0","id":1,"method":method,"params":params}
        self.assertEqual(factory_mcp.handle(msg("initialize"))["result"]["protocolVersion"],"2025-11-25")
        self.assertEqual(len(factory_mcp.handle(msg("tools/list"))["result"]["tools"]),3)
        self.assertIn("error",factory_mcp.handle(msg("tools/call",{"name":"shell"})))
        self.assertIn("error",factory_mcp.handle(msg("tools/call",{"name":[]})))
        self.assertIn("error",factory_mcp.handle(msg("tools/call",{"name":"factory_health","arguments":{"url":"https://evil.invalid"}})))
        with patch.object(factory_mcp,"call",return_value={"status":"ok"}) as call:
            self.assertFalse(factory_mcp.handle(msg("tools/call",{"name":"factory_health"}))["result"]["isError"])
            call.assert_called_once_with("health",{})

class NewApiTests(unittest.TestCase):
    setUp=test_control.ControlTest.setUp
    tearDown=test_control.ControlTest.tearDown
    login=test_control.ControlTest.login
    def test_admin_only_and_n8n_secret(self):
        self.assertEqual(self.client.get("/api/control/profiles").status_code,401)
        self.assertEqual(self.login().status_code,200)
        self.assertEqual(self.client.put("/api/control/gateway/n8n",json={"token":"private"}).status_code,403)
        r=self.client.put("/api/control/gateway/n8n",headers=H,json={"token":"private"})
        self.assertEqual(r.status_code,200,r.text)
        self.assertNotIn("private",r.text)
        self.assertEqual(control_secrets.token("n8n"),"private")
        self.assertEqual(control_secrets.path("n8n").stat().st_mode&0o777,0o600)
        self.assertEqual(self.client.get("/api/control/n8n/template/01-manual-draft.json").status_code,200)
        self.assertEqual(self.client.get("/api/control/n8n/template/unknown.json").status_code,404)
    def test_selection_and_profiles(self):
        self.login()
        (self.spool/"status"/"agent.json").write_text(json.dumps(CAP|{"updated":__import__("time").time(),"docker_ready":True,"profile":"lite","services":{}}))
        r=self.client.get("/api/control/profiles")
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(len(r.json()["profiles"]),6)
        r=self.client.post("/api/control/selection-plan",headers=H,json={"services":["n8n"]})
        self.assertTrue(r.json()["complete_ready"],r.text)
        self.assertEqual(self.client.post("/api/control/selection-plan",headers=H,json={"services":["drive"]}).status_code,422)
    def test_n8n_import_confirm(self):
        self.login()
        with patch.object(integrations,"import_starter",return_value={"status":"CREATED","id":"test"}) as imp:
            r=self.client.post("/api/control/n8n/starter",headers=H,json={"name":"03-health-check.json","confirm":False})
            self.assertEqual(r.status_code,422)
            imp.assert_not_called()
            r=self.client.post("/api/control/n8n/starter",headers=H,json={"name":"03-health-check.json","confirm":True})
            self.assertEqual(r.status_code,200)
            imp.assert_called_once_with("03-health-check.json")

class ExtendedLockTests(unittest.TestCase):
    def test_pypi_wheel_only(self):
        import extended_lock_draft as lock
        item={"metadata":{"name":"Example_Pkg","version":"1.0.0"},"download_info":{"url":"https://files.pythonhosted.org/packages/example.whl","archive_info":{"hashes":{"sha256":"a"*64}}}}
        self.assertIn("example-pkg==1.0.0 --hash=sha256:",lock.render({"install":[item]}))
        bad=json.loads(json.dumps(item));bad["download_info"]["url"]="https://evil.invalid/example.whl"
        with self.assertRaises(ValueError): lock.render({"install":[bad]})
        bad=json.loads(json.dumps(item));bad["download_info"]["url"]="https://files.pythonhosted.org/packages/example.tar.gz"
        with self.assertRaises(ValueError): lock.render({"install":[bad]})
