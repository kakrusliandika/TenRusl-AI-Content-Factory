import hashlib
import hmac
import secrets
from fastapi import HTTPException, Request
from . import config as c, db

def digest(t):
    return hashlib.sha256(t.encode()).hexdigest()

def verify_password(password, expected):
    return hmac.compare_digest(digest(password), digest(expected))

def session_digest(token):
    return hmac.new(c.ADMIN_PASSWORD.encode(),token.encode(),hashlib.sha256).hexdigest()

def require_admin(request: Request):
    token = request.cookies.get("factory_session","")
    if not token or len(token)>128:
        raise HTTPException(401,"Login required")
    with db.tx() as d:
        s=d.execute("SELECT expires FROM sessions WHERE digest=?", (session_digest(token),)).fetchone()
        if not s or s["expires"]<=db.now():
            raise HTTPException(401,"Session expired")
    if request.method not in ("GET","HEAD","OPTIONS") and request.headers.get("x-factory-request")!="1":
        raise HTTPException(403,"CSRF header required")
    return "admin"

def require_submit(request: Request):
    h=request.headers.get("authorization","")
    if c.AUTOMATION_TOKEN and h.startswith("Bearer ") and verify_password(h[7:],c.AUTOMATION_TOKEN):
        return "automation"
    return require_admin(request)

def login(username,password):
    # Global limit is intentionally durable across processes; protects against spoofed proxy IPs.
    with db.tx(True) as d:
        d.execute("INSERT INTO auth_limits VALUES(?,?,?) ON CONFLICT(key) DO NOTHING",("admin",0,0))
        if db.POSTGRES:
            d.execute("SELECT key FROM auth_limits WHERE key='admin' FOR UPDATE")
        row=d.execute("SELECT * FROM auth_limits WHERE key='admin'").fetchone()
        n=db.now()
        count=row["attempts"] if row["until_at"]>n else 0
        if count>=10:
            return None,429
        if not (verify_password(username,c.ADMIN_USER) and verify_password(password,c.ADMIN_PASSWORD)):
            d.execute("UPDATE auth_limits SET attempts=?,until_at=? WHERE key='admin'",(count+1,n+300))
            return None,401
        token=secrets.token_urlsafe(32)
        d.execute("UPDATE auth_limits SET attempts=0,until_at=0 WHERE key='admin'")
        d.execute("DELETE FROM sessions WHERE expires<=?",(n,))
        d.execute("INSERT INTO sessions VALUES(?,?)",(session_digest(token),n+c.SESSION_TTL))
        db.event(d,"LOGIN","Admin signed in")
        return token,200
