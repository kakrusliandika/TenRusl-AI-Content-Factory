#!/usr/bin/env python3
"""Automation CLI. Local loopback only, scoped token, no admin access."""
import argparse
import json
import os
import re
import sys
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None

def call(action, args=None, *, port=None, token=None):
    args=args or {}
    port=int(port or os.getenv("FACTORY_CLI_PORT","8000"))
    if not 1024<=port<=65535: raise ValueError("Invalid loopback port")
    headers={"Accept":"application/json"};data=None;method="GET"
    if action=="health": path="/healthz"
    elif action=="status":
        ident=args.get("job_id","")
        if not isinstance(ident,str) or not re.fullmatch(r"[a-f0-9]{32}",ident): raise ValueError("Invalid job ID")
        path="/api/automation/jobs/"+ident
    elif action=="draft":
        if args.get("confirm") is not True: raise ValueError("Explicit confirmation required")
        idem=args.get("idempotency_key","")
        if not isinstance(idem,str) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,120}",idem): raise ValueError("Valid idempotency key required")
        title=args.get("title","");brief=args.get("brief","");language=args.get("language","id")
        if not isinstance(title,str) or not 3<=len(title.strip())<=100 or not isinstance(brief,str) or not 3<=len(brief.strip())<=4000 or language not in ("id","en"): raise ValueError("Invalid draft input")
        path="/api/jobs";method="POST";headers.update({"Content-Type":"application/json","Idempotency-Key":idem})
        data=json.dumps({"title":title,"brief":brief,"language":language,"mode":"template"}).encode()
    else: raise ValueError("Unknown action")
    if action!="health":
        secret=token or os.getenv("FACTORY_AUTOMATION_TOKEN","")
        if not secret or not re.fullmatch(r"[\x21-\x7e]{1,4000}",secret): raise ValueError("Set scoped FACTORY_AUTOMATION_TOKEN privately")
        headers["Authorization"]="Bearer "+secret
    req=Request(f"http://127.0.0.1:{port}"+path,data=data,method=method,headers=headers)
    try:
        with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=15) as response:
            raw=response.read(1024*1024+1)
            if len(raw)>1024*1024: raise ValueError("Response too large")
            result=json.loads(raw)
    except HTTPError as e: raise RuntimeError("API HTTP "+str(e.code)+"; inspect dashboard before retry") from None
    except URLError: raise RuntimeError("Local connection unavailable; check SSH tunnel") from None
    if not isinstance(result,dict): raise ValueError("Unexpected API response")
    # Never return prompt, brief, token or arbitrary response data.
    keys=("status",) if action=="health" else ("id","state","progress","updated")
    return {k:result[k] for k in keys if k in result}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--port",type=int)
    sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("health")
    s=sub.add_parser("status");s.add_argument("job_id")
    d=sub.add_parser("draft");d.add_argument("--title",required=True);d.add_argument("--brief",required=True);d.add_argument("--language",choices=("id","en"),default="id");d.add_argument("--idempotency-key",required=True);d.add_argument("--confirm",action="store_true")
    a=parser.parse_args()
    try: print(json.dumps(call(a.action,vars(a),port=a.port),ensure_ascii=False,indent=2))
    except (ValueError,RuntimeError) as e: print(str(e),file=sys.stderr);return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
