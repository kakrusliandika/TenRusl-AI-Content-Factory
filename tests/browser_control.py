"""Real Chromium smoke of Control Center. Does not invoke a Docker daemon."""
import os,sys,tempfile,time,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    tmp=Path(temp);spool=tmp/"spool";(spool/"status").mkdir(parents=True);(spool/"requests").mkdir()
    (spool/"status"/"agent.json").write_text(json.dumps({"updated":time.time(),"docker_ready":True,"services":{"n8n":"NOT_INSTALLED"},"root_free_mib":9000,"data_free_mib":16000,"same_filesystem":False,"docker_memory_mib":8192,"docker_cpus":2,"profile":"lite"}))
    env=os.environ.copy()|{"PYTHONPATH":str(ROOT/"apps/backend"),"FACTORY_DATA":str(tmp/"data"),"FACTORY_CONTROL_SPOOL":str(spool),"ADMIN_PASSWORD":"browser-control-test-password","DATABASE_URL":""}
    proc=subprocess.Popen([sys.executable,"-m","uvicorn","factory.api:app","--host","127.0.0.1","--port","18767"],env=env,cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(80):
            try: urllib.request.urlopen("http://127.0.0.1:18767/healthz",timeout=1);break
            except Exception: time.sleep(.2)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_BINARY") or None,headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
            page=browser.new_page(viewport={"width":1440,"height":900})
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            resp=page.request.post("http://127.0.0.1:18767/api/login",headers={"X-Factory-Request":"1"},data={"username":"admin","password":env["ADMIN_PASSWORD"]})
            assert resp.ok
            page.goto("http://127.0.0.1:18767/api/control/ui")
            page.get_by_role("heading",name="n8n",exact=True).wait_for()
            assert page.locator(".component-group").count() >= 4
            for width in (1440,1024,768,390,320):
                page.set_viewport_size({"width":width,"height":900})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            page.set_viewport_size({"width":1440,"height":900})
            page.locator("#search").fill("n8n")
            assert page.locator(".component").count()==1
            page.get_by_role("button",name="Instal",exact=True).click()
            page.get_by_role("button",name="Jalankan",exact=True).click()
            for _ in range(50):
                requests=list((spool/"requests").glob("*.json"))
                if requests:break
                time.sleep(.1)
            ident=requests[0].stem
            page.get_by_text("Dalam antrean",exact=True).wait_for(timeout=15000)
            (spool/"status"/(ident+".json")).write_text(json.dumps({"id":ident,"service":"n8n","action":"install","state":"FAILED","progress":15,"logs":[{"time":int(time.time()),"message":"Storage gate test"}]}))
            requests[0].unlink()
            page.get_by_text("Storage gate test",exact=False).wait_for()
            assert page.locator("progress").get_attribute("value")=="15"
            page.get_by_text("Asisten troubleshooting",exact=False).wait_for()
            page.get_by_role("button",name="Tutup modal").click()
            page.locator("#search").fill("n8n")
            page.get_by_role("button",name="Instal",exact=True).click()
            page.get_by_role("button",name="Jalankan",exact=True).click()
            page.get_by_text("Dalam antrean",exact=True).wait_for(timeout=15000)
            pending=list((spool/"requests").glob("*.json"));assert len(pending)==1
            pending[0].unlink()
            page.get_by_role("button",name="Lanjut pantau").wait_for(timeout=15000)
            assert not list((spool/"requests").glob("*.json"))
            page.get_by_role("button",name="Tutup modal").click()
            page.get_by_role("button",name="Backup & restore").click()
            page.get_by_role("button",name="Backup sekarang").click()
            page.get_by_text("Berhasil.",exact=True).wait_for()
            page.get_by_role("button",name="Tutup modal").click()
            page.get_by_role("link",name="SQL",exact=True).wait_for()
            page.get_by_role("button",name="Keamanan akun").click()
            page.locator("#current").fill(env["ADMIN_PASSWORD"])
            page.locator("#new").fill("test-new-password-long")
            page.locator("#repeat").fill("test-new-password-long")
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert page.locator("#new").input_value()=="test-new-password-long"
            assert not errors,errors
            browser.close()
        print("PASS: Chromium control UI, filter, operation error modal, backup, password form, mobile")
    finally: proc.terminate();proc.wait(timeout=10)
