"""Read-only probes; configuration is trusted operator environment, never API input."""
import asyncio, importlib.util, json, os, shutil, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
import httpx
from . import config as c, db

ROOT=Path(__file__).parent
CATALOG=json.loads((ROOT/"catalog.json").read_text(encoding="utf-8"))
HTTP={
 "n8n":("http://n8n:5678/healthz","http://localhost:5678"),
 "9router":("http://9router:20128/v1/models","http://localhost:20128/dashboard"),
 "freellmapi":("http://freellmapi:3001/v1/models","http://localhost:3001"),
 "ollama":("http://ollama:11434/api/tags",""),
 "llama":("","http://localhost:8081"),
 "voicebox":("","http://localhost:17600"),
 "comfyui":("","http://localhost:8188"),
 "searxng":("http://searxng:8080/healthz","http://localhost:8888"),
 "novnc":("","http://localhost:1996"),
 "redis":("",""),"postiz":("",""),"r2":("",""),"drive":("",""),
 "workers":("",""),"youtube":("",""),"facebook":("",""),"instagram":("",""),
 "threads":("",""),"tiktok":("",""),"analytics":("",""),
}
def env(key,suffix): return os.getenv("MONITOR_"+key.upper()+"_"+suffix,"")
def valid_url(url):
    try:
        p=urlsplit(url)
        return p.scheme in ("http","https") and bool(p.hostname) and not p.username and not p.password and not p.fragment and not p.query
    except ValueError: return False
def probe(key,force_default=False):
    default,link=HTTP[key]
    url=env(key,"URL") or (default if os.getenv("FACTORY_"+key.upper(),"false")=="true" else "")
    # Agent state is read-only, service names and probe URLs remain fixed.
    if not url and default:
        try:
            a=json.loads((Path(os.getenv("FACTORY_CONTROL_SPOOL","/control"))/"status"/"agent.json").read_text())
            if time.time()-a["updated"]<45 and a["services"].get(key) in ("HEALTHY","RUNNING","UNHEALTHY"): url=default
        except (OSError,ValueError,KeyError,TypeError): pass
    if force_default: url=default
    link=env(key,"DASHBOARD") or link
    if not valid_url(link): link=""
    result={"id":key,"status":"NOT_CONFIGURED","detail":"Set operator environment; no request sent","dashboard":link,"latency_ms":None,"checked":db.now()}
    if not url: return result
    if not valid_url(url):
        return result|{"status":"ERROR","detail":"Invalid endpoint configuration"}
    start=time.monotonic()
    try:
        with httpx.Client(timeout=httpx.Timeout(4),follow_redirects=False,trust_env=False) as client:
            from . import control_secrets
            saved=control_secrets.token(key) if key in ("9router","freellmapi") else None
            token=saved if saved is not None else env(key,"TOKEN")
            # New via-panel credentials only go to the fixed internal gateway.
            if saved is not None and url!=default: token=""
            with client.stream("GET",url,headers={"Authorization":"Bearer "+token} if token else {}) as response:
                code=response.status_code
                # A successful response proves reachability, not functional inference.
                status="REACHABLE" if 200<=code<300 else "AUTH_REQUIRED" if code in (401,403) else "ERROR"
                return result|{"status":status,"detail":f"HTTP {code}; functionality not tested","latency_ms":round((time.monotonic()-start)*1000)}
    except httpx.HTTPError as exc:
        return result|{"status":"ERROR","detail":type(exc).__name__,"latency_ms":round((time.monotonic()-start)*1000)}
    except Exception as exc:
        return result|{"status":"ERROR","detail":type(exc).__name__}
def runtime(key, available, detail):
    return {"id":key,"status":"AVAILABLE" if available else "NOT_AVAILABLE","detail":detail,"dashboard":"","checked":db.now(),"latency_ms":None}
def snapshot():
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows=list(pool.map(probe,HTTP))
    for key,cmd in {"ffmpeg":"ffmpeg","ffprobe":"ffprobe","piper":"piper","rclone":"rclone","git":"git","gh":"gh","docker":"docker","tts":"espeak-ng"}.items():
        rows.append(runtime(key, bool(shutil.which(cmd)), "Executable visible inside API runtime only"))
    for key,mod in {"python":"sys","fastapi":"fastapi","pydantic":"pydantic","pillow":"PIL","whisper":"faster_whisper","pydantic_ai":"pydantic_ai","trafilatura":"trafilatura","playwright":"playwright","opencv":"cv2","pysubs2":"pysubs2"}.items():
        rows.append(runtime(key, importlib.util.find_spec(mod) is not None,"Python module visible inside API runtime (not functional test)"))
    with db.tx(True) as d:
        d.execute("SELECT 1")
        rows.append(runtime("database",True,("PostgreSQL" if db.POSTGRES else "SQLite")+" SELECT 1 succeeded"))
        rows.append(runtime("api",True,"API monitor running"))
        active=d.execute("SELECT COUNT(*) AS n FROM workers WHERE updated>=?",(db.now()-c.LEASE,)).fetchone()["n"]
        rows.append(runtime("worker",active>0,f"{active} fresh heartbeat(s)"))
        for row in rows:
            old=d.execute("SELECT payload FROM service_status WHERE id=?",(row["id"],)).fetchone()
            if not old or json.loads(old["payload"])["status"]!=row["status"]:
                db.event(d,"SERVICE_"+row["status"],row["id"]+": "+row["detail"])
            d.execute("INSERT INTO service_status VALUES(?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload",(row["id"],db.jsonstr(row)))
    return rows
async def loop():
    while True:
        try: await asyncio.to_thread(snapshot)
        except asyncio.CancelledError: raise
        except Exception as exc:
            try:
                with db.tx(True) as d: db.event(d,"MONITOR_ERROR",type(exc).__name__)
            except Exception: pass
        await asyncio.sleep(30)
def registry():
    with db.tx() as d: rows={x["id"]:json.loads(x["payload"]) for x in d.execute("SELECT payload,id FROM service_status").fetchall()}
    for row in rows.values():
        if db.now()-row["checked"]>120: row["status"]="STALE"
    return {"services": list(rows.values()),"catalog":CATALOG,"policy":"LOCAL_ONLY; external gateways monitor-only"}
