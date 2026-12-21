"""Operator-only private upload, with durable reservation and no ambiguous retry."""
import argparse
import os
from urllib.parse import urlparse
import httpx
from . import db, artifacts, config as c

def upload(ident,variant,access_token,client):
    if variant not in ("landscape","vertical") or not access_token: raise ValueError("Missing token or invalid variant")
    # Reserve before any remote action. Crashes leave UPLOADING for manual reconciliation.
    with db.tx(True) as d:
        if db.POSTGRES: d.execute("SELECT id FROM jobs WHERE id=? FOR UPDATE",(ident,))
        row=d.execute("SELECT * FROM jobs WHERE id=?",(ident,)).fetchone()
        if not row or row["state"]!="APPROVED" or not row["artifact"] or (row["scheduled"] and row["scheduled"]>db.now()):
            raise ValueError("Approved, due job required")
        if not artifacts.verify(row["artifact"]): raise ValueError("Artifact integrity check failed")
        root=(c.DATA/"artifacts").resolve()
        path=(root/row["artifact"]/(variant+".mp4")).resolve()
        if not path.is_relative_to(root) or not path.is_file(): raise ValueError("Missing artifact")
        cur=d.execute("INSERT INTO publications VALUES(?,?,?,?,?) ON CONFLICT(job_id,platform) DO NOTHING",(ident,"youtube","UPLOADING","",db.now()))
        if not cur.rowcount: raise ValueError("YouTube publication already reserved or recorded; reconcile manually")
        db.event(d,"YOUTUBE_UPLOAD_RESERVED","Private upload reserved",ident)
    headers={"Authorization":"Bearer "+access_token}
    try:
        size=path.stat().st_size
        response=client.post("https://www.googleapis.com/upload/youtube/v3/videos",params={"uploadType":"resumable","part":"snippet,status"},headers=headers|{"X-Upload-Content-Length":str(size),"X-Upload-Content-Type":"video/mp4"},json={"snippet":{"title":row["title"],"description":row["brief"][:4000],"categoryId":"22"},"status":{"privacyStatus":"private"}})
        response.raise_for_status()
        location=response.headers["Location"]
        parsed=urlparse(location)
        if parsed.scheme!="https" or parsed.hostname not in ("www.googleapis.com","youtube.googleapis.com") or parsed.username or parsed.password or parsed.port not in (None,443):
            raise ValueError("Unexpected upload session host")
        with path.open("rb") as f:
            response=client.put(location,headers=headers|{"Content-Type":"video/mp4","Content-Length":str(size)},content=f)
        response.raise_for_status()
        video_id=response.json()["id"]
        if not isinstance(video_id,str) or not video_id or len(video_id)>100: raise ValueError("Unexpected response ID")
        with db.tx(True) as d:
            d.execute("UPDATE publications SET state='API_PRIVATE_UPLOADED',reference=?,updated=? WHERE job_id=? AND platform='youtube' AND state='UPLOADING'",(video_id,db.now(),ident))
            db.event(d,"YOUTUBE_PRIVATE_UPLOADED","Private video ID recorded",ident)
        return video_id
    except BaseException:
        with db.tx(True) as d:
            d.execute("UPDATE publications SET state='RECOVERY_REQUIRED',updated=? WHERE job_id=? AND platform='youtube' AND state='UPLOADING'",(db.now(),ident))
            db.event(d,"YOUTUBE_RECOVERY_REQUIRED","Verify YouTube Studio; do not retry blindly",ident)
        raise RuntimeError("Upload outcome uncertain; verify YouTube Studio before any further action") from None

def main():
    p=argparse.ArgumentParser(description="Explicit approved private YouTube upload")
    p.add_argument("job_id")
    p.add_argument("--variant",choices=["landscape","vertical"],default="landscape")
    p.add_argument("--confirm-private-upload",action="store_true",required=True)
    a=p.parse_args()
    token=os.environ.get("YOUTUBE_ACCESS_TOKEN","")
    if not token: p.error("YOUTUBE_ACCESS_TOKEN must be supplied securely")
    db.init()
    with httpx.Client(timeout=httpx.Timeout(120,connect=10),follow_redirects=False,trust_env=False) as cl:
        print("Private video ID:",upload(a.job_id,a.variant,token,cl))
if __name__=="__main__": main()
