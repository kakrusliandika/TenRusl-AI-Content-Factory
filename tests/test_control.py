"""Control Center contract, no Docker or external calls."""
import os
import sys
import json
import tempfile
import time
import unittest
from unittest.mock import patch
from pathlib import Path
# Reuse isolated test configuration from baseline.
from test_factory import H
from factory import api,auth,config,control_api,db,maintenance
from fastapi.testclient import TestClient

class ControlTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.old_data=config.DATA
        self.old_spool=os.environ.get("FACTORY_CONTROL_SPOOL")
        config.DATA=Path(self.tmp.name)/"data";config.DATA.mkdir()
        self.spool=Path(self.tmp.name)/"spool"
        (self.spool/"status").mkdir(parents=True);(self.spool/"requests").mkdir()
        os.environ["FACTORY_CONTROL_SPOOL"]=str(self.spool)
        self.client=TestClient(api.app);self.client.__enter__()
    def tearDown(self):
        self.client.__exit__(None,None,None)
        config.DATA=self.old_data
        if self.old_spool is None: os.environ.pop("FACTORY_CONTROL_SPOOL",None)
        else: os.environ["FACTORY_CONTROL_SPOOL"]=self.old_spool
        self.tmp.cleanup()
    def login(self,password=None):
        return self.client.post("/api/login",headers=H,json={"username":config.ADMIN_USER,"password":password or config.ADMIN_PASSWORD})
    def test_security_and_queue(self):
        self.assertEqual(self.client.get("/api/control/status").status_code,401)
        token={"Authorization":"Bearer "+config.AUTOMATION_TOKEN}
        self.assertEqual(self.client.get("/api/control/status",headers=token).status_code,401)
        self.assertEqual(self.login().status_code,200)
        payload={"service":"n8n","action":"install","confirm":True}
        self.assertEqual(self.client.post("/api/control/operations",headers=H,json=payload).status_code,503)
        (self.spool/"status"/"agent.json").write_text(json.dumps({"updated":time.time(),"docker_ready":True,"services":{}}))
        self.assertEqual(self.client.post("/api/control/operations",json=payload).status_code,403)
        self.assertEqual(self.client.post("/api/control/operations",headers=H,json=payload|{"service":"../../etc/passwd"}).status_code,422)
        self.assertEqual(self.client.post("/api/control/operations",headers=H,json=payload|{"action":"shell"}).status_code,422)
        row=self.client.post("/api/control/operations",headers=H,json=payload)
        self.assertEqual(row.status_code,202,row.text);ident=row.json()["id"]
        self.assertEqual(self.client.get("/api/control/operations/"+ident).json()["state"],"QUEUED")
        request_path=self.spool/"requests"/(ident+".json")
        request=json.loads(request_path.read_text())
        self.assertEqual(request["service"],"n8n")
        self.assertEqual(request_path.stat().st_mode & 0o777,0o644)
        history=self.client.get("/api/control/operations").json()
        self.assertEqual(history[0]["id"],ident)
        self.assertEqual(history[0]["state"],"QUEUED")
        self.assertEqual(history[0]["service"],"n8n")
        self.assertEqual(self.client.get("/api/control/ui/operation-state.mjs").status_code,200)
        self.assertEqual(self.client.get("/api/control/ui/studio.svg").status_code,200)
        self.assertEqual(self.client.get("/api/control/ui").status_code,200)
        secret="test-gateway-key-not-for-output"
        self.assertEqual(self.client.put("/api/control/gateway/9router",headers=H,json={"token":secret}).status_code,200)
        self.assertNotIn(secret,self.client.get("/api/control/status").text)
        self.assertEqual(self.client.put("/api/control/gateway/../../evil",headers=H,json={"token":secret}).status_code,404)
    def test_rotation_and_backup_restore(self):
        if db.POSTGRES: self.skipTest("SQLite backup test")
        self.assertEqual(self.login().status_code,200)
        payload={"title":"Backup demo","brief":"Backup and restore content","script":["Original text"]}
        job=self.client.post("/api/jobs",headers=H,json=payload).json()["id"]
        with db.tx(True) as d: d.execute("UPDATE jobs SET state='SCRIPT_REVIEW' WHERE id=?",(job,))
        response=self.client.post("/api/control/backups",headers=H)
        self.assertEqual(response.status_code,200,response.text)
        ident=response.json()["id"]
        for fmt in ("sql","json"):
            resp=self.client.get("/api/control/backups/"+ident+"/"+fmt)
            self.assertEqual(resp.status_code,200,resp.text)
            self.assertNotIn(config.ADMIN_PASSWORD,resp.text)
        self.assertEqual(self.client.put("/api/control/backups/schedule",headers=H,json={"hours":6}).status_code,200)
        self.assertEqual(self.client.get("/api/control/backups").json()["hours"],6)
        with db.tx(True) as d: d.execute("UPDATE jobs SET title='Changed' WHERE id=?",(job,))
        self.assertEqual(self.client.post("/api/control/restore",headers=H,json={"id":ident,"format":"sql","confirm":True}).status_code,200)
        self.assertEqual(self.client.get("/api/jobs/"+job).json()["title"],"Backup demo")
        path=maintenance.root()/ident/"database.json"
        path.write_bytes(path.read_bytes()+b" ")
        self.assertEqual(self.client.post("/api/control/restore",headers=H,json={"id":ident,"format":"json","confirm":True}).status_code,409)
        new="new-panel-password-for-tests-1234"
        self.assertEqual(self.client.post("/api/control/password",headers=H,json={"current":"wrong","new":new}).status_code,403)
        self.assertEqual(self.client.post("/api/control/password",headers=H,json={"current":config.ADMIN_PASSWORD,"new":new}).status_code,200)
        self.assertEqual(self.client.get("/api/me").status_code,401)
        self.assertEqual(self.login().status_code,401)
        self.assertEqual(self.login(new).status_code,200)
        with db.tx() as d: self.assertNotIn(new,d.execute("SELECT value FROM settings WHERE key='admin_password_hash'").fetchone()["value"])
    def test_restore_blocks_active_jobs(self):
        if db.POSTGRES: self.skipTest("SQLite backup test")
        self.login()
        b=self.client.post("/api/control/backups",headers=H).json()["id"]
        self.client.post("/api/jobs",headers=H,json={"title":"Queued","brief":"Queue demo"})
        self.assertEqual(self.client.post("/api/control/restore",headers=H,json={"id":b,"format":"json","confirm":True}).status_code,409)
    def test_agent_rejects_invalid_request(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
        import control_agent
        p=self.spool/"requests"/("a"*32+".json")
        p.write_text(json.dumps({"id":"a"*32,"service":"n8n","action":"shell","created":int(time.time())}))
        self.assertIsNone(control_agent.request(p))
        p.unlink();p.symlink_to("/etc/passwd")
        self.assertIsNone(control_agent.request(p))
        p.unlink();p.write_text(json.dumps({"id":"a"*32,"service":"model-piper","action":"install","created":int(time.time())}))
        self.assertEqual(control_agent.request(p)["service"],"model-piper")

    def test_handoff_race_reads_status_again(self):
        self.login()
        ident="d"*32
        row={"id":ident,"state":"RUNNING","service":"n8n","action":"install","progress":35,"logs":[]}
        # First status lookup misses; request disappears as agent publishes.
        with patch.object(control_api,"read",side_effect=[None,None,row]):
            self.assertEqual(control_api.operation_row(ident),row)
        self.assertEqual(self.client.get("/api/control/operations/"+ident).status_code,404)

    def test_agent_claim_records_rejection_and_handoff(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
        import control_agent
        p=self.spool/"requests"/("e"*32+".json")
        with patch.object(control_agent,"STATUS",self.spool/"status"):
            p.write_text("invalid JSON")
            self.assertIsNone(control_agent.claim(p))
            self.assertFalse(p.exists())
            failed=json.loads((self.spool/"status"/p.name).read_text())
            self.assertEqual(failed["state"],"FAILED")
            self.assertIn("ditolak",failed["logs"][0]["message"])
            p=self.spool/"requests"/("f"*32+".json")
            p.write_text(json.dumps({"id":p.stem,"service":"n8n","action":"install","created":int(time.time())}))
            row=control_agent.claim(p)
            self.assertEqual(row["state"],"RUNNING")
            self.assertFalse(p.exists())
            result=json.loads((self.spool/"status"/p.name).read_text())
            self.assertEqual(result["state"],"RUNNING")
            self.assertTrue(result["logs"])
            # A repeated request ID must not replay a claimed operation.
            p.write_text(json.dumps({"id":p.stem,"service":"n8n","action":"install","created":int(time.time())}))
            self.assertIsNone(control_agent.claim(p))
            self.assertFalse(p.exists())
        self.login()
        rows=self.client.get("/api/control/operations").json()
        self.assertEqual({x["state"] for x in rows},{"FAILED","RUNNING"})

    def test_rejects_unsupported_action_and_docker_not_ready(self):
        self.login()
        p=self.spool/"status"/"agent.json"
        p.write_text(json.dumps({"updated":time.time(),"docker_ready":False}))
        self.assertEqual(self.client.post("/api/control/operations",headers=H,json={"service":"n8n","action":"install","confirm":True}).status_code,503)
        p.write_text(json.dumps({"updated":time.time(),"docker_ready":True}))
        self.assertEqual(self.client.post("/api/control/operations",headers=H,json={"service":"model-piper","action":"stop","confirm":True}).status_code,422)
