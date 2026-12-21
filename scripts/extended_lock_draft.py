"""Convert a pip --dry-run --ignore-installed --report JSON into a review-only hashed wheel draft."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

def render(report):
    rows={}
    if not isinstance(report,dict) or not report.get("install"): raise ValueError("Empty pip report")
    for item in report["install"]:
        meta=item["metadata"];info=item["download_info"]
        rawname=meta["name"];version=meta["version"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*",rawname) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+!-]*",version):
            raise ValueError("Invalid package name/version")
        name=re.sub(r"[-_.]+","-",rawname).lower()
        src=urlsplit(info["url"])
        digest=info.get("archive_info",{}).get("hashes",{}).get("sha256","")
        if item.get("is_direct") or src.scheme!="https" or src.hostname!="files.pythonhosted.org" or src.username or src.password or not src.path.endswith(".whl") or not re.fullmatch(r"[a-f0-9]{64}",digest):
            raise ValueError("Only official PyPI hashed wheels; inspect report")
        if name in rows and rows[name]!=(version,digest): raise ValueError("Duplicate/conflicting package")
        rows[name]=(version,digest)
    return "# DRAFT: review provenance, licensing, security and target platform before activation.\n"+"".join(f"{name}=={v} --hash=sha256:{h}\n" for name,(v,h) in sorted(rows.items()))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("report",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    try:
        if a.report.stat().st_size>32*1024**2: raise ValueError("Report too large")
        value=render(json.loads(a.report.read_text()))
        with a.output.open("x") as f:f.write(value)
    except (OSError,ValueError,KeyError,TypeError) as e: raise SystemExit("Draft generation stopped: "+type(e).__name__) from None
    print("Review-only lock draft created. Do not rename to requirements.extended.lock until reviewed.")
if __name__=="__main__": main()
