import json
import math
import os
import shutil
import subprocess
import textwrap
import time
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from . import config as c

class Cancelled(Exception):
    pass

def draft(job):
    prompts=json.loads(job["prompts"])
    script=json.loads(job["script"])
    if script:
        return script
    if prompts.get("_mode")=="local_ai":
        # Explicit local-only runtime. Never sends credentials or falls back to cloud.
        import httpx
        if not c.OLLAMA_MODEL or c.OLLAMA_URL not in ("http://ollama:11434","http://127.0.0.1:11434","http://localhost:11434"):
            raise ValueError("Local AI runtime/model is not configured")
        prompt=(
          "Return JSON object with scenes (array of 3 to 8 narration strings, each <= 500 characters). "
          "Do not invent sources or facts; use only supplied brief and source titles. "
          f"Language: {job['language']}\nTitle: {job['title']}\nBrief: {job['brief']}\n"
          f"Prompts: {json.dumps(prompts,ensure_ascii=False)}\nSources: {job['sources']}")
        with httpx.Client(timeout=120,trust_env=False,follow_redirects=False) as client:
            r=client.post(c.OLLAMA_URL+"/api/generate",json={"model":c.OLLAMA_MODEL,"prompt":prompt,"format":"json","stream":False,"options":{"num_predict":1200}})
            r.raise_for_status()
        scene=json.loads(r.json()["response"])["scenes"]
        if not isinstance(scene,list) or not 1<=len(scene)<=12 or any(not isinstance(s,str) or not s.strip() or len(s)>500 for s in scene):
            raise ValueError("Invalid local AI response")
        return scene
    # Deterministic offline draft, not a claim of AI-generated research.
    chunks=textwrap.wrap(job["brief"],width=230,break_long_words=True,break_on_hyphens=False)[:10]
    return [job["title"],*chunks, "Periksa sumber dan fakta sebelum publikasi." if job["language"]=="id" else "Verify sources and facts before publishing."]

def run(args, pulse, timeout=1800):
    # stderr in a file: avoid blocking on pipe; no user-controlled shell.
    import tempfile
    with tempfile.TemporaryFile() as err:
        p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=err)
        start=time.monotonic()
        try:
            while p.poll() is None:
                if time.monotonic()-start>timeout:
                    raise TimeoutError("Media command timed out")
                pulse()
                time.sleep(0.4)
            if p.returncode:
                err.seek(0,2)
                err.seek(max(0,err.tell()-1500))
                raise RuntimeError("Media command failed: "+err.read().decode(errors="replace"))
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()

def stamp(t):
    m=round(t*1000)
    return f"{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}"

def slide(path,title,text,i,total,size):
    w,h=size
    im=Image.new("RGB",size,"#10182b")
    draw=ImageDraw.Draw(im)
    font=lambda n: ImageFont.truetype(c.FONT,n)
    pad=int(w*.08)
    draw.rectangle((pad,int(h*.12),pad+int(w*.13),int(h*.12)+5),fill="#41cfb0")
    draw.text((pad,int(h*.16)),f"{i:02} / {total:02}",font=font(max(18,w//35)),fill="#62dbbf")
    fs=max(24,w//15)
    width=w-2*pad
    while True:
        f=font(fs)
        lines=[]
        for para in text.splitlines():
            line=""
            for char in para:
                if line and draw.textlength(line+char,font=f)>width:
                    pos=line.rfind(" ")
                    if pos>0:
                        lines.append(line[:pos])
                        line=line[pos+1:]+char
                    else:
                        lines.append(line)
                        line=char
                else: line+=char
            if line: lines.append(line)
        height=len(lines)*(fs+int(fs*.30))
        if height<h*.57 or fs<=16: break
        fs-=2
    y=int(h*.24)
    for line in lines:
        draw.text((pad,y),line,font=f,fill="#edf4ff")
        y+=fs+int(fs*.30)
    draw.line((pad,h-int(h*.10),w-pad,h-int(h*.10)),fill="#34465d",width=2)
    footer=title[:40]
    draw.text((pad,h-int(h*.075)),footer,font=font(max(16,w//43)),fill="#a5b5cf")
    im.save(path)

def render(job,script,path,pulse,stage):
    path.mkdir(parents=True,exist_ok=False)
    tts=shutil.which("espeak-ng") or shutil.which("espeak")
    if c.TTS=="off": tts=None
    if c.TTS=="required" and not tts: raise RuntimeError("TTS executable unavailable")
    segments=[]
    fps=24
    stage(25,"AUDIO")
    with wave.open(str(path/"audio.wav"),"wb") as out:
        out.setparams((1,2,22050,0,"NONE","not compressed"))
        for i,txt in enumerate(script):
            duration=max(2.0,min(15.0,len(txt)/16))
            audio=path/f"speech{i}.wav"
            if tts:
                textfile=path/f"speech{i}.txt"
                textfile.write_text(txt,encoding="utf-8")
                run([tts,"-v","id" if job["language"]=="id" else "en","-s","150","-w",str(audio),"-f",str(textfile)],pulse,60)
                with wave.open(str(audio),"rb") as src:
                    if src.getparams()[:3]!=(1,2,22050):
                        raise RuntimeError("Unexpected TTS PCM format")
                    frames=src.readframes(src.getnframes())
                duration=len(frames)/44100
            else:
                frames=b"\0\0"*round(duration*22050)
            # Pad to video frame boundary (each segment at least 2 seconds).
            samples=round(max(2,math.ceil(duration*fps)/fps)*22050)
            out.writeframes(frames+b"\0\0"*max(0,samples-len(frames)//2))
            segments.append(samples/22050)
            pulse()
    t=0
    srt=[]
    for i,(txt,dur) in enumerate(zip(script,segments),1):
        srt.append(f"{i}\n{stamp(t)} --> {stamp(t+dur)}\n{txt}\n")
        t+=dur
    (path/"subtitles.srt").write_text("\n".join(srt),encoding="utf-8")
    (path/"script.txt").write_text("\n\n".join(script),encoding="utf-8")
    for orient,size,pct in [("landscape",(1280,720),45),("vertical",(720,1280),70)]:
        stage(pct,"RENDER_"+orient.upper())
        lines=[]
        for i,(txt,dur) in enumerate(zip(script,segments)):
            name=f"{orient}{i:02}.png"
            slide(path/name,job["title"],txt,i+1,len(script),size)
            lines += [f"file '{name}'",f"duration {dur:.6f}"]
            pulse()
        lines.append(f"file '{orient}{len(script)-1:02}.png'")
        manifest=path/f"{orient}.ffconcat"
        manifest.write_text("\n".join(lines)+"\n")
        target=path/f"{orient}.mp4"
        run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-f","concat","-safe","1","-i",str(manifest),"-i",str(path/"audio.wav"),"-vf","fps=24,format=yuv420p","-c:v","libx264","-preset","veryfast","-threads",str(c.FFMPEG_THREADS),"-c:a","aac","-b:a","96k","-t",f"{t:.6f}","-movflags","+faststart","-y",str(target)],pulse)
    stage(94,"QUALITY_CHECK")
    qc={}
    for orient,size in [("landscape",(1280,720)),("vertical",(720,1280))]:
        output=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path/f"{orient}.mp4")],timeout=30)
        probe=json.loads(output)
        v=next(x for x in probe["streams"] if x["codec_type"]=="video")
        a=next(x for x in probe["streams"] if x["codec_type"]=="audio")
        actual=float(probe["format"]["duration"])
        if (v["width"],v["height"])!=size or v["codec_name"]!="h264" or a["codec_name"]!="aac" or abs(actual-t)>1:
            raise RuntimeError("Media validation failed")
        qc[orient]={"width":v["width"],"height":v["height"],"duration":actual,"video":v["codec_name"],"audio":a["codec_name"]}
    qc["voice"]="espeak" if tts else "silent"
    qc["editorial_review_required"]=True
    (path/"quality.json").write_text(json.dumps(qc,indent=2))
    for pattern in ("*.png","*.ffconcat","speech*.txt","speech*.wav","audio.wav"):
        for f in path.glob(pattern): f.unlink()
    return qc
