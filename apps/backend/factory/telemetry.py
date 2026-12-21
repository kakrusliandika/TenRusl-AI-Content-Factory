"""Best-effort cgroup v2 resource samples; unavailable values are null."""
from pathlib import Path
import os
import time
ROOT=Path("/sys/fs/cgroup")
_previous=None
def read(name):
    try: return (ROOT/name).read_text().strip()
    except (OSError,ValueError): return None
def integer(name):
    v=read(name)
    return int(v) if v and v.isdigit() else None
def sample():
    global _previous
    memory=integer("memory.current")
    limit=integer("memory.max")
    usage=None
    for line in (read("cpu.stat") or "").splitlines():
        if line.startswith("usage_usec "):
            try: usage=int(line.split()[1])
            except (ValueError,IndexError): pass
    quota=None
    try:
        a,b=(read("cpu.max") or "").split()
        if a!="max" and int(b)>0: quota=int(a)/int(b)
    except (ValueError,TypeError): pass
    percent=None
    now=time.monotonic()
    if _previous and usage is not None and quota and now>_previous[0] and usage>=_previous[1]:
        percent=round(max(0,(usage-_previous[1])/1e6/(now-_previous[0])/quota*100),1)
    if usage is not None: _previous=(now,usage)
    return {"scope":"worker_cgroup_v2","memory_bytes":memory,"memory_limit_bytes":limit,"cpu_quota_cores":quota,"cpu_percent_of_quota":percent}
