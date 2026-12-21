#!/usr/bin/env python3
"""Local Docker operator, no listener. Accepts only a fixed service/action pair.
Run under the existing trusted Docker operator, never in the web container.
"""
import fcntl
import sys
from control_models import MODELS, install as install_model
from host_capacity import inspect as inspect_capacity
import json
import os
import re
import shutil
import secrets
import subprocess
import tempfile
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"apps/backend/factory"))
from control_diagnostics import classify
SPOOL=ROOT/"control-spool"
STATUS=SPOOL/"status"
REQUESTS=SPOOL/"requests"
CATALOG=json.loads((ROOT/"apps/backend/factory/control_catalog.json").read_text())
SERVICES={x["id"]:x for x in CATALOG if x["kind"]=="service"}
TARGETS=set(SERVICES)|set(MODELS)|{"tools-pack"}
FLAGS={x:"FACTORY_"+x.upper() for x in SERVICES}
IMAGES={"9router":"ROUTER_IMAGE","freellmapi":"FREELLMAPI_IMAGE","ollama":"OLLAMA_IMAGE","searxng":"SEARXNG_IMAGE"}
DEFAULTS={
 "9router":"ghcr.io/decolua/9router:0.5.35@sha256:3c308fda5b1990cfbe817b4fede56c56a0af09d4e5e7b6556c7759fde496fda3",
 "freellmapi":"ghcr.io/tashfeenahmed/freellmapi:v0.16.79@sha256:29ef249e26b2096dc2e62fccef051ef54846c50834fd729fd226aa06a1c3d44f",
 "searxng":"searxng/searxng@sha256:f8722f426612075bfad6877757da0c2a86f8f2b3e63afa0908f9c63297914c96"}
ID=re.compile(r"[a-f0-9]{32}\Z")
ACTIONS={"install","start","stop","restart","check"}
def read_env():
    return dict(line.split("=",1) for line in (ROOT/".env").read_text().splitlines() if "=" in line and not line.startswith("#"))
def replace_env(e):
    path=ROOT/".env"; old=path.read_text().splitlines()
    keys=set(e); rows=[line for line in old if line.partition("=")[0] not in keys]
    rows += [k+"="+v for k,v in e.items()]
    write(path,("\n".join(rows)+"\n").encode(),0o600)
def write(path,data,mode=0o640):
    fd,tmp=tempfile.mkstemp(prefix=".tmp-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.chmod(tmp,mode); os.replace(tmp,path)
    finally: Path(tmp).unlink(missing_ok=True)
def save(row):
    write(STATUS/(row["id"]+".json"),json.dumps(row,ensure_ascii=False).encode())
from compose_config import args as shared_compose_args
def compose_args(e):
    cmd=shared_compose_args(e)
    return [cmd[0],"--context","default",*cmd[1:]]
def clean_env(e):
    return {k:v for k,v in os.environ.items() if k not in e and not k.startswith("COMPOSE_") and k not in ("DOCKER_HOST","DOCKER_CONTEXT")}
def models_dir():
    # Local operator may reuse the existing Instabox model directory.
    raw=read_env().get("FACTORY_MODELS_DIR","")
    return Path(raw).resolve() if raw else ROOT/"control-models"

def inventory():
    result={"updated":time.time(),"services":{k:"NOT_INSTALLED" for k in SERVICES},"tools":{k:"AVAILABLE" if shutil.which(k) else "NOT_INSTALLED" for k in ("rclone","git","docker")},"root_free_mib":shutil.disk_usage("/").free//2**20,"data_free_mib":shutil.disk_usage(Path("/data") if Path("/data").is_dir() else ROOT).free//2**20}
    try:
        result["memory_available_mib"]=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))//1024
    except (OSError,StopIteration,ValueError): result["memory_available_mib"]=0
    try:
        out=subprocess.check_output(["docker","--context","default","ps","-a","--filter","label=com.docker.compose.project=tenrusl-factory","--format","{{.Label \"com.docker.compose.service\"}}|{{.State}}|{{.Status}}"],timeout=10,text=True,env=clean_env({}))
        for line in out.splitlines():
            service,state,detail=line.split("|",2)
            if service in SERVICES: result["services"][service]="HEALTHY" if "(healthy)" in detail else "UNHEALTHY" if "(unhealthy)" in detail else state.upper()
        result["docker_ready"]=True
    except (OSError,subprocess.SubprocessError,ValueError): result["docker_ready"]=False
    try:
        from bootstrap import prerequisites
        e=read_env()
        result.update(inspect_capacity(e))
        result["prerequisites"]=prerequisites(e)
        result["profile"]=e.get("FACTORY_PROFILE","lite")
    except (OSError,ValueError,subprocess.SubprocessError):
        result["docker_ready"]=False
    result["tools_pack"]="LOCK_REQUIRED"
    if (ROOT/"requirements.extended.lock").is_file():
        result["tools_pack"]="NOT_INSTALLED"
        if result["docker_ready"]:
            try:
                if subprocess.run(["docker","--context","default","image","inspect","tenrusl-content-factory:1.3.0-tools"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=8,env=clean_env({})).returncode==0: result["tools_pack"]="IMAGE_BUILT"
            except (OSError,subprocess.SubprocessError):pass
    result["models"]={}
    for key,(_,_,folder,files) in MODELS.items():
        result["models"][key]="FILES_PRESENT" if all((models_dir()/folder/Path(remote).name).is_file() for remote,_ in files) else "NOT_INSTALLED"
    write(STATUS/"agent.json",json.dumps(result).encode())
    return result
def log(row,msg,progress=None):
    row["logs"].append({"time":int(time.time()),"message":msg[:1000]})
    row["logs"]=row["logs"][-120:]
    if progress is not None: row["progress"]=progress
    row["updated"]=int(time.time()); save(row)
def run(row,args,e,label,progress,timeout=1200):
    log(row,label,progress)
    # Raw Docker output can include secrets or signed URLs; retain exit status and safe diagnostic categories.
    with tempfile.TemporaryFile() as f:
        p=subprocess.Popen(args,cwd=ROOT,env=clean_env(e),stdin=subprocess.DEVNULL,stdout=f,stderr=f)
        start=time.monotonic()
        try:
            while p.poll() is None:
                if time.monotonic()-start>timeout: raise TimeoutError(label+" timeout")
                if int(time.monotonic()-start)%10==0: inventory()
                time.sleep(1)
        finally:
            if p.poll() is None: p.kill(); p.wait()
        f.seek(max(0,f.seek(0,2)-65536)); output=f.read().decode(errors="replace").lower()
        if p.returncode:
            tags=[x for x in ("no space left","permission denied","address already in use","manifest unknown","unauthorized","unhealthy","no such image","network","timeout","not found","invalid") if x in output]
            raise RuntimeError(label+" failed (exit "+str(p.returncode)+")"+(": "+", ".join(tags) if tags else ""))
    log(row,label+" — OK")
def process(row):
    service,action=row["service"],row["action"]
    if service=="tools-pack":
        if action not in ("install","check"):raise RuntimeError("Only build or check is allowed for tools pack")
        info=inventory()
        if action=="check":log(row,info["tools_pack"],100);return
        lock=ROOT/"requirements.extended.lock"
        if not lock.is_file() or lock.stat().st_size>512*1024:raise RuntimeError("Reviewed requirements.extended.lock required")
        if not any(line.strip() and not line.startswith("#") for line in lock.read_text().splitlines()):raise RuntimeError("Empty dependency lock")
        if info["root_free_mib"]<3072+2800:raise RuntimeError("Storage gate: runtime image build requires 5872 MiB free root")
        run(row,["docker","--context","default","build","--file","Dockerfile.control-tools","--tag","tenrusl-content-factory:1.3.0-tools","."],read_env(),"Build hash-locked extended tools image",30,1800)
        log(row,"Image built. Maintenance activation required; running API/worker unchanged.",100);return
    if service in MODELS:
        if action not in ("install","check"): raise RuntimeError("Model supports install/verification only")
        if action=="check":
            state=inventory()["models"].get(service,"NOT_INSTALLED")
            if state!="FILES_PRESENT": raise RuntimeError("Model files missing; use install to download and verify")
            log(row,"Files present; use install to verify pinned checksums. No download performed.",100);return
        install_model(service,models_dir(),lambda msg,pct:(log(row,msg,pct),inventory()))
        return
    e=read_env()
    before=(ROOT/".env").read_bytes()
    changed=False
    try:
        info=inventory()
        if not info["docker_ready"]: raise RuntimeError("Docker daemon tidak tersedia")
        if action=="check":
            log(row,"Status Docker: "+info["services"][service],100);return
        if action=="install":
            if info["services"][service] not in ("NOT_INSTALLED","UNKNOWN"):
                log(row,"Container sudah ada; gunakan Start/Restart, tidak dibuat ulang.",100);return
            reserve=3072
            if info["data_free_mib"]<2048: raise RuntimeError("Data volume free < 2 GiB")
            if service in IMAGES:
                key=IMAGES[service]; e[key]=e.get(key) or DEFAULTS.get(service,"")
                if not re.fullmatch(r"[a-zA-Z0-9./:_-]+@sha256:[a-f0-9]{64}",e[key]): raise RuntimeError("Image digest harus direview dan diisi operator: "+key)
            if service=="ollama" and (not e.get("OLLAMA_MODEL") or any(x in e["OLLAMA_MODEL"] for x in ("cloud","http:","https:"))): raise RuntimeError("Set OLLAMA_MODEL oleh operator; model tidak dipull otomatis")
            image=e[IMAGES[service]] if service in IMAGES else ("ghcr.io/ggml-org/llama.cpp:server-b10362@sha256:1b697dbc0982740ad1b31510e1435d3129b5683cafa5f6e5f8c30a099c55e5e1" if service=="llama" else "n8nio/n8n:2.50.16")
            present=subprocess.run(["docker","--context","default","image","inspect",image],env=clean_env(e),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15).returncode==0
            budget=128 if present else SERVICES[service]["budget_mib"]
            if info["root_free_mib"]<reserve+budget: raise RuntimeError("Storage gate: root free "+str(info["root_free_mib"])+" MiB; perlu reserve "+str(reserve)+" + budget "+str(budget)+" MiB")
            try:
                available=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))//1024
                if available<SERVICES[service]["ram_mib"]+1024: raise RuntimeError("RAM gate: insufficient available memory")
            except OSError: pass
            if service=="llama":
                if __import__("platform").machine() not in ("x86_64","aarch64","arm64"): raise RuntimeError("Assistant CPU architecture unsupported")
                install_model("model-assistant",models_dir(),lambda msg,pct:(log(row,msg,min(30,pct//3)),inventory()))
                e["FACTORY_MODELS_DIR"]=str(models_dir())
            if service=="searxng" and not e.get("SEARXNG_SECRET"): e["SEARXNG_SECRET"]=secrets.token_hex(32)
            e[FLAGS[service]]="true"; replace_env(e); changed=True
            cmd=compose_args(e)
            run(row,cmd+["config","--quiet"],e,"Validasi Compose",15,60)
            if not present: run(row,cmd+["pull",service],e,"Download image",35)
            else: log(row,"Image lokal tersedia; pull dilewati.",35)
            if inspect_capacity(e)["root_free_mib"]<reserve: raise RuntimeError("Root reserve terlampaui setelah pull; tidak start")
            run(row,cmd+["up","-d","--no-build","--no-deps","--pull","never","--wait","--wait-timeout","180",service],e,"Start & Compose health check",75,240)
            if service=="llama":
                probe="""import time,httpx
for i in range(30):
    try:
        if httpx.get('http://llama:8080/health',timeout=2,trust_env=False).status_code==200: break
    except httpx.HTTPError: pass
    time.sleep(3)
else: raise RuntimeError('assistant health timeout')
"""
                run(row,cmd+["exec","-T","api","python","-c",probe],e,"Verify local assistant readiness",90,170)
            log(row,"Instalasi container selesai. Setup akun/model dan tes pipeline tetap terpisah.",100)
        else:
            if info["services"][service]=="NOT_INSTALLED": raise RuntimeError("Container belum terinstal")
            # Existing service management by immutable ID and Compose label, not shell.
            cmd=compose_args(e)
            verb={"start":"start","stop":"stop","restart":"restart"}[action]
            run(row,cmd+[verb,service],e,verb+" "+service,50,120)
            log(row,"Perintah selesai; lihat status aktual.",100)
    except BaseException:
        if changed:
            # Do not remove volumes/images or other services. Stop newly created container only.
            try:
                if inventory()["services"][service]!="NOT_INSTALLED":
                    run(row,compose_args(e)+["stop",service],e,"Rollback: stop new service",row["progress"],60)
                    run(row,compose_args(e)+["rm","-f",service],e,"Rollback: remove newly created container only",row["progress"],60)
            except Exception: log(row,"Rollback container gagal; periksa server sebelum ulang.")
            write(ROOT/".env",before,0o600)
            log(row,"Konfigurasi .env dikembalikan; image dan volume dipertahankan.")
        raise
def request(path):
    if not ID.fullmatch(path.stem): return None
    # O_NOFOLLOW prevents user-controlled request paths referencing host files.
    try:
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(fd,"rb") as f:
            import stat
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): return None
            raw=f.read(4097)
        if len(raw)>4096: return None
        row=json.loads(raw)
        if set(row)!={"id","service","action","created"} or row["id"]!=path.stem or row["service"] not in TARGETS or row["action"] not in ACTIONS or not isinstance(row["created"],int) or abs(time.time()-row["created"])>3600: return None
        return row
    except (OSError,ValueError,TypeError): return None
def claim(path):
    """Publish a durable status before consuming a request, including invalid input."""
    if not ID.fullmatch(path.stem): return None
    if (STATUS/(path.stem+".json")).exists():
        path.unlink(missing_ok=True)
        return None
    row=request(path)
    if row is None:
        if not path.exists() and not path.is_symlink(): return None
        now=int(time.time())
        row={"id":path.stem,"service":"unknown","action":"unknown","created":now,
             "updated":now,"state":"FAILED","progress":0,"logs":[],
             "error_code":"CONFIG"}
        if not path.is_symlink() and not os.access(path,os.R_OK):
            row["error_code"]="PERMISSION"
        log(row,"Permintaan ditolak: format, umur, atau izin file tidak valid. Tidak ada aksi Docker yang dijalankan.")
        path.unlink(missing_ok=True)
        return None
    row.update(state="RUNNING",progress=0,logs=[])
    log(row,"Agen menerima permintaan; pemeriksaan prasyarat dimulai.",0)
    path.unlink(missing_ok=True)
    return row

def main():
    os.chdir(ROOT);os.umask(0o027)
    with (ROOT/".control-agent.lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        # On a restart never replay interrupted operations automatically.
        for p in STATUS.glob("*.json"):
            if ID.fullmatch(p.stem):
                try:
                    row=json.loads(p.read_text())
                    if row["state"]=="RUNNING":
                        row["state"]="INTERRUPTED";row["error_code"]="INTERRUPTED";log(row,"Agen terputus. Periksa Docker sebelum mencoba ulang.")
                except (OSError,ValueError,KeyError): pass
        while True:
            inventory()
            def queue_order(path):
                try: return path.stat(follow_symlinks=False).st_mtime_ns
                except OSError: return 0
            for p in sorted((p for p in REQUESTS.glob("*.json") if ID.fullmatch(p.stem)),key=queue_order)[:8]:
                row=claim(p)
                if row is None: continue
                try:
                    process(row)
                    row["state"]="SUCCEEDED"
                    row["progress"]=100
                    log(row,"Operasi selesai.")
                except Exception as ex:
                    row["state"]="FAILED"
                    row["error_code"]=classify(str(ex)) if isinstance(ex,(RuntimeError,TimeoutError)) else "NETWORK" if type(ex).__name__ in ("URLError","HTTPError") else "PERMISSION" if isinstance(ex,PermissionError) else "UNKNOWN"
                    log(row,str(ex) if isinstance(ex,(RuntimeError,TimeoutError)) else type(ex).__name__)
                save(row);inventory()
            history=sorted((p for p in STATUS.glob("*.json") if ID.fullmatch(p.stem)),key=lambda p:p.stat().st_mtime,reverse=True)
            for p in history[100:]: p.unlink(missing_ok=True)
            time.sleep(3)
if __name__=="__main__": main()
