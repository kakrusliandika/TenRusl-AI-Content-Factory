"""Shared Compose selection for CLI and restricted host agent."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SERVICES=("n8n","9router","freellmapi","ollama","searxng","llama")
def args(e):
    files=["compose.yml"]
    for enabled,name in ((e.get("FACTORY_DB")=="postgres","postgres"),(e.get("FACTORY_DEPLOYMENT")=="vps","vps")):
        if enabled: files.append("deploy/compose."+name+".yml")
    for name in SERVICES:
        if e.get("FACTORY_"+name.upper())=="true": files.append("deploy/compose."+name+".yml")
    if e.get("FACTORY_INSTABOX_BIND")=="true": files.append("deploy/compose.instabox-lite.yml")
    for name in ("compose.override.yml","compose.n8n.instabox.yml","compose.gateway.instabox.yml","compose.extended.instabox.yml","compose.searxng.instabox.yml"):
        if not (ROOT/name).is_file(): continue
        if name.startswith("compose.n8n.") and e.get("FACTORY_N8N")!="true": continue
        if name.startswith("compose.gateway.") and not all(e.get("FACTORY_"+k)=="true" for k in ("9ROUTER","FREELLMAPI")): continue
        if name.startswith("compose.searxng.") and e.get("FACTORY_SEARXNG")!="true": continue
        files.append(name)
    return ["docker","compose","--project-name","tenrusl-factory","--env-file",str(ROOT/".env"),*[v for f in files for v in ("-f",str(ROOT/f))]]
