#!/usr/bin/env python3
"""Portable project manager; only executes fixed Docker commands."""
import argparse
import json
import hashlib
import os
import platform
import re
import secrets
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
ENV=ROOT/".env"
os.chdir(ROOT)

def read_env(path=ENV):
    return dict(line.split("=",1) for line in path.read_text(encoding="utf-8").splitlines() if line and not line.lstrip().startswith("#") and "=" in line)

def write_env(data):
    fd=os.open(ENV,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f:
        f.write("\n".join(f"{k}={v}" for k,v in data.items())+"\n")
    if os.name!="nt": ENV.chmod(0o600)

def log_event(kind,detail):
    folder=ROOT/"logs";folder.mkdir(exist_ok=True)
    with (folder/"manager.jsonl").open("a",encoding="utf-8") as f:
        f.write(json.dumps({"created":int(datetime.now(timezone.utc).timestamp()),"kind":kind,"detail":detail})+"\n")
def run(args,**kw):
    # Do not record arguments, environment or output (may contain credentials).
    label="Docker operation" if args[0]=="docker" else "Host operation"
    log_event("INSTALL_PROCESS",label+" started")
    try: result=subprocess.run(args,cwd=ROOT,check=True,**kw)
    except subprocess.CalledProcessError as e:
        log_event("INSTALL_ERROR",label+f" failed (exit {e.returncode})")
        raise
    log_event("INSTALL_SUCCESS",label+" completed")
    return result

def docker_ready():
    if not shutil.which("docker"): raise SystemExit("Docker absent. Follow docs/02-local-installation for your OS.")
    try:
        run(["docker","info"],stdout=subprocess.DEVNULL)
        run(["docker","compose","version"])
    except subprocess.CalledProcessError:
        raise SystemExit("Docker not ready. Linux: sudo systemctl start docker; check docker info and docker compose version. Windows/macOS: start Docker Desktop. Check socket permissions; do not chmod 666.") from None

def compose(env,*args,**kw):
    from compose_config import args as compose_args
    clean={k:v for k,v in os.environ.items() if k not in env and not k.startswith("COMPOSE_") and k not in ("DOCKER_HOST","DOCKER_CONTEXT")}
    return run([*compose_args(env),*args],env=clean,**kw)

def validate(e):
    if len(e.get("ADMIN_PASSWORD",""))<16 or len(e.get("DB_PASSWORD",""))<32: raise SystemExit("Invalid secrets. Generate .env using install.")
    if e.get("FACTORY_DB") not in ("sqlite","postgres") or e.get("FACTORY_DEPLOYMENT") not in ("local","vps"): raise SystemExit("Invalid profile configuration")
    if e["FACTORY_DEPLOYMENT"]=="vps" and (not re.fullmatch(r"[a-zA-Z0-9.-]+\.[A-Za-z]{2,63}",e.get("FACTORY_DOMAIN","")) or e.get("COOKIE_SECURE")!="true"): raise SystemExit("VPS requires valid domain and COOKIE_SECURE=true")
    if e.get("FACTORY_OLLAMA")=="true" and (not e.get("OLLAMA_IMAGE") or not e.get("OLLAMA_MODEL")): raise SystemExit("Set verified OLLAMA_IMAGE and OLLAMA_MODEL before enabling")
    for flag,image,secrets_ in [("FACTORY_9ROUTER","ROUTER_IMAGE",("ROUTER_PASSWORD","ROUTER_JWT","ROUTER_API_SECRET")),("FACTORY_FREELLMAPI","FREELLMAPI_IMAGE",("FREEAPI_ENCRYPTION_KEY",))]:
        if e.get(flag)=="true" and (not e.get(image) or any(len(e.get(k,""))<32 for k in secrets_)): raise SystemExit("Configure reviewed image and generated secrets for "+flag)
    if not re.fullmatch(r"[A-Fa-f0-9]+",e["DB_PASSWORD"]): raise SystemExit("Use hex DB_PASSWORD for safe DATABASE_URL interpolation")

def backup(e,out=None):
    target=Path(out or ROOT/"backups"/("factory-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+".zip")).resolve()
    if target.exists(): raise SystemExit("Backup path already exists")
    target.parent.mkdir(parents=True,exist_ok=True)
    compose(e,"stop","panel","worker","api")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            with (tmp/"data.tar").open("wb") as f: compose(e,"run","--rm","--no-deps","-T","worker","tar","-C","/data","-cf","-",".",stdout=f)
            if e["FACTORY_DB"]=="postgres":
                with (tmp/"database.dump").open("wb") as f: compose(e,"exec","-T","db","pg_dump","-U","factory","-d","factory","-Fc",stdout=f)
            (tmp/"mode.txt").write_text(e["FACTORY_DB"])
            partial=Path(str(target)+".partial")
            fd=os.open(partial,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)
            with zipfile.ZipFile(partial,"w",zipfile.ZIP_DEFLATED) as z:
                for file in tmp.iterdir(): z.write(file,file.name)
            os.replace(partial,target)
            with target.open("rb") as f:
                h=hashlib.sha256()
                for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
                checksum=h.hexdigest()
            print("SHA256:",checksum)
            if os.name!="nt": target.chmod(0o600)
            print("Backup:",target)
    finally: compose(e,"up","-d","api","worker","panel")

def restore(e,archive):
    # Reject untrusted archives. Restore only to a fresh installation; no overwrite.
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as temp:
        names=set(z.namelist())
        expected={"data.tar","mode.txt"}|({"database.dump"} if e["FACTORY_DB"]=="postgres" else set())
        if names!=expected or len(z.namelist())!=len(names) or z.read("mode.txt").decode()!=e["FACTORY_DB"]: raise SystemExit("Backup mode/archive mismatch")
        for n in names:
            with z.open(n) as src, (Path(temp)/n).open("wb") as dest: shutil.copyfileobj(src,dest)
        import tarfile
        with tarfile.open(Path(temp)/"data.tar") as t:
            for m in t.getmembers():
                n=Path(m.name)
                if n.is_absolute() or ".." in n.parts or not (m.isfile() or m.isdir()): raise SystemExit("Unsafe archive member")
        compose(e,"stop","panel","worker","api")
        # Operator must use a fresh project/host: reject any existing artifacts or jobs database.
        compose(e,"run","--rm","--no-deps","-T","worker","python","-c","from pathlib import Path; p=Path('/data'); assert not any(p.iterdir()), 'Data volume not empty'")
        if e["FACTORY_DB"]=="postgres":
            compose(e,"up","-d","--wait","db")
            compose(e,"exec","-T","db","psql","-U","factory","-d","factory","-v","ON_ERROR_STOP=1","-c","DO $$ BEGIN IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema='public') THEN RAISE EXCEPTION 'Target database not empty'; END IF; END $$;")
        with (Path(temp)/"data.tar").open("rb") as f: compose(e,"run","--rm","--no-deps","-T","worker","tar","--no-same-owner","-C","/data","-xf","-",stdin=f)
        if e["FACTORY_DB"]=="postgres":
            with (Path(temp)/"database.dump").open("rb") as f: compose(e,"exec","-T","db","pg_restore","-U","factory","-d","factory","--exit-on-error",stdin=f)
        compose(e,"run","--rm","--no-deps","-T","worker","python","-c","from factory import db; db.init(); c=db.tx(True); d=c.__enter__(); d.execute('DELETE FROM sessions'); c.__exit__(None,None,None)")
        compose(e,"up","-d","--wait","api","worker","panel")

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="cmd",required=True)
    i=sub.add_parser("install")
    from bootstrap import preflight, PROFILES, normalize
    i.add_argument("--profile",type=normalize,choices=list(PROFILES),default="lite")
    i.add_argument("--allow-partial",action="store_true",help="Skip components blocked by explicit prerequisites; capacity gate remains mandatory")
    i.add_argument("--mode",choices=["local","vps"],default="local")
    i.add_argument("--domain",default="")
    i.add_argument("--port",type=int,default=8000)
    i.add_argument("--n8n",action="store_true")
    i.add_argument("--prepare-only",action="store_true")
    i.add_argument("--check-only",action="store_true",help="Read-only VPS and Docker capacity check; no config creation")
    i.add_argument("--skip-ai",action="store_true",help="Skip AI service/model provisioning; lite keeps core and host agent")
    i.add_argument("--skip-host-agent",action="store_true",help="Core only; use manual host setup later")
    for n in ("start","stop","status","doctor","logs","credentials","upgrade","uninstall","config-check"): sub.add_parser(n)
    gc=sub.add_parser("gc");gc.add_argument("--apply",action="store_true")
    sub.add_parser("gateway-secrets")
    b=sub.add_parser("backup");b.add_argument("--output")
    r=sub.add_parser("restore");r.add_argument("archive");r.add_argument("--confirm-fresh",required=True,action="store_true")
    import sys
    argv=sys.argv[1:]
    if "--profile" in argv:
        pos=argv.index("--profile")
        if argv[pos+1:pos+2]==["full"] and argv[pos+2:pos+3] in (["ai"],["komponen"],["components"]):
            argv[pos+1:pos+3]=["full-"+argv[pos+2]]
    a=p.parse_args(argv)
    if a.cmd=="install":
        if a.check_only:
            from bootstrap import preflight
            try: preflight(read_env() if ENV.exists() else {},a.profile,a.skip_ai,a.skip_host_agent,a.n8n,a.allow_partial,allow_existing=True)
            except (RuntimeError,ValueError,OSError,subprocess.SubprocessError) as ex: raise SystemExit("Preflight HOLD: "+(str(ex) if isinstance(ex,RuntimeError) else type(ex).__name__)) from None
            print("PASS: minimum preflight gate; no changes.");return
        if os.name=="posix" and platform.system()=="Linux" and os.geteuid()==0 and not a.skip_host_agent and not a.prepare_only:
            raise SystemExit("Use a non-root trusted Docker operator; see docs/20-smart-installer.md")
        if ENV.exists() and read_env().get("FACTORY_PROFILE","lite")!=a.profile:
            raise SystemExit("Existing profile differs; use staged migration or fresh deployment, not silent database/profile changes.")
        if not a.prepare_only:
            try: preflight(read_env() if ENV.exists() else {},a.profile,a.skip_ai,a.skip_host_agent,a.n8n,a.allow_partial)
            except (RuntimeError,ValueError,OSError,subprocess.SubprocessError) as ex: raise SystemExit("Preflight HOLD: "+str(ex)) from None
        if not ENV.exists():
            if not 1024<=a.port<=65535: p.error("Port must be 1024..65535")
            e=read_env(ROOT/".env.example")
            values={k:secrets.token_hex(32) for k in ("ADMIN_PASSWORD","AUTOMATION_TOKEN","DB_PASSWORD","N8N_ENCRYPTION_KEY","ROUTER_PASSWORD","ROUTER_JWT","ROUTER_API_SECRET","FREEAPI_ENCRYPTION_KEY")}
            e.update(values)
            profile=PROFILES[a.profile]
            e.update(FACTORY_PROFILE=a.profile,FACTORY_DB=profile["db"],FACTORY_DEPLOYMENT=a.mode,FACTORY_DOMAIN=a.domain,COOKIE_SECURE="true" if a.mode=="vps" else "false",LOCAL_PORT=str(a.port),FACTORY_N8N="false",FACTORY_INSTALL_N8N="true" if a.n8n else "false",FFMPEG_THREADS=profile["threads"],WORKER_CPUS=profile["worker_cpu"],WORKER_MEMORY=profile["worker_ram"],MAX_QUEUED_JOBS=str({"mini":5,"lite":5,"core":10,"standard":15,"full-ai":20,"full-components":20}[a.profile]))
            validate(e);write_env(e)
        else: print("Existing .env preserved. Edit configuration explicitly; no silent migration.")
    if not ENV.exists(): raise SystemExit("Run install first")
    e=read_env();validate(e)
    if a.cmd=="config-check":
        if not (ROOT/"monitor.env").is_file(): raise SystemExit("monitor.env missing; run install --prepare-only first")
        compose(e,"config","--quiet")
        print("PASS: Compose configuration (no containers started)")
        return
    if not (ROOT/"monitor.env").exists():
        fd=os.open(ROOT/"monitor.env",os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    if a.cmd=="gateway-secrets":
        # Add missing values without rotating existing credentials.
        additions={k:secrets.token_hex(32) for k in ("ROUTER_PASSWORD","ROUTER_JWT","ROUTER_API_SECRET","FREEAPI_ENCRYPTION_KEY") if not e.get(k)}
        if additions:
            fd=os.open(ENV,os.O_WRONLY|os.O_APPEND,0o600)
            with os.fdopen(fd,"a",encoding="utf-8") as f:
                f.write("\n"+"\n".join(f"{k}={v}" for k,v in additions.items())+"\n")
        print("Gateway secrets prepared; review image tags and enable flags explicitly.");return
    if a.cmd=="credentials":
        print("Admin user:",e["ADMIN_USER"]);print("Bootstrap password:",e["ADMIN_PASSWORD"]);print("If rotated in panel, bootstrap password is no longer valid.");return
    if a.cmd=="install" and a.prepare_only: print("Generated configuration; keep .env private.");return
    if a.cmd=="install":
        from bootstrap import bootstrap
        try: bootstrap(e,compose,a.skip_ai,a.skip_host_agent,a.allow_partial,a.n8n)
        except (RuntimeError,ValueError,OSError,subprocess.SubprocessError) as ex:
            import sys
            sys.path.insert(0,str(ROOT/"apps/backend/factory"))
            from control_diagnostics import classify,RULES
            code=classify(str(ex))
            log_event("BOOTSTRAP_ERROR",code)
            print("Diagnosis standar:",RULES[code][1])
            raise SystemExit("Installer stopped safely: "+(str(ex) if isinstance(ex,RuntimeError) else type(ex).__name__)+"; see docs/20-smart-installer.md") from None
        print("Dashboard:",("https://"+e["FACTORY_DOMAIN"]) if e["FACTORY_DEPLOYMENT"]=="vps" else "http://localhost:"+e["LOCAL_PORT"])
        print("Control Center: /api/control/ui")
        print("Retrieve bootstrap password privately: python3 scripts/manage.py credentials")
        return
    docker_ready()
    if a.cmd=="start":
        compose(e,"config","--quiet")
        compose(e,"up","-d","--build","--wait")
        print("Dashboard:",("https://"+e["FACTORY_DOMAIN"]) if e["FACTORY_DEPLOYMENT"]=="vps" else "http://localhost:"+e["LOCAL_PORT"])
        print("Use scripts/manage.py credentials to retrieve the admin password privately.")
    elif a.cmd=="stop": compose(e,"stop")
    elif a.cmd=="status": compose(e,"ps")
    elif a.cmd=="logs": compose(e,"logs","--tail=100","-f")
    elif a.cmd=="doctor":
        print(platform.platform(),platform.machine(), "CPU:",os.cpu_count(),"Free disk GiB:",round(shutil.disk_usage(ROOT).free/2**30,1))
        compose(e,"config","--quiet");compose(e,"ps")
        compose(e,"exec","-T","worker","ffmpeg","-version")
    elif a.cmd=="gc":
        if a.apply:
            compose(e,"stop","panel","worker","api")
            try: compose(e,"run","--rm","--no-deps","-T","worker","python","-m","factory.artifacts","--apply","--services-stopped")
            finally: compose(e,"up","-d","api","worker","panel")
        else: compose(e,"run","--rm","--no-deps","-T","worker","python","-m","factory.artifacts")
    elif a.cmd=="backup": backup(e,a.output)
    elif a.cmd=="restore": restore(e,a.archive)
    elif a.cmd=="upgrade":
        print("Stage a reviewed release first. Taking backup prior to rebuild.")
        backup(e);compose(e,"up","-d","--build","--wait")
    elif a.cmd=="uninstall":
        print("Removing containers/networks only; volumes retained.")
        compose(e,"down")
if __name__=="__main__":
    try: main()
    except subprocess.CalledProcessError as exc: raise SystemExit(f"Operation failed (exit {exc.returncode}); see logs/manager.jsonl and docker compose logs.") from None
