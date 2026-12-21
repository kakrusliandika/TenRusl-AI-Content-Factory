"""Download only reviewed public revisions, validate upstream LFS or Git blob hash."""
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
MODELS={
 "model-assistant":("Qwen/Qwen2.5-0.5B-Instruct-GGUF","6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e","assistant",[("qwen2.5-0.5b-instruct-q4_k_m.gguf",512)]),
 "model-piper":("rhasspy/piper-voices","496a42ec36e99a5b544de784a102fbbb35b9967d","piper",[("id/id_ID/news_tts/medium/id_ID-news_tts-medium.onnx",100),("id/id_ID/news_tts/medium/id_ID-news_tts-medium.onnx.json",1)]),
 "model-whisper":("Systran/faster-whisper-base","ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66","whisper",[("model.bin",200),("config.json",1),("tokenizer.json",10),("vocabulary.txt",2)]),
 "model-llama":("Qwen/Qwen2.5-1.5B-Instruct-GGUF","91cad51170dc346986eccefdc2dd33a9da36ead9","llama",[("qwen2.5-1.5b-instruct-q4_k_m.gguf",1200)])
}
def fetch(url):
    return urlopen(Request(url,headers={"User-Agent":"TenRusl-Control/1.2"}),timeout=60)
def hash_file(path,size,kind):
    h=hashlib.sha256() if kind=="sha256" else hashlib.sha1()
    if kind=="git": h.update(f"blob {size}\0".encode())
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024**2),b""): h.update(chunk)
    return h.hexdigest()
def install(key,root,log):
    repo,rev,folder,files=MODELS[key]
    root=root.resolve();target=root/folder;target.mkdir(mode=0o750,parents=True,exist_ok=True)
    if target.is_symlink(): raise RuntimeError("Model directory symlink rejected")
    if key=="model-assistant": target.chmod(0o755)
    if shutil.disk_usage(root).free<(2048+sum(limit for _,limit in files))*2**20: raise RuntimeError("Data storage gate: need 2 GiB reserve + model budget")
    for i,(remote,limit) in enumerate(files):
        parent=remote.rpartition("/")[0]
        url=f"https://huggingface.co/api/models/{repo}/tree/{rev}"+("/"+quote(parent,safe="/") if parent else "")
        with fetch(url) as response: entries=json.load(response)
        entry=next((x for x in entries if x.get("path")==remote and x.get("type")=="file"),None)
        if not entry: raise RuntimeError("Pinned model metadata missing: "+remote)
        size=entry["size"]
        lfs=entry.get("lfs")
        expected=lfs.get("oid") if lfs else entry.get("oid")
        kind="sha256" if lfs else "git"
        import re
        if not isinstance(size,int) or not 0<size<=limit*2**20 or not isinstance(expected,str) or not re.fullmatch("[a-f0-9]{"+("64" if lfs else "40")+"}",expected): raise RuntimeError("Unverified model checksum/size")
        if key=="model-assistant" and (kind!="sha256" or expected!="74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"):
            raise RuntimeError("Assistant model does not match reviewed SHA256")
        dest=target/Path(remote).name
        if dest.is_file() and not dest.is_symlink() and dest.stat().st_size==size and hash_file(dest,size,kind)==expected:
            log("Already verified: "+dest.name,int(i*90/len(files)));continue
        fd,tmp=tempfile.mkstemp(prefix=".model-",dir=target)
        try:
            with os.fdopen(fd,"wb") as f, fetch(f"https://huggingface.co/{repo}/resolve/{rev}/{quote(remote,safe='/')}") as response:
                n=0
                while chunk:=response.read(1024**2):
                    n+=len(chunk)
                    if n>size: raise RuntimeError("Model exceeds expected size")
                    f.write(chunk)
                    if n%(16*1024**2)==0: log(f"{dest.name}: {n//2**20} / {size//2**20} MiB",int((i+n/size)*90/len(files)))
                f.flush();os.fsync(f.fileno())
            if n!=size or hash_file(Path(tmp),size,kind)!=expected: raise RuntimeError("Model checksum mismatch")
            os.chmod(tmp,0o644);os.replace(tmp,dest)
            log("Verified: "+dest.name,int((i+1)*90/len(files)))
        finally: Path(tmp).unlink(missing_ok=True)
    log("Model files verified. Runtime/pipeline inference remains a separate test.",100)
