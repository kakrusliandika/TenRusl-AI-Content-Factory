"""One-command Linux VPS bootstrap. Explicit gates, no destructive remediation."""
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GIB=2**30
def command(args, timeout=20):
    return subprocess.check_output(args,text=True,timeout=timeout,stderr=subprocess.DEVNULL).strip()
def available_memory():
    try: return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
    except (OSError,ValueError,StopIteration): return 0
def is_linux(): return platform.system()=="Linux"
def doctor(e, *, build=True, skip_host_agent=False, allow_existing=False):
    if sys.version_info<(3,10): raise RuntimeError("Python 3.10+ required")
    if os.environ.get("DOCKER_HOST") or os.environ.get("DOCKER_CONTEXT"): raise RuntimeError("Unset DOCKER_HOST/DOCKER_CONTEXT; use local daemon only")
    if platform.machine().lower() not in ("x86_64","amd64","aarch64","arm64"): raise RuntimeError("Unsupported CPU architecture")
    if is_linux() and not skip_host_agent:
        if os.geteuid()==0: raise RuntimeError("Clone/run as non-root trusted Docker operator with sudo; see docs/20-smart-installer.md")
        if not shutil.which("sudo") or not Path("/run/systemd/system").is_dir(): raise RuntimeError("Linux systemd and sudo required for automatic host agent; use --skip-host-agent or documented manual setup")
        if not shutil.which("systemctl"): raise RuntimeError("systemctl not available")
        if not allow_existing and shutil.which("docker") and subprocess.run(["systemctl","is-active","--quiet","tenrusl-control-agent.service"]).returncode==0:
            raise RuntimeError("Host agent already active. Use panel to manage components. For maintenance stop it only after queue is empty; see upgrade guide.")
    if not shutil.which("docker"): raise RuntimeError("Docker not installed; follow official per-distro setup in docs/20-smart-installer.md")
    endpoint=command(["docker","context","inspect","--format","{{.Endpoints.docker.Host}}"])
    if not (endpoint.startswith("unix://") or (not is_linux() and endpoint.startswith("npipe://"))):
        raise RuntimeError("Docker context must point to a local daemon")
    info=json.loads(command(["docker","info","--format","{{json .}}"]))
    command(["docker","compose","version"])
    if is_linux() and not skip_host_agent and (command(["docker","context","show"])!="default" or endpoint!="unix:///var/run/docker.sock"):
        raise RuntimeError("Automatic host agent requires default local Docker socket/context")
    if is_linux() and not skip_host_agent and any("rootless" in x for x in info.get("SecurityOptions",[])):
        raise RuntimeError("Rootless Docker requires separate supervised agent setup")
    if is_linux():
        try: distro=platform.freedesktop_os_release().get("PRETTY_NAME","Linux")
        except OSError: distro="Linux"
    else: distro=platform.system()
    disk_paths=[Path("/"),ROOT]
    if is_linux():
        docker_dir=Path(info.get("DockerRootDir","/var/lib/docker"))
        for candidate in (docker_dir,Path("/var/lib/containerd")):
            try:
                shutil.disk_usage(candidate); disk_paths.append(candidate)
            except OSError: pass
    disk=min(shutil.disk_usage(p).free for p in disk_paths)
    needed=(6 if build else 3)*GIB
    ram=int(info.get("MemTotal",0))
    cpus=int(info.get("NCPU",0))
    print(f"🖥️  {distro} | {platform.machine()} | Docker CPU={cpus} | RAM={ram/GIB:.1f} GiB",flush=True)
    print(f"💾 Storage minimum across root/project/Docker paths: {disk/GIB:.1f} GiB (gate {needed/GIB:.0f} GiB)",flush=True)
    if disk<needed: raise RuntimeError("Storage gate: insufficient safe root/Docker build reserve")
    if ram<2*GIB or cpus<1: raise RuntimeError("RAM/CPU gate: core lite requires at least 2 GiB Docker memory and 1 CPU")
    model_root=Path(e.get("FACTORY_MODELS_DIR") or ROOT/"control-models")
    while not model_root.exists() and model_root!=model_root.parent: model_root=model_root.parent
    model_free=shutil.disk_usage(model_root).free
    print(f"🧠 AI pre-check: model disk {model_free/GIB:.1f} GiB; available host RAM {available_memory()/GIB:.1f} GiB")
    if ram<4*GIB or available_memory()<int(2.5*GIB) or disk<(3072+1500)*2**20 or model_free<(2048+512)*2**20:
        print("⏸️  AI likely HOLD until capacity improves; checked again after core startup.")
    return {"ram":ram,"cpus":cpus,"disk":disk}

def needs_build():
    image_tags=("tenrusl-content-factory:1.2.0-rc.2","tenrusl-rust-panel:1.2.0-rc.2")
    return not shutil.which("docker") or any(subprocess.run(["docker","image","inspect",image],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15).returncode!=0 for image in image_tags)
def bootstrap(e, compose, skip_ai=False, skip_host_agent=False):
    # Host agent owns operational actions; never run installer as root.
    build=needs_build()
    info=doctor(e, build=build, skip_host_agent=skip_host_agent)
    managed=is_linux() and not skip_host_agent
    if managed:
        subprocess.run(["bash",str(ROOT/"scripts/setup-control-agent.sh")],cwd=ROOT,check=True)
    else:
        # API bind source must exist on non-managed installations, even without a host agent.
        (ROOT/"control-spool").mkdir(mode=0o750,exist_ok=True)
        print("ℹ️  Host agent not provisioned; click-to-install disabled until manually configured.")
    compose(e,"config","--quiet")
    print("📦 Starting core services (API, worker, panel and explicitly enabled services)...",flush=True)
    compose(e,"up","-d","--build" if build else "--no-build","--wait","--wait-timeout","240")
    if managed:
        subprocess.run(["bash",str(ROOT/"scripts/setup-control-agent.sh"),"--systemd"],cwd=ROOT,check=True)
    if skip_ai or not managed:
        print("ℹ️  Assistant not provisioned; rule-based diagnosis remains available.")
        return
    if e.get("FACTORY_LLAMA")=="true":
        print("ℹ️  Existing llama service preserved. Check local AI readiness in Control Center.")
        return
    if info["ram"]<4*GIB or available_memory()< int(2.5*GIB):
        print("⏸️  AI HOLD: require ≥4 GiB Docker RAM and ≥2.5 GiB host available memory. Install later from Control Center.")
        return
    # Queue the same restricted action as the web panel. Agent owns all writes/rollback.
    print("🧠 Provisioning free local troubleshooting assistant (no API key)...",flush=True)
    requests=ROOT/"control-spool/requests"; status=ROOT/"control-spool/status"
    ident=uuid.uuid4().hex
    temp=requests/("."+ident)
    with os.fdopen(os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o660),"w") as f:
        json.dump({"id":ident,"service":"llama","action":"install","created":int(time.time())},f)
    temp.chmod(0o660); os.replace(temp,requests/(ident+".json"))
    last=None
    deadline=time.monotonic()+1800
    while time.monotonic()<deadline:
        try: row=json.loads((status/(ident+".json")).read_text())
        except (OSError,ValueError): time.sleep(2); continue
        logs=row.get("logs",[])
        event=(row.get("progress"),logs[-1]["message"] if logs else row.get("state"))
        if last!=event:
            print(f"  {event[0]}% · {event[1]}",flush=True);last=event
        if row.get("state") in ("SUCCEEDED","FAILED","INTERRUPTED"):
            print("✅ AI local service ready (health checked); inference verified on first diagnosis." if row["state"]=="SUCCEEDED" else "⏸️  AI not ready. Core remains available; review operation log and retry from panel.")
            return
        time.sleep(2)
    print("⏸️  AI operation still pending. Check Control Center history; do not resubmit until finished.")
