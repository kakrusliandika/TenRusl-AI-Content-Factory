"""Unit + actual FFmpeg integration. Run with python -m unittest discover -s tests -v."""
import os
import tempfile
import unittest
from pathlib import Path
import zipfile
import io
import httpx
# Test data isolated, never touch user data.
_TMP=tempfile.TemporaryDirectory()
os.environ.update(FACTORY_DATA=_TMP.name,ADMIN_PASSWORD="integration-test-password-xyz",AUTOMATION_TOKEN="automation-test-token-01234567890123456",TTS_MODE="off")
if not os.environ.get("TEST_POSTGRES"):
    os.environ.pop("DATABASE_URL",None)
from fastapi.testclient import TestClient
from factory import api,db,worker,youtube,config
H={"X-Factory-Request":"1"}
class FactoryTest(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(api.app)
        self.client.__enter__()
        with db.tx(True) as d:
            for t in ("publications","events","jobs","sessions","auth_limits","workers"):
                d.execute("DELETE FROM "+t)
    def tearDown(self):
        self.client.__exit__(None,None,None)
    def login(self):
        self.assertEqual(self.client.post("/api/login",headers=H,json={"username":"admin","password":os.environ["ADMIN_PASSWORD"]}).status_code,200)
    def create(self,**kw):
        body={"title":"Demo project","brief":"A short original educational video about source verification.","script":["Check your sources.","Review your results."],"language":"en",**kw}
        return self.client.post("/api/jobs",headers=H,json=body)
    def test_auth_and_idempotency(self):
        self.assertEqual(self.client.get("/api/jobs").status_code,401)
        self.assertEqual(self.client.post("/api/login",json={"username":"admin","password":os.environ["ADMIN_PASSWORD"]}).status_code,403)
        self.login()
        self.assertEqual(self.client.post("/api/jobs",json={"title":"abc","brief":"xyz"}).status_code,403)
        body={"title":"Demo","brief":"Demo brief"}
        headers=H|{"Idempotency-Key":"test"}
        a=self.client.post("/api/jobs",headers=headers,json=body)
        b=self.client.post("/api/jobs",headers=headers,json=body)
        self.assertEqual(a.json()["id"],b.json()["id"])
        self.assertEqual(self.client.post("/api/jobs",headers=headers,json=body|{"title":"Other"}).status_code,409)
        self.assertEqual(self.client.post("/api/jobs",headers=H,json=body|{"mode":"local_ai"}).status_code,409)
        self.assertEqual(self.client.post("/api/logout",headers=H).status_code,200)
        token={"Authorization":"Bearer "+os.environ["AUTOMATION_TOKEN"]}
        self.assertEqual(self.client.get("/api/jobs",headers=token).status_code,401)
        self.assertEqual(self.client.post("/api/jobs",headers=token,json=body).status_code,201)
    def test_lease_recovery_and_cancel(self):
        self.login()
        ident=self.create().json()["id"]
        j=worker.claim()
        self.assertEqual(j["id"],ident)
        self.assertIsNone(worker.claim())
        with db.tx(True) as d: d.execute("UPDATE jobs SET lease_until=0 WHERE id=?",(ident,))
        self.assertIsNone(worker.claim())
        self.assertEqual(self.client.get("/api/jobs/"+ident).json()["state"],"RECOVERY_REQUIRED")
        self.assertEqual(self.client.post("/api/jobs/"+ident+"/retry",headers=H).status_code,200)
        self.assertEqual(self.client.post("/api/jobs/"+ident+"/cancel",headers=H).status_code,200)
    def test_pipeline_real_render_approval_export_and_upload_mock(self):
        self.login()
        ident=self.create().json()["id"]
        url="/api/jobs/"+ident
        self.assertEqual(self.client.get(url+"/export/youtube").status_code,409)
        self.assertEqual(self.client.post(url+"/approve",headers=H,json={"confirm":True}).status_code,409)
        worker.process(worker.claim())
        self.assertEqual(self.client.get(url).json()["state"],"SCRIPT_REVIEW")
        self.assertEqual(self.client.put(url+"/script",headers=H,json={"script":["Verify facts.","Review before publishing."]}).status_code,200)
        self.assertEqual(self.client.post(url+"/render",headers=H).status_code,200)
        worker.process(worker.claim())
        r=self.client.get(url).json()
        self.assertEqual(r["state"],"VIDEO_REVIEW",r.get("error"))
        self.assertEqual(r["progress"],100)
        self.assertEqual(self.client.get(url+"/files/landscape.mp4",headers={"Range":"bytes=0-1023"}).status_code,206)
        self.assertEqual(self.client.get(url+"/export/youtube").status_code,409)
        self.assertEqual(self.client.get(url+"/files/../../settings").status_code,404)
        self.assertEqual(self.client.post(url+"/approve",headers=H,json={"confirm":True}).status_code,200)
        for p in config.PLATFORMS:
            response=self.client.get(url+"/export/"+p)
            self.assertEqual(response.status_code,200)
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                self.assertIn("metadata.json",z.namelist())
                self.assertIn("subtitles.srt",z.namelist())
                self.assertIn("landscape.mp4" if p=="youtube" else "vertical.mp4",z.namelist())
        r=self.client.get(url+"/export/youtube?variant=vertical")
        with zipfile.ZipFile(io.BytesIO(r.content)) as z: self.assertIn("vertical.mp4",z.namelist())
        body={"platform":"tiktok","reference":"manual-id","confirm":True}
        self.assertEqual(self.client.post(url+"/publications",headers=H,json=body).status_code,200)
        self.assertEqual(self.client.post(url+"/publications",headers=H,json=body).status_code,409)
        def handle(req):
            if req.method=="POST": return httpx.Response(200,headers={"Location":"https://www.googleapis.com/upload/session"})
            return httpx.Response(200,json={"id":"private-test-id"})
        with httpx.Client(transport=httpx.MockTransport(handle)) as cl:
            self.assertEqual(youtube.upload(ident,"landscape","mock-token",cl),"private-test-id")
            with self.assertRaises(ValueError): youtube.upload(ident,"landscape","mock-token",cl)
        r=self.client.get(url).json()
        self.assertEqual(next(x for x in r["publications"] if x["platform"]=="youtube")["state"],"API_PRIVATE_UPLOADED")
        path=config.DATA/"artifacts"/r["artifact"]/"landscape.mp4"
        with path.open("ab") as f: f.write(b"tampered")
        self.assertEqual(self.client.get(url+"/export/youtube").status_code,409)
    def test_schedule_and_model_validation(self):
        self.login()
        ident=self.create().json()["id"]
        self.assertEqual(self.client.post("/api/jobs/"+ident+"/render",headers=H).status_code,409)
        self.assertEqual(self.create(sources=[{"title":"invalid","url":"file:///etc/passwd"}]).status_code,422)
    def test_monitor_and_guides(self):
        self.login()
        self.assertEqual(self.client.get("/api/monitor").status_code,200)
        self.assertEqual(len(self.client.get("/api/monitor").json()["catalog"]),64)
        self.assertTrue(self.client.get("/api/guides").json())
        self.assertFalse(self.client.get("/api/policy").json()["external_inference"])
        from factory import monitor
        import threading
        from http.server import HTTPServer,BaseHTTPRequestHandler
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200);self.end_headers()
            def log_message(self,*a): pass
        server=HTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        key="MONITOR_9ROUTER_URL"
        old=os.environ.get(key)
        try:
            os.environ[key]=f"http://127.0.0.1:{server.server_port}/health"
            self.assertEqual(monitor.probe("9router")["status"],"REACHABLE")
            os.environ[key]="file:///etc/passwd"
            self.assertEqual(monitor.probe("9router")["status"],"ERROR")
        finally:
            if old is None: os.environ.pop(key,None)
            else: os.environ[key]=old
            server.shutdown();server.server_close();thread.join()
    def test_integrity_pagination_rotation(self):
        self.login()
        for i in range(3): self.create(title=f"Page item {i}")
        a=self.client.get("/api/jobs?limit=2&offset=0").json()
        b=self.client.get("/api/jobs?limit=2&offset=2").json()
        self.assertEqual((len(a),len(b)),(2,1))
        self.assertFalse(set(x["id"] for x in a)&set(x["id"] for x in b))
        ident=a[0]["id"]
        while (job:=worker.claim()) is not None: worker.process(job)
        url="/api/jobs/"+ident
        self.assertEqual(self.client.post(url+"/render",headers=H).status_code,200)
        worker.process(worker.claim())
        row=self.client.get(url).json()
        self.assertEqual(row["state"],"VIDEO_REVIEW")
        path=config.DATA/"artifacts"/row["artifact"]/"landscape.mp4"
        path.unlink()
        self.assertEqual(self.client.post(url+"/approve",headers=H,json={"confirm":True}).status_code,409)
        old=config.ADMIN_PASSWORD
        try:
            config.ADMIN_PASSWORD="changed-test-password-123456"
            self.assertEqual(self.client.get("/api/me").status_code,401)
        finally: config.ADMIN_PASSWORD=old
if __name__=="__main__": unittest.main()
