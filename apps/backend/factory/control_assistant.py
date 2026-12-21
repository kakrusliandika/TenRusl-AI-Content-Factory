"""Local-only, limited, advisory LLM. Never sends raw logs, user prompts or secrets."""
import json, threading, time
import httpx
from .control_diagnostics import RULES
BASE="http://llama:8080"
LOCK=threading.Lock()
CACHE={}
def availability():
    try:
        with httpx.Client(timeout=0.6,trust_env=False,follow_redirects=False) as client:
            if client.get(BASE+"/health").status_code==200: return "LOCAL_READY"
    except httpx.HTTPError: pass
    return "RULE_BASED"
def diagnose(row, agent, service_ids):
    code=row.get("error_code","INTERRUPTED" if row.get("state")=="INTERRUPTED" else "UNKNOWN")
    if code not in RULES: code="UNKNOWN"
    title,steps=RULES[code]
    result={"mode":"RULE_BASED","code":code,"title":title,"recommendation":steps,"ai_note":"","advisory_only":True}
    # Only allow known IDs, enum-like fields and bounded integers. Never pass logs or environment.
    facts={"service":row.get("service") if row.get("service") in service_ids else "unknown",
           "action":row.get("action") if row.get("action") in ("install","start","stop","restart","check") else "unknown",
           "code":code,"root_free_mib":0,"data_free_mib":0,"memory_available_mib":0,"docker_ready":agent.get("docker_ready") is True}
    for key in ("root_free_mib","data_free_mib","memory_available_mib"):
        v=agent.get(key)
        if type(v) is int: facts[key]=max(0,min(v,10**9))
    cache_key=(row.get("id"),row.get("updated"),code)
    cached=CACHE.get(cache_key)
    if cached and time.monotonic()-cached[0]<300: return cached[1]
    if not LOCK.acquire(blocking=False): return result|{"ai_note":"AI lokal sedang digunakan; rekomendasi standar ditampilkan."}
    try:
        with httpx.Client(timeout=httpx.Timeout(20,connect=1),trust_env=False,follow_redirects=False) as client:
            response=client.post(BASE+"/v1/chat/completions",json={
                "model":"tenrusl-assistant","max_tokens":120,"temperature":0.1,
                "messages":[{"role":"system","content":"You assist server operators. Explain one likely cause in Indonesian, maximum two sentences. No shell commands, no credentials, no destructive advice. Only use provided facts; state uncertainty."},
                {"role":"user","content":json.dumps(facts,sort_keys=True)+"\nReviewed recommendation: "+steps}]})
            response.raise_for_status()
            content=response.json()["choices"][0]["message"]["content"]
            if isinstance(content,str) and content.strip():
                result.update(mode="LOCAL_AI",ai_note=content.strip()[:700])
                if len(CACHE)>=64: CACHE.clear()
                CACHE[cache_key]=(time.monotonic(),result)
    except (httpx.HTTPError,ValueError,KeyError,IndexError,TypeError): pass
    finally: LOCK.release()
    return result
