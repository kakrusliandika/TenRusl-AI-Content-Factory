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
sys.path.insert(0,str(ROOT/"apps/backend/factory"))
from deployment_plan import plan, PROFILES, normalize
from host_capacity import capacity
GIB=2**30
def command(args, timeout=20):
    return subprocess.check_output(args,text=True,timeout=timeout,stderr=subprocess.DEVNULL).strip()
def available_memory():
    try: return int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
    except (OSError,ValueError,StopIteration): return 0
def is_linux(): return platform.system()=="Linux"
def doctor(e, *, build=True, skip_host_agent=False, allow_existing=False, enforce_baseline=True):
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
    if enforce_baseline and disk<needed: raise RuntimeError("Storage gate: insufficient safe root/Docker build reserve")
    if enforce_baseline and (ram<2*GIB or cpus<1): raise RuntimeError("RAM/CPU gate: core lite requires at least 2 GiB Docker memory and 1 CPU")
    model_root=Path(e.get("FACTORY_MODELS_DIR") or ROOT/"control-models")
    while not model_root.exists() and model_root!=model_root.parent: model_root=model_root.parent
    model_free=shutil.disk_usage(model_root).free
    print(f"🧠 AI pre-check: model disk {model_free/GIB:.1f} GiB; available host RAM {available_memory()/GIB:.1f} GiB")
    if ram<4*GIB or available_memory()<int(2.5*GIB) or disk<(3072+1500)*2**20 or model_free<(2048+512)*2**20:
        print("⏸️  AI likely HOLD until capacity improves; checked again after core startup.")
    return {"ram":ram,"cpus":cpus,"disk":disk,"capacity":capacity(info,e.get("FACTORY_MODELS_DIR"),e.get("FACTORY_INSTABOX_BIND")=="true")}

def needs_build():
    image_tags=("tenrusl-content-factory:1.3.0","tenrusl-rust-panel:1.3.0")
    return not shutil.which("docker") or any(subprocess.run(["docker","image","inspect",image],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15).returncode!=0 for image in image_tags)
def prerequisites(e):
    import re
    try: budget=int(e.get("OLLAMA_MODEL_BUDGET_MIB","0"))
    except ValueError: budget=0
    return {"tools_lock":(ROOT/"requirements.extended.lock").is_file() and (ROOT/"requirements.extended.lock").stat().st_size>100,
            "ollama_ready":bool(re.fullmatch(r"[A-Za-z0-9./:_-]+@sha256:[a-f0-9]{64}",e.get("OLLAMA_IMAGE","")) and e.get("OLLAMA_MODEL") and budget>=1),
            "ollama_model_budget_mib":budget if budget>=1 else 2048}

def preflight(e,profile,skip_ai=False,skip_host_agent=False,n8n=False,partial=False,allow_existing=False):
    info=doctor(e,build=needs_build(),skip_host_agent=skip_host_agent,allow_existing=allow_existing,enforce_baseline=False)
    n8n=n8n or e.get("FACTORY_INSTALL_N8N")=="true"
    enabled=[k for k in ("n8n","9router","freellmapi","ollama","searxng","llama") if e.get("FACTORY_"+k.upper())=="true"]
    result=plan(profile,capacity=info["capacity"],cold=needs_build(),skip_ai=skip_ai,skip_host_agent=skip_host_agent,n8n=n8n,enabled=enabled,prerequisites=prerequisites(e))
    print("📋 Profile:",result["profile"],"|",result["db"])
    for row in result["targets"]: print("  +",row["name"],f"({row['budget_mib']} MiB)")
    for row in result["checks"]: print("  "+("PASS" if row["ok"] else "HOLD"),row["key"],"available",row["available"],"required",row["required"])
    for row in result["blockers"]: print("  CONFIG REQUIRED",row["id"],":",row["reason"])
    if result["optional_ai"]: print("  Optional local assistant: +1500 MiB image, +512 MiB models; Docker RAM >=4096 MiB; checked again by agent.")
    if profile=="full-components": print("  Manual/external/runtime components:",", ".join(x["name"] for x in result["manual"]))
    if not result["capacity_ok"]: raise RuntimeError("Storage/RAM/CPU cumulative profile gate failed; no installation started")
    if result["targets"] and not is_linux(): raise RuntimeError("Managed profiles require Linux systemd; native desktop supports core-only")
    if result["blockers"] and not partial: raise RuntimeError("Review missing prerequisites or explicitly use --allow-partial; no installation started")
    return result

def enqueue(service, timeout=1800):
    requests=ROOT/"control-spool/requests";status=ROOT/"control-spool/status"
    ident=uuid.uuid4().hex;temp=requests/("."+ident)
    with os.fdopen(os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o644),"w") as f:
        json.dump({"id":ident,"service":service,"action":"install","created":int(time.time())},f)
    temp.chmod(0o644);os.replace(temp,requests/(ident+".json"))
    last=None;deadline=time.monotonic()+timeout
    print("📦",service,"operation",ident,flush=True)
    while time.monotonic()<deadline:
        try: row=json.loads((status/(ident+".json")).read_text())
        except (OSError,ValueError): time.sleep(2); continue
        logs=row.get("logs",[])
        event=(row.get("progress"),logs[-1]["message"] if logs else row.get("state"))
        if last!=event: print(f"  {event[0]}% · {event[1]}",flush=True);last=event
        if row.get("state") in ("SUCCEEDED","FAILED","INTERRUPTED"): return row["state"]
        time.sleep(2)
    return "PENDING"

def bootstrap(e, compose, skip_ai=False, skip_host_agent=False, partial=False, n8n=False):
    build=needs_build();profile=e.get("FACTORY_PROFILE","lite")
    result=preflight(e,profile,skip_ai,skip_host_agent,n8n,partial)
    managed=is_linux() and not skip_host_agent
    if result["targets"] and not managed: raise RuntimeError("Managed profile requires Linux systemd host agent")
    if managed: subprocess.run(["bash",str(ROOT/"scripts/setup-control-agent.sh")],cwd=ROOT,check=True)
    else: (ROOT/"control-spool").mkdir(mode=0o750,exist_ok=True)
    compose(e,"config","--quiet")
    compose(e,"up","-d","--build" if build else "--no-build","--wait","--wait-timeout","240")
    if managed: subprocess.run(["bash",str(ROOT/"scripts/setup-control-agent.sh"),"--systemd"],cwd=ROOT,check=True)
    targets=[x["id"] for x in result["targets"] if x["id"] not in {y["id"] for y in result["blockers"]}]
    if result["optional_ai"] and managed and "llama" not in targets and e.get("FACTORY_LLAMA")!="true":
        if available_memory()>=int(2.5*GIB) and result["checks"][2]["available"]>=4096: targets.insert(0,"llama")
        else: print("AI HOLD: available memory insufficient; rule-based diagnosis active.")
    incomplete=[]
    for service in targets:
        if service in ("n8n","9router","freellmapi","ollama","searxng","llama") and e.get("FACTORY_"+service.upper())=="true": continue
        state=enqueue(service)
        if state!="SUCCEEDED":
            incomplete.append(service)
            print("HOLD:",service,state,"; inspect operation history")
            if state=="PENDING": break
    if incomplete or result["blockers"]:
        print("PARTIAL: core ready; incomplete targets:",", ".join(incomplete+[x["id"] for x in result["blockers"]]))
        if result["targets"] and not partial: raise RuntimeError("Some profile components not ready; inspect Control Center, do not resubmit pending operations")
    print("✅ Core ready. Health checks do not equal functional integration.")
