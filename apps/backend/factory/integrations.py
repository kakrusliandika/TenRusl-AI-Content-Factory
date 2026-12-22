"""Fixed internal adapters. Never accept URLs, return credentials or execute workflow code."""
import json
import threading
from pathlib import Path
import httpx
from . import control_secrets, monitor

N8N="http://n8n:5678/api/v1/workflows"
TEMPLATES=("01-manual-draft.json","02-schedule-draft.json","03-health-check.json")
# Dockerfile bundles source templates; native tests use repo source.
HERE=Path(__file__).parent
def _resolve_workflows():
    """Resolve workflow templates in packaged and source environments."""
    packaged = HERE / "workflow_templates"

    if packaged.is_dir():
        return packaged

    for parent in HERE.parents:
        candidate = parent / "workflows" / "n8n"
        if candidate.is_dir():
            return candidate

    return packaged


WORKFLOWS = _resolve_workflows()
LOCK=threading.Lock()

def starter(name):
    if name not in TEMPLATES: raise ValueError("Unknown starter")
    return json.loads((WORKFLOWS/name).read_text())

def request_n8n(method="GET", *, params=None, payload=None):
    token=control_secrets.token("n8n")
    if not token: return "AUTH_REQUIRED",None
    try:
        with httpx.Client(timeout=httpx.Timeout(6),follow_redirects=False,trust_env=False) as client:
            with client.stream(method,N8N,params=params,json=payload,headers={"X-N8N-API-KEY":token,"Accept":"application/json"}) as r:
                if r.status_code in (401,403): return "AUTH_REQUIRED",None
                if not 200<=r.status_code<300: return "HTTP_"+str(r.status_code),None
                body=bytearray()
                for chunk in r.iter_bytes():
                    body.extend(chunk)
                    if len(body)>2*1024**2: return "RESPONSE_LIMIT",None
                return "REACHABLE",json.loads(body)
    except (httpx.HTTPError,ValueError,TypeError): return "ERROR",None

def workflow_list():
    # Bound pages + data, never return nodes, credentials, URLs or raw response.
    found=[];cursor=None
    for _ in range(5):
        params={"limit":50}
        if cursor: params["cursor"]=cursor
        state,raw=request_n8n(params=params)
        if state!="REACHABLE": return {"status":state,"workflows":[],"complete":False}
        if not isinstance(raw,dict) or not isinstance(raw.get("data"),list): return {"status":"INVALID_RESPONSE","workflows":[],"complete":False}
        for w in raw["data"]:
            if not isinstance(w,dict): continue
            found.append({"id":str(w.get("id",""))[:100],"name":str(w.get("name",""))[:160],"active":w.get("active") if isinstance(w.get("active"),bool) else None})
        cursor=raw.get("nextCursor")
        if not cursor: return {"status":"CONNECTED","workflows":found,"complete":True}
        if not isinstance(cursor,str) or len(cursor)>1000: break
    return {"status":"CONNECTED","workflows":found,"complete":False}

def import_starter(name):
    template=starter(name)
    if not LOCK.acquire(blocking=False): return {"status":"BUSY"}
    try:
        current=workflow_list()
        if current["status"]!="CONNECTED" or not current["complete"]: return {"status":"HOLD","detail":"Workflow list unavailable or incomplete; cannot avoid duplicates."}
        if any(x["name"]==template["name"] for x in current["workflows"]): return {"status":"EXISTS","detail":"Name already exists, no overwrite."}
        payload={key:template[key] for key in ("name","nodes","connections","settings")}
        state,raw=request_n8n("POST",payload=payload)
        if state!="REACHABLE": return {"status":state,"detail":"Check workflow list before retry; request might have been accepted."}
        if not isinstance(raw,dict) or not raw.get("id"): return {"status":"UNKNOWN","detail":"Check workflow list before retry."}
        return {"status":"CREATED" if raw.get("active") is False else "REVIEW_REQUIRED","id":str(raw["id"])[:100],"detail":"Verify inactive state and assign Factory credential in n8n before execution."}
    finally: LOCK.release()

def checks():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows=list(pool.map(monitor.probe,("n8n","9router","freellmapi","ollama","searxng")))
    n8n=workflow_list() if control_secrets.token("n8n") else {"status":"AUTH_REQUIRED","workflows":[],"complete":False}
    return {"probes":rows,"n8n":n8n,"starters":[{"id":n,"name":starter(n)["name"]} for n in TEMPLATES],
            "policy":"No paid fallback; health/API access does not prove workflow execution."}
