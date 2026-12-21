"""Actual Rust WASM/Axum browser test; see docs/18-testing.md."""
import os,tempfile,subprocess,time,sys,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as data:
    env=os.environ.copy()|{"PYTHONPATH":str(ROOT/"apps/backend"),"FACTORY_DATA":data,"ADMIN_PASSWORD":"browser-smoke-password-xyz","TTS_MODE":"off","DATABASE_URL":"","FACTORY_API":"http://127.0.0.1:18765","PANEL_BIND":"127.0.0.1:18766","FACTORY_PANEL_ASSETS":str(ROOT/"apps/panel/dist")}
    api=subprocess.Popen([sys.executable,"-m","uvicorn","factory.api:app","--host","127.0.0.1","--port","18765"],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    worker=subprocess.Popen([sys.executable,"-m","factory.worker"],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    panel=subprocess.Popen([os.environ.get("PANEL_BINARY",str(ROOT/"apps/panel/target/debug/factory-panel-server"))],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for i in range(80):
            try: urllib.request.urlopen("http://127.0.0.1:18766/healthz",timeout=1);break
            except Exception: time.sleep(.25)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_BINARY") or None,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
            page=browser.new_page(viewport={"width":1440,"height":900})
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto("http://127.0.0.1:18766/")
            page.get_by_label("Password").fill(env["ADMIN_PASSWORD"])
            page.get_by_role("button",name="Masuk",exact=True).click()
            page.get_by_role("button",name="＋ Buat proyek").click()
            page.get_by_label("Judul proyek").fill("Browser verification")
            page.get_by_label("Brief",exact=True).fill("A clear original explanation.")
            page.get_by_label("Naskah sendiri",exact=False).fill("Verify facts.\nReview media.")
            page.get_by_role("button",name="Buat draft").click()
            page.get_by_role("button",name="Simpan & setujui render").wait_for(timeout=30000)
            page.get_by_role("button",name="Simpan & setujui render").click()
            page.get_by_text("Preview video",exact=True).wait_for(timeout=120000)
            for box in page.get_by_role("checkbox").all(): box.check()
            page.get_by_role("button",name="Setujui video").click()
            page.get_by_text("Paket publikasi manual").wait_for(timeout=15000)
            with page.expect_download() as info: page.get_by_role("link",name="snackvideo").click()
            assert info.value.suggested_filename.endswith(".zip")
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.get_by_role("button",name="Theme: system").click()
            assert page.locator("html").get_attribute("data-theme")=="dark"
            page.get_by_role("button",name="ID",exact=True).click()
            page.get_by_role("heading",name="Review center").wait_for()
            assert not errors, errors
            browser.close()
        print("Rust browser smoke PASS: login, draft, review, rendering, download, mobile, theme, English")
    finally:
        for proc in (worker,api,panel):
            proc.terminate()
            try: proc.wait(timeout=8)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
