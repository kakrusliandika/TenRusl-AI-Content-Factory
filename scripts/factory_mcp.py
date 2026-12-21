#!/usr/bin/env python3
"""Minimal MCP stdio compatibility server (2025-11-25); no network listener."""
import json
import sys
from factory_cli import call
VERSION="2025-11-25"
TOOLS=[
 {"name":"factory_health","description":"Check local Factory health","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
 {"name":"factory_job_status","description":"Read scoped job state by exact ID","inputSchema":{"type":"object","properties":{"job_id":{"type":"string"}},"required":["job_id"],"additionalProperties":False}},
 {"name":"factory_create_draft","description":"Create one template draft only after explicit user confirmation; no render, approval or publishing","inputSchema":{"type":"object","properties":{"title":{"type":"string"},"brief":{"type":"string"},"language":{"type":"string","enum":["id","en"]},"idempotency_key":{"type":"string"},"confirm":{"type":"boolean","const":True}},"required":["title","brief","idempotency_key","confirm"],"additionalProperties":False}},
]
def error(i,code,message): return {"jsonrpc":"2.0","id":i,"error":{"code":code,"message":message}}
def handle(msg):
    if not isinstance(msg,dict) or msg.get("jsonrpc")!="2.0" or not isinstance(msg.get("method"),str): return error(None,-32600,"Invalid request")
    i=msg.get("id");method=msg["method"];params=msg.get("params",{})
    if "id" not in msg: return None
    if not isinstance(params,dict): return error(i,-32602,"Invalid params")
    if method=="initialize":
        result={"protocolVersion":VERSION,"capabilities":{"tools":{}},"serverInfo":{"name":"tenrusl-factory","version":"1.3.0"}}
    elif method=="ping": result={}
    elif method=="tools/list": result={"tools":TOOLS}
    elif method=="tools/call":
        name=params.get("name");args=params.get("arguments",{})
        actions={"factory_health":"health","factory_job_status":"status","factory_create_draft":"draft"}
        if not isinstance(name,str) or name not in actions or not isinstance(args,dict): return error(i,-32602,"Unknown tool or arguments")
        allowed=next(x["inputSchema"]["properties"] for x in TOOLS if x["name"]==name)
        if set(args)-set(allowed): return error(i,-32602,"Unexpected arguments")
        try: payload=call(actions[name],args);result={"content":[{"type":"text","text":json.dumps(payload,ensure_ascii=False)}],"isError":False}
        except (ValueError,RuntimeError): result={"content":[{"type":"text","text":"Request failed; verify local port, token, input and operation history."}],"isError":True}
    else: return error(i,-32601,"Method not found")
    return {"jsonrpc":"2.0","id":i,"result":result}

def main():
    while True:
        raw=sys.stdin.buffer.readline(150001)
        if not raw: break
        if len(raw)>150000:
            while raw and not raw.endswith(b"\n"): raw=sys.stdin.buffer.readline(150001)
            resp=error(None,-32600,"Request too large")
        else:
            try: resp=handle(json.loads(raw))
            except (ValueError,TypeError): resp=error(None,-32700,"Parse error")
        if resp is not None: print(json.dumps(resp,ensure_ascii=False),flush=True)
if __name__=="__main__": main()
