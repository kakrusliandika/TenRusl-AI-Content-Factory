"""Artifact validation and conservative, operator-triggered garbage collection."""
import hashlib, json, shutil, time
from pathlib import Path
from . import config as c, db
FILES=("landscape.mp4","vertical.mp4","subtitles.srt","script.txt","quality.json")
def digest(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def manifest(path):
    (path/"manifest.json").write_text(json.dumps({name:digest(path/name) for name in FILES},sort_keys=True))
def verify(relative):
    if not relative: return False
    root=(c.DATA/"artifacts").resolve()
    path=(root/relative).resolve()
    if not path.is_relative_to(root): return False
    try:
        expected=json.loads((path/"manifest.json").read_text())
        return set(expected)==set(FILES) and all((path/n).is_file() and not (path/n).is_symlink() and digest(path/n)==expected[n] for n in FILES)
    except (OSError,ValueError,TypeError): return False
def sweep(apply=False,min_age=86400):
    """Run with API and workers stopped; dry-run by default."""
    root=c.DATA/"artifacts"
    with db.tx() as d:
        refs={r["artifact"] for r in d.execute("SELECT artifact FROM jobs WHERE artifact IS NOT NULL").fetchall()}
        active={r["id"] for r in d.execute("SELECT id FROM jobs WHERE state IN ('RENDERING','DRAFTING')").fetchall()}
    candidates=[]
    if root.is_dir():
        for job in root.iterdir():
            if job.is_symlink() or not job.is_dir() or job.name in active: continue
            for path in job.iterdir():
                if path.is_symlink() or not path.is_dir(): continue
                rel=str(path.relative_to(root))
                if rel in refs or time.time()-path.stat().st_mtime<min_age: continue
                candidates.append(rel)
                if apply: shutil.rmtree(path)
    return candidates
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--apply",action="store_true");p.add_argument("--services-stopped",action="store_true");a=p.parse_args()
    if a.apply and not a.services_stopped: p.error("Stop API and workers before cleanup")
    db.init(); print(json.dumps(sweep(a.apply)))
