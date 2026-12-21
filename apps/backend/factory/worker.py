import logging
import os
import signal
import socket
import time
import uuid
from . import config as c, db, pipeline, telemetry, artifacts

log=logging.getLogger("worker")
STOP=False
WORKER=f"{socket.gethostname()}-{uuid.uuid4().hex[:8]}"
def stop(*_):
    global STOP
    STOP=True

def beat(d,state):
    d.execute("INSERT INTO workers VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET updated=excluded.updated,state=excluded.state",(WORKER,db.now(),state))

    d.execute("INSERT INTO worker_metrics VALUES(?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload",(WORKER,db.jsonstr(telemetry.sample())))

def claim():
    with db.tx(True) as d:
        if db.POSTGRES:
            d.execute("SELECT value FROM settings WHERE key='schema' FOR UPDATE")
        n=db.now()
        beat(d,"idle")
        d.execute("DELETE FROM workers WHERE updated<?",(n-86400,))
        d.execute("DELETE FROM worker_metrics WHERE id NOT IN (SELECT id FROM workers)")
        expired=d.execute("SELECT id FROM jobs WHERE state IN ('DRAFTING','RENDERING') AND lease_until<?",(n,)).fetchall()
        for r in expired:
            cur=d.execute("UPDATE jobs SET state='RECOVERY_REQUIRED',lease_token=NULL,lease_until=NULL,error='Worker lease expired',updated=? WHERE id=? AND state IN ('DRAFTING','RENDERING') AND lease_until<?",(n,r["id"],n))
            if cur.rowcount: db.event(d,"RECOVERY_REQUIRED","Expired worker lease",r["id"])
        row=d.execute("SELECT * FROM jobs WHERE state IN ('DRAFT_QUEUED','RENDER_QUEUED') ORDER BY created,id LIMIT 1").fetchone()
        if not row: return None
        token=uuid.uuid4().hex
        state="DRAFTING" if row["state"]=="DRAFT_QUEUED" else "RENDERING"
        cur=d.execute("UPDATE jobs SET state=?,progress=?,attempt=attempt+1,lease_token=?,lease_until=?,updated=? WHERE id=? AND state=?",(state,5 if state=="DRAFTING" else 20,token,n+c.LEASE,n,row["id"],row["state"]))
        if not cur.rowcount: return None
        beat(d,state)
        db.event(d,state,"Worker claimed job",row["id"])
        result=dict(row); result.update(state=state,lease_token=token,attempt=row["attempt"]+1)
        return result

def process(job):
    ident,token=job["id"],job["lease_token"]
    last=0.0
    def pulse(force=False):
        nonlocal last
        if STOP: raise pipeline.Cancelled("Worker stopping")
        if not force and time.monotonic()-last<2: return
        with db.tx(True) as d:
            n=db.now()
            cur=d.execute("UPDATE jobs SET lease_until=?,updated=? WHERE id=? AND lease_token=? AND lease_until>=? AND state=?",(n+c.LEASE,n,ident,token,n,job["state"]))
            if not cur.rowcount: raise pipeline.Cancelled("Lease lost or cancelled")
            beat(d,job["state"])
        last=time.monotonic()
    def stage(progress,kind):
        pulse(True)
        with db.tx(True) as d:
            cur=d.execute("UPDATE jobs SET progress=? WHERE id=? AND lease_token=? AND state=?",(progress,ident,token,job["state"]))
            if not cur.rowcount: raise pipeline.Cancelled()
            db.event(d,kind,f"Progress {progress}%",ident)
    def finish(state,progress,script=None,artifact=None,error=None):
        with db.tx(True) as d:
            cur=d.execute("UPDATE jobs SET state=?,progress=?,script=COALESCE(?,script),artifact=COALESCE(?,artifact),error=?,lease_token=NULL,lease_until=NULL,updated=? WHERE id=? AND lease_token=? AND state=? AND lease_until>=?",(state,progress,db.jsonstr(script) if script is not None else None,artifact,error,db.now(),ident,token,job["state"],db.now()))
            if cur.rowcount: db.event(d,state,error or "Stage finished",ident)
    try:
        pulse(True)
        if job["state"]=="DRAFTING":
            script=pipeline.draft(job)
            pulse(True)
            finish("SCRIPT_REVIEW",15,script=script)
        else:
            import json
            artifact=f"{ident}/{token}"
            path=c.DATA/"artifacts"/artifact
            import shutil
            if shutil.disk_usage(c.DATA).free < 256*1024*1024: raise RuntimeError("Insufficient disk space")
            pipeline.render(job,json.loads(job["script"]),path,pulse,stage)
            pulse(True)
            artifacts.manifest(path)
            finish("VIDEO_REVIEW",100,artifact=artifact)
    except pipeline.Cancelled:
        finish("RECOVERY_REQUIRED",0,error="Worker stopped; safe to retry")
    except Exception as e:
        log.exception("Job failed: %s",ident)
        finish("FAILED",0,error=f"{type(e).__name__}: {str(e)[:500]}")

def main():
    logging.basicConfig(level=logging.INFO)
    signal.signal(signal.SIGTERM,stop)
    signal.signal(signal.SIGINT,stop)
    db.init()
    while not STOP:
        try:
            job=claim()
            if job: process(job)
            else: time.sleep(2)
        except Exception:
            log.exception("Worker loop")
            time.sleep(5)
if __name__=="__main__": main()
