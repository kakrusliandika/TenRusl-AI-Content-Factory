"""Shared, read-only deployment budgeting; no secret values or side effects."""
import json
from pathlib import Path

CATALOG={x["id"]:x for x in json.loads(Path(__file__).with_name("control_catalog.json").read_text())}
GIB=1024
# Baseline allowances include unpacked images/build peaks, not registry download bytes.
PROFILES={
    "mini": {"db":"sqlite","cpus":1,"ram":2*GIB,"worker_cpu":"1","worker_ram":"1024m","threads":"1","targets":[]},
    "lite":{"db":"sqlite","cpus":1,"ram":3*GIB,"worker_cpu":"1","worker_ram":"2048m","threads":"1","targets":[]},
    "core":{"db":"postgres","cpus":2,"ram":4*GIB,"worker_cpu":"2","worker_ram":"2048m","threads":"2","targets":[]},
    "standard":{"db":"postgres","cpus":4,"ram":8*GIB,"worker_cpu":"2","worker_ram":"2048m","threads":"2","targets":["llama","n8n"]},
    "full-ai":{"db":"postgres","cpus":4,"ram":12*GIB,"worker_cpu":"2","worker_ram":"2048m","threads":"2","targets":["llama","n8n","9router","freellmapi","ollama","model-llama","tools-pack"]},
    "full-components":{"db":"postgres","cpus":4,"ram":16*GIB,"worker_cpu":"4","worker_ram":"4096m","threads":"4","targets":["llama","n8n","9router","freellmapi","searxng","ollama","model-piper","model-whisper","model-llama","tools-pack"]},
}
def normalize(value):
    name="-".join(value.lower().replace("_"," ").replace("-"," ").split())
    return {"full-komponen":"full-components","full-component":"full-components"}.get(name,name)

def plan(profile, *, capacity=None, cold=True, skip_ai=False, skip_host_agent=False, n8n=False, enabled=(), present=(), prerequisites=None, selection=None):
    profile=normalize(profile)
    if profile not in PROFILES: raise ValueError("Unknown profile")
    p=PROFILES[profile];cap=capacity or {};present=set(present);pre=prerequisites or {}
    targets=list(dict.fromkeys((p["targets"] if selection is None else list(selection))+list(enabled)+(["n8n"] if n8n else [])))
    optional_ai=selection is None and profile in ("lite","core") and not skip_ai and not skip_host_agent
    if skip_ai: targets=[x for x in targets if x not in {"llama","ollama","9router","freellmapi","model-llama"}]
    if skip_host_agent and targets: # explicitly enabled Compose services may already be installed, but provisioning needs agent
        raise ValueError("Profile with managed components requires host agent")
    rows=[]; blockers=[]
    root=6*GIB if cold else 3*GIB
    if p["db"]=="postgres": root+=1024
    data=2*GIB
    # profile minima already cover the baseline, separately sum RAM of managed services
    runtime=1024+int(p["worker_ram"][:-1])+(768 if p["db"]=="postgres" else 0)
    for key in targets:
        if key not in CATALOG: raise ValueError("Unknown target")
        item=CATALOG[key]
        if item["kind"] not in ("service","model","build"): raise ValueError("Not an install target")
        size=0 if key in present else int(item["budget_mib"])
        # Existing services still consume RAM when running.
        if item["kind"]=="service": runtime+=item["ram_mib"]
        if item["kind"]=="model": data+=size
        else: root+=size
        if key=="llama" and key not in present: data+=512
        if key=="ollama":
            # Local model size is unknown until operator selects and measures it.
            data+=int(pre.get("ollama_model_budget_mib",2048))
            if not pre.get("ollama_ready"): blockers.append({"id":key,"reason":"Reviewed image digest, local model name and model budget required; model pull/activation separate."})
        if key=="tools-pack" and not pre.get("tools_lock"): blockers.append({"id":key,"reason":"Reviewed complete hash-locked requirements.extended.lock required."})
        rows.append({"id":key,"name":item["name"],"kind":item["kind"],"budget_mib":size,"present":key in present})
    ram=max(p["ram"],runtime+1024) if targets else p["ram"]
    # Separate filesystems need both budgets; same filesystem must cover the sum.
    merged=cap.get("same_filesystem",True)
    root_required=root+data if merged else root
    data_required=data
    checks=[]
    for key,needed in (("root_free_mib",root_required),("data_free_mib",data_required),("docker_memory_mib",ram),("docker_cpus",p["cpus"])):
        actual=cap.get(key)
        checks.append({"key":key,"required":needed,"available":actual,"ok":None if actual is None else actual>=needed})
    manual=[{"id":x["id"],"name":x["name"],"reason":x["note"]} for x in CATALOG.values() if x["kind"] in ("planned","external","host","runtime")]
    optional={"root_mib":1500,"data_mib":512,"docker_memory_mib":4096} if optional_ai else None
    return {"profile":profile,"db":p["db"],"targets":rows,"blockers":blockers,"manual":manual,"checks":checks,"root_budget_mib":root,"data_budget_mib":data,"same_filesystem":merged,"ram_mib":ram,"cpus":p["cpus"],"optional_ai":optional_ai,"optional_ai_budget":optional,"capacity_ok":all(x["ok"] is True for x in checks),"complete_ready":not blockers and all(x["ok"] is True for x in checks)}
