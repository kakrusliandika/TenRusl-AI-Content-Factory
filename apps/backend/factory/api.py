import contextlib
import asyncio
from . import monitor, artifacts, control_api
import hashlib
import json
import secrets
import shutil
import uuid
import zipfile
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated
from fastapi import FastAPI, Depends, Header, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask
from . import auth, config as c, db, models

@contextlib.asynccontextmanager
async def lifespan(app):
    if len(c.ADMIN_PASSWORD)<16:
        raise RuntimeError("ADMIN_PASSWORD must contain at least 16 characters; run installer")
    if c.AUTOMATION_TOKEN and len(c.AUTOMATION_TOKEN)<32:
        raise RuntimeError("AUTOMATION_TOKEN must contain at least 32 characters")
    db.init()
    task=asyncio.create_task(monitor.loop())
    backup_task=asyncio.create_task(control_api.backup_loop())
    try: yield
    finally:
        backup_task.cancel()
        with contextlib.suppress(asyncio.CancelledError): await backup_task
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError): await task

app=FastAPI(title="TenRusl AI Content Factory",version="1.2.0-rc.2",lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)
app.include_router(control_api.router)
Admin=Annotated[str,Depends(auth.require_admin)]
Submit=Annotated[str,Depends(auth.require_submit)]

@app.middleware("http")
async def security(request,call_next):
    if request.url.path.startswith("/api/"):
        length=request.headers.get("content-length")
        if length and (not length.isdigit() or int(length)>150000):
            return JSONResponse({"detail":"Request too large"},413)
        if request.method in ("POST","PUT","PATCH"):
            # Limit chunked/unknown-length bodies too. Starlette caches body for downstream.
            body=await request.body()
            if len(body)>150000: return JSONResponse({"detail":"Request too large"},413)
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="no-referrer"
    response.headers["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
    if request.url.path.startswith("/api/"): response.headers["Cache-Control"]="no-store"
    return response

@app.get("/healthz")
def health():
    with db.tx() as d: d.execute("SELECT 1")
    return {"status":"ok"}

@app.post("/api/login")
def login(payload:models.Login,response:Response,request:Request):
    if request.headers.get("x-factory-request")!="1": raise HTTPException(403,"CSRF header required")
    token,code=auth.login(payload.username,payload.password)
    if not token: raise HTTPException(code,"Too many attempts; wait five minutes" if code==429 else "Invalid credentials")
    response.set_cookie("factory_session",token,httponly=True,secure=c.COOKIE_SECURE,samesite="strict",max_age=c.SESSION_TTL,path="/")
    return {"username":c.ADMIN_USER}

@app.post("/api/logout")
def logout(request:Request,response:Response,_:Admin):
    with db.tx(True) as d: d.execute("DELETE FROM sessions WHERE digest=?",(auth.session_digest(request.cookies["factory_session"]),))
    response.delete_cookie("factory_session",path="/")
    return {"ok":True}

@app.get("/api/me")
def me(_:Admin):
    return {"username":c.ADMIN_USER,"version":"1.2.0-rc.2"}

@app.get("/api/openapi")
def schema(_:Admin):
    return app.openapi()

def get(d,ident):
    row=d.execute("SELECT * FROM jobs WHERE id=?",(ident,)).fetchone()
    if not row: raise HTTPException(404,"Job not found")
    return row

def details(d,ident):
    r=db.decode(get(d,ident))
    r["events"]=[dict(x) for x in d.execute("SELECT kind,detail,created FROM events WHERE job_id=? ORDER BY created DESC,id DESC LIMIT 100",(ident,)).fetchall()]
    r["publications"]=[dict(x) for x in d.execute("SELECT platform,state,reference,updated FROM publications WHERE job_id=?",(ident,)).fetchall()]
    return r

@app.post("/api/jobs",status_code=201)
def create(payload:models.JobInput,_:Submit,idempotency_key:Annotated[str|None,Header(max_length=120)]=None):
    if payload.mode=="local_ai" and not c.OLLAMA_MODEL and not payload.script: raise HTTPException(409,"Local AI is not configured; select offline template")
    ident=uuid.uuid4().hex; n=db.now()
    prompts=payload.prompts|{"_mode":payload.mode}
    raw=db.jsonstr(payload.model_dump(mode="json"))
    h=hashlib.sha256(raw.encode()).hexdigest()
    with db.tx(True) as d:
        if db.POSTGRES: d.execute("SELECT value FROM settings WHERE key='schema' FOR UPDATE")
        if idempotency_key:
            old=d.execute("SELECT * FROM jobs WHERE idem=?",(idempotency_key,)).fetchone()
            if old:
                if old["input_hash"]!=h: raise HTTPException(409,"Idempotency key reused with different input")
                return db.decode(old)
        count=d.execute("SELECT COUNT(*) AS n FROM jobs WHERE state IN ('DRAFT_QUEUED','RENDER_QUEUED','DRAFTING','RENDERING')").fetchone()["n"]
        if count>=c.MAX_JOBS: raise HTTPException(429,"Queue full")
        d.execute("""INSERT INTO jobs(id,title,brief,language,prompts,script,sources,state,progress,attempt,created,updated,idem,input_hash)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(ident,payload.title,payload.brief,payload.language,db.jsonstr(prompts),db.jsonstr(payload.script),db.jsonstr([s.model_dump() for s in payload.sources]),"DRAFT_QUEUED",0,0,n,n,idempotency_key,h))
        db.event(d,"DRAFT_QUEUED","Job created",ident)
        return db.decode(get(d,ident))

@app.get("/api/jobs")
def jobs(_:Admin,limit:int=50,offset:int=0):
    if not 1<=limit<=200 or not 0<=offset<=1000000: raise HTTPException(422,"Invalid pagination")
    with db.tx() as d: return [db.decode(r) for r in d.execute("SELECT * FROM jobs ORDER BY created DESC,id DESC LIMIT ? OFFSET ?",(limit,offset)).fetchall()]

@app.get("/api/jobs/{ident}")
def job(ident:str,_:Admin):
    with db.tx() as d: return details(d,ident)

@app.get("/api/automation/jobs/{ident}")
def automation_status(ident:str,_:Submit):
    with db.tx() as d:
        r=get(d,ident)
        return {k:r[k] for k in ("id","state","progress","updated")}

@app.put("/api/jobs/{ident}/script")
def save_script(ident:str,payload:models.ScriptInput,_:Admin):
    with db.tx(True) as d:
        r=get(d,ident)
        cur=d.execute("UPDATE jobs SET script=?,artifact=NULL,updated=? WHERE id=? AND state='SCRIPT_REVIEW'",(db.jsonstr(payload.script),db.now(),ident))
        if not cur.rowcount: raise HTTPException(409,"Script can only be edited during review")
        db.event(d,"SCRIPT_EDITED","Admin edited script",ident)
        return details(d,ident)

@app.post("/api/jobs/{ident}/render")
def render(ident:str,_:Admin):
    with db.tx(True) as d:
        if db.POSTGRES: d.execute("SELECT value FROM settings WHERE key='schema' FOR UPDATE")
        r=get(d,ident)
        count=d.execute("SELECT COUNT(*) AS n FROM jobs WHERE state IN ('DRAFT_QUEUED','RENDER_QUEUED','DRAFTING','RENDERING')").fetchone()["n"]
        if count>=c.MAX_JOBS: raise HTTPException(429,"Queue full")
        if not json.loads(r["script"]): raise HTTPException(409,"Script required")
        cur=d.execute("UPDATE jobs SET state='RENDER_QUEUED',progress=20,updated=? WHERE id=? AND state='SCRIPT_REVIEW'",(db.now(),ident))
        if not cur.rowcount: raise HTTPException(409,"Script review required")
        db.event(d,"SCRIPT_APPROVED","Admin approved current script",ident)
        return details(d,ident)

@app.post("/api/jobs/{ident}/approve")
def approve(ident:str,payload:models.Approval,_:Admin):
    with db.tx(True) as d:
        if db.POSTGRES: d.execute("SELECT id FROM jobs WHERE id=? FOR UPDATE",(ident,))
        row=get(d,ident)
        if row["state"]!="VIDEO_REVIEW" or not artifacts.verify(row["artifact"]): raise HTTPException(409,"Rendered artifact missing or invalid; revise and render again")
        cur=d.execute("UPDATE jobs SET state='APPROVED',approved=?,scheduled=?,updated=? WHERE id=? AND state='VIDEO_REVIEW' AND artifact IS NOT NULL",(db.now(),payload.scheduled,db.now(),ident))
        if not cur.rowcount: raise HTTPException(409,"Rendered video review required")
        db.event(d,"APPROVED","Admin confirmed editorial, source and rights review",ident)
        return details(d,ident)

@app.post("/api/jobs/{ident}/revise")
def revise(ident:str,_:Admin):
    with db.tx(True) as d:
        cur=d.execute("UPDATE jobs SET state='SCRIPT_REVIEW',progress=15,artifact=NULL,approved=NULL,scheduled=NULL,updated=? WHERE id=? AND state='VIDEO_REVIEW'",(db.now(),ident))
        if not cur.rowcount: raise HTTPException(409,"Video review required")
        db.event(d,"REVISION","Returned to script review",ident)
        return details(d,ident)

@app.post("/api/jobs/{ident}/cancel")
def cancel(ident:str,_:Admin):
    with db.tx(True) as d:
        cur=d.execute("UPDATE jobs SET state='CANCELLED',lease_token=NULL,lease_until=NULL,updated=? WHERE id=? AND state IN ('DRAFT_QUEUED','DRAFTING','SCRIPT_REVIEW','RENDER_QUEUED','RENDERING','VIDEO_REVIEW')",(db.now(),ident))
        if not cur.rowcount: raise HTTPException(409,"Job cannot be cancelled")
        db.event(d,"CANCELLED","Admin cancelled job",ident)
        return details(d,ident)

@app.post("/api/jobs/{ident}/retry")
def retry(ident:str,_:Admin):
    with db.tx(True) as d:
        if db.POSTGRES: d.execute("SELECT value FROM settings WHERE key='schema' FOR UPDATE")
        r=get(d,ident)
        if d.execute("SELECT COUNT(*) AS n FROM jobs WHERE state IN ('DRAFT_QUEUED','RENDER_QUEUED','DRAFTING','RENDERING')").fetchone()["n"]>=c.MAX_JOBS: raise HTTPException(429,"Queue full")
        state="SCRIPT_REVIEW" if json.loads(r["script"]) else "DRAFT_QUEUED"
        cur=d.execute("UPDATE jobs SET state=?,progress=?,error=NULL,artifact=NULL,updated=? WHERE id=? AND state IN ('FAILED','RECOVERY_REQUIRED','CANCELLED')",(state,15 if state=="SCRIPT_REVIEW" else 0,db.now(),ident))
        if not cur.rowcount: raise HTTPException(409,"Job cannot be retried")
        db.event(d,"RETRY","Admin requested retry; review required before rendering",ident)
        return details(d,ident)

ALLOWED={"landscape.mp4","vertical.mp4","subtitles.srt","script.txt","quality.json"}
def artifact(row,name):
    if name not in ALLOWED or not row["artifact"]: raise HTTPException(404,"Artifact unavailable")
    if not artifacts.verify(row["artifact"]): raise HTTPException(409,"Artifact integrity check failed")
    root=(c.DATA/"artifacts").resolve()
    path=(root/row["artifact"]/name).resolve()
    if not path.is_relative_to(root) or not path.is_file(): raise HTTPException(404,"Artifact unavailable")
    return path

@app.get("/api/jobs/{ident}/files/{name}")
def file(ident:str,name:str,_:Admin):
    with db.tx() as d: path=artifact(get(d,ident),name)
    return FileResponse(path,media_type="video/mp4" if name.endswith(".mp4") else "application/octet-stream",filename=None if name.endswith(".mp4") else name)

@app.get("/api/jobs/{ident}/export/{platform}")
def export(ident:str,platform:str,_:Admin,variant:str="auto"):
    if platform not in c.PLATFORMS: raise HTTPException(404,"Unknown platform")
    with db.tx() as d:
        row=get(d,ident)
        if row["state"]!="APPROVED": raise HTTPException(409,"Approval required before export")
        if row["scheduled"] and row["scheduled"]>db.now(): raise HTTPException(409,"Scheduled time not reached")
        if variant not in ("auto","landscape","vertical") or (platform!="youtube" and variant=="landscape"): raise HTTPException(400,"Invalid variant")
        video=("landscape.mp4" if platform=="youtube" and variant!="vertical" else "vertical.mp4")
        paths=[artifact(row,n) for n in (video,"subtitles.srt","script.txt","quality.json")]
        meta={"title":row["title"],"brief":row["brief"],"platform":platform,"sources":json.loads(row["sources"]),"publishing_prompt":json.loads(row["prompts"]).get("publishing",""),"mode":"MANUAL_EXPORT","note":"Check platform format/duration/licensing requirements; upload manually. Export is not publication."}
    tmp=NamedTemporaryFile(prefix="tenrusl-",suffix=".zip",dir=c.DATA,delete=False)
    tmp.close()
    try:
        with zipfile.ZipFile(tmp.name,"w",zipfile.ZIP_DEFLATED) as z:
            for p in paths: z.write(p,p.name)
            z.writestr("metadata.json",json.dumps(meta,ensure_ascii=False,indent=2))
            z.writestr("README.txt","Manual export only. Confirm video format, rights, caption, visibility and platform rules before uploading. Record the publication ID in the dashboard.")
        with db.tx(True) as d: db.event(d,"EXPORT",platform,ident)
        return FileResponse(tmp.name,filename=f"{platform}-{video.split(".")[0]}-{ident[:8]}.zip",media_type="application/zip",background=BackgroundTask(Path(tmp.name).unlink,missing_ok=True))
    except BaseException:
        Path(tmp.name).unlink(missing_ok=True)
        raise

@app.post("/api/jobs/{ident}/publications")
def publication(ident:str,payload:models.PublishRecord,_:Admin):
    with db.tx(True) as d:
        r=get(d,ident)
        if r["state"]!="APPROVED" or (r["scheduled"] and r["scheduled"]>db.now()): raise HTTPException(409,"Approved and due job required")
        cur=d.execute("INSERT INTO publications VALUES(?,?,?,?,?) ON CONFLICT(job_id,platform) DO NOTHING",(ident,payload.platform,"MANUALLY_RECORDED",payload.reference,db.now()))
        if not cur.rowcount: raise HTTPException(409,"Publication already recorded; verify the existing reference")
        db.event(d,"PUBLICATION_RECORDED",payload.platform,ident)
        return details(d,ident)

@app.get("/api/system")
def system(_:Admin):
    disk=shutil.disk_usage(c.DATA)
    with db.tx() as d:
        counts={r["state"]:r["n"] for r in d.execute("SELECT state,COUNT(*) AS n FROM jobs GROUP BY state").fetchall()}
        workers=[{k:v for k,v in dict(r).items() if k!="payload"}|{"online":r["updated"]>=db.now()-c.LEASE,"metrics":json.loads(r["payload"]) if r["payload"] else {}} for r in d.execute("SELECT w.*,m.payload FROM workers w LEFT JOIN worker_metrics m ON m.id=w.id ORDER BY w.updated DESC").fetchall()]
        events=[dict(r) for r in d.execute("SELECT job_id,kind,detail,created FROM events ORDER BY created DESC,id DESC LIMIT 50").fetchall()]
        pub=d.execute("SELECT COUNT(*) AS n FROM publications").fetchone()["n"]
    return {"database":"postgresql" if db.POSTGRES else "sqlite","disk":{"total":disk.total,"used":disk.used,"free":disk.free},"workers":workers,"counts":counts,"events":events,"publications":pub,"ai":{"mode":"local_ai" if c.OLLAMA_MODEL else "template","paid_api_enabled":False},"platforms":{p:"MANUAL_EXPORT" for p in c.PLATFORMS}}


@app.get("/api/monitor")
def monitoring(_:Admin):
    return monitor.registry()

@app.get("/api/logs")
def logs(_:Admin,limit:int=100,offset:int=0,level:str="all"):
    if not 1<=limit<=200 or not 0<=offset<=10000 or level not in ("all","error"): raise HTTPException(422,"Invalid log filter")
    criteria=" WHERE kind LIKE '%ERROR%' OR kind LIKE '%FAILED%' OR kind LIKE '%RECOVERY%' " if level=="error" else ""
    with db.tx() as d:
        rows=[dict(r) for r in d.execute("SELECT job_id,kind,detail,created FROM events"+criteria+" ORDER BY created DESC,id DESC LIMIT ?",(limit+offset,)).fetchall()]
    try:
        with Path("/host-logs/manager.jsonl").open("rb") as f:
            f.seek(max(0,f.seek(0,2)-65536)); data=f.read().decode(errors="replace")
        for line in data.splitlines():
            try: row=json.loads(line)
            except ValueError: continue
            if isinstance(row,dict) and (level=="all" or "ERROR" in row.get("kind","")): rows.append(row)
    except OSError: pass
    return sorted(rows,key=lambda r:r["created"],reverse=True)[offset:offset+limit]

@app.get("/api/guides")
def guides(_:Admin):
    root=Path(__file__).parent/"guides"
    return [{"path":str(p.relative_to(root)),"content":p.read_text(encoding="utf-8")} for p in sorted(root.rglob("*.md"))]

@app.get("/api/policy")
def policy(_:Admin):
    return {"mode":"LOCAL_ONLY","external_inference":False,"reason":"External gateway pricing and fallback cannot be independently guaranteed; monitoring only."}
