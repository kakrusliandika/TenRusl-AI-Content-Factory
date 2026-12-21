import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MIB=2**20

def existing(path):
    p=Path(path)
    while not p.exists() and p!=p.parent: p=p.parent
    return p

def capacity(info, model_dir=None, bind=False):
    root_paths=[Path("/"),ROOT,Path(info.get("DockerRootDir","/var/lib/docker"))]
    if Path("/var/lib/containerd").is_dir(): root_paths.append(Path("/var/lib/containerd"))
    data_path=existing(Path(model_dir or ROOT/"control-models"))
    # Bind and model filesystem can differ. Root estimate is conservative and
    # shared filesystems are charged once for the full cumulative budget.
    root_paths=[existing(p) for p in root_paths]
    docker_devices={p.stat().st_dev for p in root_paths}
    persistent=existing("/data/tenrusl-factory/runtime" if bind else info.get("DockerRootDir","/var/lib/docker"))
    same=bool({data_path.stat().st_dev,persistent.stat().st_dev}&docker_devices)
    return {"root_free_mib":min(shutil.disk_usage(p).free//MIB for p in root_paths),
            "data_free_mib":min(shutil.disk_usage(data_path).free,shutil.disk_usage(persistent).free)//MIB,
            "same_filesystem":same,"docker_memory_mib":int(info.get("MemTotal",0))//MIB,"docker_cpus":int(info.get("NCPU",0))}

def inspect(e):
    info=json.loads(subprocess.check_output(["docker","--context","default","info","--format","{{json .}}"],text=True,timeout=15,stderr=subprocess.DEVNULL))
    return capacity(info,e.get("FACTORY_MODELS_DIR"),e.get("FACTORY_INSTABOX_BIND")=="true")
