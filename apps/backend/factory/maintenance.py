"""Scoped, transactional database backups. Never execute SQL from user input."""
import hashlib
import json
import os
import re
import shutil
import sqlite3
import time
import uuid
from pathlib import Path
from . import config as c, db, artifacts

TABLES = ("jobs", "events", "publications")
ACTIVE = ("DRAFT_QUEUED","DRAFTING","RENDER_QUEUED","RENDERING")
MAX_BYTES = 32 * 1024**2
RESERVE = 512 * 1024**2
ID = re.compile(r"\d{8}T\d{6}Z-[a-f0-9]{8}\Z")
def root():
    p = c.DATA / "control-backups"
    p.mkdir(mode=0o700,exist_ok=True)
    return p

def encode(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()

def atomic(path, data):
    temp = path.with_name("." + uuid.uuid4().hex)
    try:
        with os.fdopen(os.open(temp,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(temp,path)
    finally: temp.unlink(missing_ok=True)

def ensure_sqlite():
    if db.POSTGRES: raise ValueError("Panel backup/restore tersedia untuk SQLite; gunakan pg_dump untuk PostgreSQL.")

def backup(reason="manual"):
    ensure_sqlite()
    if shutil.disk_usage(c.DATA).free < RESERVE + 3*MAX_BYTES:
        raise ValueError("Storage tidak cukup untuk backup dan cadangan 512 MiB.")
    ident=time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())+"-"+uuid.uuid4().hex[:8]
    # Acquire write reservation for a consistent point-in-time snapshot.
    with db.tx(True) as d:
        tables={t:[dict(x) for x in d.execute("SELECT * FROM "+t).fetchall()] for t in TABLES}
        ddl={t:d.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?",(t,)).fetchone()["sql"] for t in TABLES}
    snap={"schema":1,"created":db.now(),"tables":tables}
    data=encode(snap)
    if len(data)>MAX_BYTES: raise ValueError("Database melebihi batas snapshot 32 MiB.")
    # SQL logical dump of the same data, portable to a separate SQLite database.
    with sqlite3.connect(":memory:") as conn:
        for t in TABLES:
            conn.execute(ddl[t])
            for row in tables[t]:
                keys=list(row); conn.execute("INSERT INTO "+t+" ("+",".join(keys)+") VALUES ("+",".join("?" for _ in keys)+")",tuple(row[k] for k in keys))
        sql=("\n".join(conn.iterdump())+"\n").encode()
    if len(sql)>MAX_BYTES: raise ValueError("SQL melebihi batas snapshot 32 MiB.")
    p=root()/ident; p.mkdir(mode=0o700)
    try:
        atomic(p/"database.json",data); atomic(p/"database.sql",sql)
        meta={"id":ident,"created":snap["created"],"reason":reason,"files":{fmt:{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()} for fmt,raw in (("json",data),("sql",sql))}}
        atomic(p/"manifest.json",encode(meta))
    except BaseException:
        shutil.rmtree(p); raise
    with db.tx(True) as d: db.event(d,"BACKUP_SUCCESS",ident+" "+reason)
    return meta

def list_backups():
    result=[]
    for p in sorted(root().iterdir(),reverse=True):
        if not ID.fullmatch(p.name) or p.is_symlink() or not p.is_dir(): continue
        try:
            m=json.loads((p/"manifest.json").read_text())
            if m["id"]==p.name: result.append(m)
        except (ValueError,OSError,KeyError): continue
    return result

def checked(ident,fmt):
    if not ID.fullmatch(ident) or fmt not in ("sql","json"): raise ValueError("Backup/format tidak valid.")
    p=root()/ident
    if p.is_symlink() or not p.is_dir(): raise ValueError("Backup tidak ditemukan.")
    meta=json.loads((p/"manifest.json").read_text())
    path=p/("database."+fmt)
    if path.is_symlink() or path.stat().st_size>MAX_BYTES: raise ValueError("Backup tidak valid.")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=meta["files"][fmt]["sha256"]: raise ValueError("Checksum backup tidak cocok.")
    return path

def restore(ident,fmt):
    ensure_sqlite()
    checked(ident,fmt)
    # SQL and JSON are equivalent siblings. Restore canonical data, never executes uploaded SQL.
    snap=json.loads(checked(ident,"json").read_bytes())
    if snap.get("schema")!=1 or set(snap.get("tables",{}))!=set(TABLES): raise ValueError("Schema backup tidak kompatibel.")
    with db.tx() as d:
        if d.execute("SELECT 1 FROM jobs WHERE state IN (?,?,?,?) LIMIT 1",ACTIVE).fetchone() or d.execute("SELECT 1 FROM publications WHERE state='UPLOADING' LIMIT 1").fetchone(): raise ValueError("Tunggu antrean dan upload selesai.")
    protection=backup("pre-restore")
    with db.tx(True) as d:
        if d.execute("SELECT 1 FROM jobs WHERE state IN (?,?,?,?) LIMIT 1",ACTIVE).fetchone() or d.execute("SELECT 1 FROM publications WHERE state='UPLOADING' LIMIT 1").fetchone(): raise ValueError("Antrean berubah; restore dibatalkan.")
        for t in reversed(TABLES): d.execute("DELETE FROM "+t)
        for t in TABLES:
            columns=[x["name"] for x in d.execute("PRAGMA table_info("+t+")").fetchall()]
            for incoming in snap["tables"][t]:
                row=dict(incoming)
                if set(row)!=set(columns): raise ValueError("Kolom backup tidak kompatibel.")
                if t=="jobs":
                    if row["state"] in ACTIVE or (row["artifact"] and not artifacts.verify(row["artifact"])):
                        row.update(state="RECOVERY_REQUIRED",lease_token=None,lease_until=None,artifact=None,approved=None,scheduled=None,error="Restore: perlu review/recovery",progress=0)
                if t=="publications" and row["state"]=="UPLOADING": row["state"]="RECOVERY_REQUIRED"
                d.execute("INSERT INTO "+t+" ("+",".join(columns)+") VALUES ("+",".join("?" for _ in columns)+")",tuple(row[k] for k in columns))
        db.event(d,"RESTORE_SUCCESS",ident+"; pre-restore "+protection["id"])
    return protection["id"]

def automatic():
    if db.POSTGRES: return
    with db.tx() as d:
        row=d.execute("SELECT value FROM settings WHERE key='backup_interval_hours'").fetchone()
    hours=int(row["value"]) if row else 24
    if not hours: return
    previous=[x for x in list_backups() if x["reason"]=="automatic"]
    if previous and db.now()-previous[0]["created"]<hours*3600: return
    backup("automatic")
    for old in [x for x in list_backups() if x["reason"]=="automatic"][7:]:
        shutil.rmtree(root()/old["id"])
