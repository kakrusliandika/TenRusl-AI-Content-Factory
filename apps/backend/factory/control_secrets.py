"""Gateway monitor-only tokens stored outside logical DB backups."""
import os
from pathlib import Path
from . import config as c, maintenance
KEYS={"9router","freellmapi","n8n"}
def path(key):
    if key not in KEYS: raise ValueError("Unknown gateway")
    return c.DATA/"control-config"/(key+".token")
def token(key):
    if key not in KEYS:return None
    p=path(key)
    try:
        if p.is_symlink() or p.stat().st_size>4096:return None
        return p.read_text().strip()
    except OSError:return None
def save(key,value):
    p=path(key);p.parent.mkdir(mode=0o700,exist_ok=True)
    maintenance.atomic(p,value.encode())
