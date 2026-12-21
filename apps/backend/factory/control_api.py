"""Admin-only control plane. No Docker socket, shell, arbitrary URLs or credentials."""
import asyncio
import contextlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal
from . import auth, db, maintenance, control_secrets, control_assistant, integrations, deployment_plan

router=APIRouter(prefix="/api/control")
HERE=Path(__file__).parent
CATALOG=json.loads((HERE/"control_catalog.json").read_text())
SERVICES={x["id"] for x in CATALOG if x["kind"] in ("service","model","build")}
ID=re.compile(r"[a-f0-9]{32}\Z")
def spool(): return Path(os.getenv("FACTORY_CONTROL_SPOOL","/control"))
def read(path,default=None):
    try:
        if path.is_symlink() or path.stat().st_size>512*1024: return default
        return json.loads(path.read_text())
    except (OSError,ValueError): return default

def agent():
    a=read(spool()/"status"/"agent.json",{}) or {}
    a["online"]=time.time()-a.get("updated",0)<45
    return a

@router.get("/ui",include_in_schema=False)
def ui():
    return FileResponse(HERE/"control_ui"/"index.html",media_type="text/html")

@router.get("/guide",dependencies=[Depends(auth.require_admin)],include_in_schema=False)
def guide():
    return FileResponse(HERE/"guides"/"22-profiles-integrations.md",media_type="text/plain; charset=utf-8")

@router.get("/ui/{name}",include_in_schema=False)
def assets(name:str):
    types={"control.js":"text/javascript","operation-state.mjs":"text/javascript","control.css":"text/css","studio.svg":"image/svg+xml","icons.mjs":"text/javascript","workspace.svg":"image/svg+xml"}
    if name not in types: raise HTTPException(404)
    return FileResponse(HERE/"control_ui"/name,media_type=types[name])

class Operation(BaseModel):
    service:str=Field(max_length=30)
    action:Literal["install","start","stop","restart","check"]
    confirm:Literal[True]

@router.get("/status",dependencies=[Depends(auth.require_admin)])
def status():
    a=agent()
    assistant=control_assistant.availability()
    mods={"pydantic_ai":"pydantic_ai","whisper":"faster_whisper","silero":"faster_whisper","opencv":"cv2","pysubs2":"pysubs2","trafilatura":"trafilatura","rss":"feedparser"}
    monitor={x["id"]:x for x in __import__("factory.monitor",fromlist=["registry"]).registry()["services"]}
    rows=[]
    for item in CATALOG:
        row=dict(item); key=row["id"]; kind=row["kind"]
        if kind=="service":
            row.update(state=a.get("services",{}).get(key,"UNKNOWN") if a["online"] else "AGENT_OFFLINE", probe=monitor.get(key,{}).get("status","NOT_CONFIGURED"),dashboard=monitor.get(key,{}).get("dashboard",""))
            if key=="llama": row["probe"]="REACHABLE" if assistant=="LOCAL_READY" else "NOT_READY"
            if key in control_secrets.KEYS:
                saved=control_secrets.token(key)
                row["credential_configured"]=bool(saved if saved is not None or key=="n8n" else os.getenv("MONITOR_"+key.upper()+"_TOKEN"))
        elif kind=="build": row["state"]=a.get("tools_pack","UNKNOWN") if a["online"] else "AGENT_OFFLINE"
        elif kind=="model": row["state"]=a.get("models",{}).get(key,"UNKNOWN") if a["online"] else "AGENT_OFFLINE"
        elif kind=="runtime":
            if key=="piper": available=bool(shutil.which("piper")) or importlib.util.find_spec("piper") is not None
            elif key=="libass":
                try: available=" subtitles " in subprocess.check_output(["ffmpeg","-hide_banner","-filters"],text=True,stderr=subprocess.DEVNULL,timeout=3)
                except (OSError,subprocess.SubprocessError): available=False
            else: available=importlib.util.find_spec(mods[key]) is not None
            row["state"]="RUNTIME_PRESENT" if available else "NOT_INSTALLED"
        elif kind=="host": row["state"]=a.get("tools",{}).get(key,"UNKNOWN") if a["online"] else "AGENT_OFFLINE"
        elif kind=="builtin": row["state"]="AVAILABLE"
        elif kind=="external": row["state"]=monitor.get(key,{}).get("status","NOT_CONFIGURED")
        else: row["state"]="REVIEW_REQUIRED"
        rows.append(row)
    return {"agent":a,"components":rows,"assistant":assistant,"database":"postgresql" if db.POSTGRES else "sqlite"}

@router.post("/operations",status_code=202,dependencies=[Depends(auth.require_admin)])
def submit(payload:Operation):
    if payload.service not in SERVICES: raise HTTPException(422,"Operasi tidak didukung")
    kind=next(x["kind"] for x in CATALOG if x["id"]==payload.service)
    if kind in ("model","build") and payload.action not in ("install","check"):
        raise HTTPException(422,"Operasi tidak didukung untuk tipe komponen ini")
    a=agent()
    if not a["online"]: raise HTTPException(503,"Agen host belum aktif")
    if not a.get("docker_ready"): raise HTTPException(503,"Docker host belum siap")
    requests=spool()/"requests"
    if sum(1 for _ in requests.glob("*.json"))>=8: raise HTTPException(429,"Antrean operasi penuh")
    ident=uuid.uuid4().hex
    path=requests/(ident+".json")
    temp=requests/("."+ident)
    try:
        with os.fdopen(os.open(temp,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o644),"w") as f:
            json.dump({"id":ident,"service":payload.service,"action":payload.action,"created":db.now()},f)
        # The host operator owns the private spool directory, but may not
        # belong to container GID 10001. Requests contain no credentials.
        # Directory 2770 restricts traversal; 0644 permits the operator to read.
        os.chmod(temp,0o644)
        os.replace(temp,path)
    except OSError: raise HTTPException(503,"Spool agen tidak dapat ditulis")
    finally: temp.unlink(missing_ok=True)
    with db.tx(True) as d: db.event(d,"CONTROL_REQUEST",payload.service+" "+payload.action)
    return {"id":ident,"state":"QUEUED"}

def queued(row):
    return {"id":row["id"],"service":row["service"],"action":row["action"],
            "created":row["created"],"updated":row["created"],"state":"QUEUED",
            "progress":0,"logs":[{"time":row["created"],"message":"Permintaan tersimpan; menunggu agen host."}]}

def operation_row(ident):
    status=spool()/"status"/(ident+".json")
    pending=spool()/"requests"/(ident+".json")
    # Agent publishes status before unlinking request. Re-read status to
    # close the race where the request vanishes between the two reads.
    row=read(status)
    if row: return row
    row=read(pending)
    if isinstance(row,dict) and all(k in row for k in ("id","service","action","created")):
        return read(status) or queued(row)
    return read(status)

@router.get("/operations",dependencies=[Depends(auth.require_admin)])
def operations():
    ids={path.stem for directory in ("requests","status")
         for path in (spool()/directory).glob("*.json") if ID.fullmatch(path.stem)}
    rows=[row for ident in ids if (row:=operation_row(ident))]
    return sorted(rows,key=lambda row:row.get("updated",row.get("created",0)),reverse=True)[:60]

@router.get("/operations/{ident}",dependencies=[Depends(auth.require_admin)])
def operation(ident:str):
    if not ID.fullmatch(ident): raise HTTPException(404)
    row=operation_row(ident)
    if row: return row
    raise HTTPException(404,"Operasi tidak ditemukan. Periksa riwayat dan kondisi container; jangan langsung mengulang instalasi.")

@router.post("/operations/{ident}/diagnose",dependencies=[Depends(auth.require_admin)])
def diagnose(ident:str):
    row=operation(ident)
    if row.get("state") not in ("FAILED","INTERRUPTED"): raise HTTPException(409,"Diagnosis tersedia setelah operasi gagal atau terputus")
    return control_assistant.diagnose(row,agent(),SERVICES)

class Password(BaseModel):
    current:str=Field(min_length=1,max_length=512)
    new:str=Field(min_length=16,max_length=512)

@router.post("/password",dependencies=[Depends(auth.require_admin)])
def password(payload:Password,request:Request,response:Response):
    auth.change_password(payload.current,payload.new,request.cookies["factory_session"])
    response.delete_cookie("factory_session",path="/")
    return {"ok":True,"reauthenticate":True}

class Restore(BaseModel):
    id:str=Field(max_length=40)
    format:Literal["sql","json"]
    confirm:Literal[True]

class Schedule(BaseModel):
    hours:Literal[0,6,12,24,48,168]

def interval():
    with db.tx() as d:
        row=d.execute("SELECT value FROM settings WHERE key='backup_interval_hours'").fetchone()
    return int(row["value"]) if row else 24

@router.get("/backups",dependencies=[Depends(auth.require_admin)])
def backups():
    return {"supported":not db.POSTGRES,"hours":interval(),"items":maintenance.list_backups() if not db.POSTGRES else []}

@router.post("/backups",dependencies=[Depends(auth.require_admin)])
def backup():
    try: return maintenance.backup()
    except (ValueError,OSError) as e: raise HTTPException(409,str(e) if isinstance(e,ValueError) else "Backup storage error")

@router.put("/backups/schedule",dependencies=[Depends(auth.require_admin)])
def schedule(payload:Schedule):
    if db.POSTGRES: raise HTTPException(409,"SQLite only")
    with db.tx(True) as d:
        d.execute("INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",("backup_interval_hours",str(payload.hours)))
        db.event(d,"BACKUP_SCHEDULE","Interval hours: "+str(payload.hours))
    return {"hours":payload.hours}

@router.get("/backups/{ident}/{fmt}",dependencies=[Depends(auth.require_admin)])
def download(ident:str,fmt:str):
    try: path=maintenance.checked(ident,fmt)
    except (ValueError,OSError,KeyError): raise HTTPException(404,"Backup tidak valid")
    return FileResponse(path,filename=ident+"."+fmt,media_type="application/octet-stream")

@router.post("/restore",dependencies=[Depends(auth.require_admin)])
def restore(payload:Restore):
    try: return {"ok":True,"recovery_backup":maintenance.restore(payload.id,payload.format)}
    except (ValueError,OSError,KeyError) as e: raise HTTPException(409,str(e) if isinstance(e,ValueError) else "Restore gagal")

async def backup_loop():
    # Don't block the event loop, avoid concurrent scheduled attempts.
    while True:
        await asyncio.sleep(60)
        try: await asyncio.to_thread(maintenance.automatic)
        except Exception as e:
            with contextlib.suppress(Exception):
                with db.tx(True) as d: db.event(d,"BACKUP_ERROR",type(e).__name__)

class GatewayCredential(BaseModel):
    model_config={"extra":"forbid"}
    token:str=Field(max_length=4000)

@router.put("/gateway/{key}",dependencies=[Depends(auth.require_admin)])
def gateway(key:str,payload:GatewayCredential):
    if key not in control_secrets.KEYS: raise HTTPException(404)
    if any(ord(x)<33 or ord(x)>126 for x in payload.token): raise HTTPException(422,"Token must not contain whitespace/control characters")
    try: control_secrets.save(key,payload.token)
    except OSError: raise HTTPException(503,"Credential storage unavailable")
    with db.tx(True) as d: db.event(d,"GATEWAY_CREDENTIAL_UPDATED",key+" integration credential")
    return {"saved":True}

@router.post("/gateway/{key}/check",dependencies=[Depends(auth.require_admin)])
def gateway_check(key:str):
    if key not in control_secrets.KEYS: raise HTTPException(404)
    if key=="n8n": return integrations.workflow_list()
    from . import monitor
    return monitor.probe(key,force_default=True)


def plan_context(a):
    cap=a if a.get("online") and a.get("docker_ready") else {}
    present=[k for k,v in a.get("services",{}).items() if v in ("HEALTHY","RUNNING","EXITED","UNHEALTHY","CREATED")]
    present += [k for k,v in a.get("models",{}).items() if v=="FILES_PRESENT"]
    if a.get("tools_pack")=="IMAGE_BUILT": present.append("tools-pack")
    return {"capacity":cap,"present":present,"enabled":[k for k,v in a.get("services",{}).items() if v in ("HEALTHY","RUNNING")],"prerequisites":a.get("prerequisites",{}),"cold":False}

@router.get("/profiles",dependencies=[Depends(auth.require_admin)])
def profiles():
    a=agent(); context=plan_context(a)
    return {"profiles":[deployment_plan.plan(p,**context) for p in deployment_plan.PROFILES],
            "current":a.get("profile","unknown"),"scope":"Preflight estimates; CLI provisions fresh profiles. Existing DB/profile is not silently migrated."}

class SelectionPlan(BaseModel):
    model_config={"extra":"forbid"}
    services:list[str]=Field(min_length=1,max_length=8)

@router.post("/selection-plan",dependencies=[Depends(auth.require_admin)])
def selection_plan(payload:SelectionPlan):
    if any(k not in SERVICES for k in payload.services): raise HTTPException(422,"Unknown component")
    a=agent();p=a.get("profile","lite")
    if p not in deployment_plan.PROFILES: p="lite"
    return deployment_plan.plan(p,selection=payload.services,**plan_context(a))

@router.get("/connections/{key}",dependencies=[Depends(auth.require_admin)])
def connection(key:str):
    if key=="llama":
        ready=control_assistant.availability()=="LOCAL_READY"
        return {"status":"REACHABLE" if ready else "NOT_READY","detail":"Local assistant readiness; inference not tested"}
    if key not in ("n8n","9router","freellmapi","ollama","searxng"): raise HTTPException(404)
    from . import monitor
    return monitor.probe(key,force_default=True)

@router.get("/connections",dependencies=[Depends(auth.require_admin)])
def connections():
    return integrations.checks()

class StarterImport(BaseModel):
    name:Literal["01-manual-draft.json","02-schedule-draft.json","03-health-check.json"]
    confirm:Literal[True]

@router.post("/n8n/starter",dependencies=[Depends(auth.require_admin)])
def n8n_starter(payload:StarterImport):
    result=integrations.import_starter(payload.name)
    with db.tx(True) as d: db.event(d,"N8N_STARTER",payload.name+" "+result["status"])
    return result

@router.get("/n8n/template/{name}",dependencies=[Depends(auth.require_admin)])
def n8n_template(name:str):
    if name not in integrations.TEMPLATES: raise HTTPException(404)
    return FileResponse(integrations.WORKFLOWS/name,filename=name,media_type="application/json")
