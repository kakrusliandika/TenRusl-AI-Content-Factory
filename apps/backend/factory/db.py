import contextlib
import json
import sqlite3
import time
import uuid
from . import config as c

POSTGRES = c.DATABASE.startswith(("postgresql://", "postgres://"))

class Connection:
    def __init__(self, raw):
        self.raw = raw
    def execute(self, sql, args=()):
        return self.raw.execute(sql.replace("?", "%s") if POSTGRES else sql, args)

@contextlib.contextmanager
def tx(write=False):
    if POSTGRES:
        import psycopg
        from psycopg.rows import dict_row
        raw = psycopg.connect(c.DATABASE, row_factory=dict_row, connect_timeout=5)
    else:
        raw = sqlite3.connect(c.DATA / "factory.sqlite3", timeout=15)
        raw.row_factory = sqlite3.Row
        raw.execute("PRAGMA foreign_keys=ON")
        raw.execute("PRAGMA busy_timeout=15000")
        if write:
            raw.execute("BEGIN IMMEDIATE")
    try:
        yield Connection(raw)
        raw.commit()
    except BaseException:
        raw.rollback()
        raise
    finally:
        raw.close()

def init():
    with tx(True) as d:
        if POSTGRES:
            d.execute("SELECT pg_advisory_xact_lock(127321)")
        for sql in [
            "CREATE TABLE IF NOT EXISTS service_status (id TEXT PRIMARY KEY, payload TEXT NOT NULL)",
            """CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS jobs (
             id TEXT PRIMARY KEY, title TEXT NOT NULL, brief TEXT NOT NULL, language TEXT NOT NULL,
             prompts TEXT NOT NULL, script TEXT NOT NULL, sources TEXT NOT NULL,
             state TEXT NOT NULL, progress INTEGER NOT NULL, attempt INTEGER NOT NULL,
             lease_token TEXT, lease_until BIGINT, artifact TEXT, error TEXT,
             created BIGINT NOT NULL, updated BIGINT NOT NULL, approved BIGINT,
             scheduled BIGINT, idem TEXT UNIQUE, input_hash TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, job_id TEXT,
             kind TEXT NOT NULL, detail TEXT NOT NULL, created BIGINT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS sessions (digest TEXT PRIMARY KEY, expires BIGINT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS auth_limits (key TEXT PRIMARY KEY, attempts INTEGER NOT NULL, until_at BIGINT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS workers (id TEXT PRIMARY KEY, updated BIGINT NOT NULL, state TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS worker_metrics (id TEXT PRIMARY KEY, payload TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS publications (
             job_id TEXT NOT NULL REFERENCES jobs(id), platform TEXT NOT NULL,
             state TEXT NOT NULL, reference TEXT NOT NULL, updated BIGINT NOT NULL,
             PRIMARY KEY(job_id, platform))""",
            "CREATE INDEX IF NOT EXISTS jobs_state ON jobs(state, created)",
            "CREATE INDEX IF NOT EXISTS events_created ON events(created)"
        ]:
            d.execute(sql)
        d.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO NOTHING", ("schema","1"))
        version=d.execute("SELECT value FROM settings WHERE key='schema'").fetchone()["value"]
        if version != "1":
            raise RuntimeError("Unsupported schema version; restore compatible release")

def event(d, kind, detail, job_id=None):
    d.execute("INSERT INTO events VALUES(?,?,?,?,?)", (uuid.uuid4().hex,job_id,kind,str(detail)[:1000],int(time.time())))

def decode(row):
    if not row:
        return None
    r = dict(row)
    for k in ("script","prompts","sources"):
        r[k] = json.loads(r[k])
    for k in ("lease_token","input_hash","idem"):
        r.pop(k,None)
    return r

def now():
    return int(time.time())

def jsonstr(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True)
