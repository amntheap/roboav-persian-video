"""Portable Persian localization utilities. All output is new; source files are never modified."""
import argparse, bisect, hashlib, json, math, os, shutil, subprocess as sp, sys, tempfile
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/"assets/tessdata").is_dir(): os.environ.setdefault("TESSDATA_PREFIX",str(ROOT/"assets/tessdata"))
def run(*args):
    return sp.run([str(x) for x in args],check=True,capture_output=True,text=True,encoding="utf-8",errors="replace")
def load(p): return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf8")
def probe(file):
    d=json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",file).stdout)
    v=next((x for x in d["streams"] if x["codec_type"]=="video"),None)
    a=next((x for x in d["streams"] if x["codec_type"]=="audio"),None)
    container=float(d["format"]["duration"])
    chosen=(v or a or {}).get("duration")
    return {"duration":float(chosen) if chosen not in (None,"N/A") else container,"container_duration":container,"video":v,"audio":a}
def validate_config(c):
    for k in ("reference","voice","font"):
        if not isinstance(c.get(k),str) or not c[k] or Path(c[k]).is_absolute() or ".." in Path(c[k]).parts:
            raise ValueError(f"{k} must be a non-empty path relative to project")
    if c.get("logo_path") is not None and (not isinstance(c["logo_path"],str) or Path(c["logo_path"]).is_absolute() or ".." in Path(c["logo_path"]).parts):
        raise ValueError("logo_path must be relative")
    for k in ("bubble_opacity","logo_opacity"):
        if not isinstance(c.get(k),(float,int)) or not 0<=c[k]<=1:raise ValueError(f"Invalid {k}")
    for k in ("subtitle_size","preview_long_edge","preview_fps"):
        if not isinstance(c.get(k),(int,float)) or not math.isfinite(c[k]) or c[k]<=0:raise ValueError(f"Invalid {k}")
    if c.get("device") not in ("auto","cpu","cuda","mps"):raise ValueError("Invalid device")
    if c.get("tts_model","gemini-3.8-flash-tts")!="gemini-3.8-flash-tts":raise ValueError("Only Gemini 3.8 Flash TTS in this workflow")
    if c.get("whisper_model") not in ("tiny","base","small","medium","large-v3","turbo"):raise ValueError("Use a supported multilingual Whisper model")
    if c.get("ocr_engine")!="tesseract":raise ValueError("Only Tesseract is implemented")
    if c.get("output_format")!="mp4":raise ValueError("Only MP4 is implemented")
    if not isinstance(c.get("approval_required"),bool):raise ValueError("Invalid approval_required")
    if c.get("subtitle_mode") not in ("word","sentence"):raise ValueError("Invalid subtitle_mode")
    if c.get("final_resolution")!="auto" and (not isinstance(c.get("final_resolution"),list) or len(c["final_resolution"])!=2 or any(not isinstance(x,int) or x<=0 or x%2 for x in c["final_resolution"])):
        raise ValueError("Final resolution must be auto or [even width, even height]")
    if c.get("final_fps")!="auto" and (not isinstance(c.get("final_fps"),(int,float)) or not math.isfinite(c["final_fps"]) or c["final_fps"]<=0): raise ValueError("Invalid final_fps")
def project(p):
    p=Path(p).resolve()
    c=load(p/"config.json");validate_config(c)
    return p,c
def ref(p,c):
    x=p/c["reference"]
    if not x.is_file(): raise ValueError(f"Missing input: {x}")
    return x
def init(p,reference=None):
    p=Path(p).resolve()
    for x in ("Reference","Raw","Assets","Analysis","Working","Out/Preview","Out/Final"):
        (p/x).mkdir(parents=True,exist_ok=True)
    if not (p/"config.json").exists(): shutil.copyfile(ROOT/"config.example.json",p/"config.json")
    # Copy an existing local font into new project assets only, without installation.
    f=p/"Assets/Vazirmatn.ttf"
    if not f.exists():
        import sys
        sys.path.insert(0,str(ROOT))
        from doctor import existing_font
        found=existing_font()
        if found:shutil.copyfile(found,f)
    if reference is not None:
        source=Path(reference).resolve(strict=True)
        if not source.is_file():raise ValueError("Reference must be a video file.")
        target=p/"Reference"/source.name
        if target.exists() and hash_file(target)!=hash_file(source):raise ValueError("Reference already exists with different bytes.")
        if not target.exists():shutil.copy2(source,target)
        cfg=load(p/"config.json")
        cfg["reference"]=target.relative_to(p).as_posix()
        write(p/"config.json",cfg)
def analyze(p,c,interval):
    if interval<=0: raise ValueError("Interval must be positive")
    src=ref(p,c); info=probe(src); v=info["video"]
    if not v: raise ValueError("No video stream")
    write(p/"Analysis/probe.json",info)
    frames=p/"Analysis/frames"; frames.mkdir(exist_ok=True)
    # Scene detection plus separate periodic sampling; no overwrite of raw files.
    import re
    log=run("ffmpeg","-hide_banner","-i",src,"-vf","select='gt(scene,0.30)',showinfo","-an","-f","null","-").stderr
    cuts=[float(x) for x in re.findall(r"pts_time:([0-9.]+)",log)]
    write(p/"Analysis/scenes.json",{"threshold":.3,"cuts_seconds":cuts})
    times=sorted(set([0]+[round(x*interval,3) for x in range(math.ceil(info["duration"]/interval))]+cuts))
    for n,t in enumerate(times):
        dest=frames/f"frame-{n:05d}.jpg"
        run("ffmpeg","-v","error","-y","-ss",t,"-i",src,"-frames:v","1","-vf","scale=640:-2",dest)
    write(p/"Analysis/frames.json",[{"seconds":t,"filename":f"frame-{n:05d}.jpg"} for n,t in enumerate(times)])
    style=p/"Analysis/STYLE.md"
    if not style.exists():
        style.write_text(f"# Reference style review\n\nDuration: {info['duration']:.3f}s; {v['width']}x{v['height']}; rate {v['avg_frame_rate']}.\n\nCuts: {cuts}.\n\nReview sampled frames and the source. Record palette, typography, cut/transition, camera movement, high-motion areas, text placement, audio/narrative and rights; do not infer unheard speech.\n",encoding="utf8")
def transcribe(p,c,voice=False):
    import whisper
    import torch
    device=c["device"]
    if device=="auto": device="cuda" if torch.cuda.is_available() else "cpu"
    src=p/c["voice"] if voice else ref(p,c)
    if not src.is_file(): raise ValueError("Missing voice input")
    model_name=c["whisper_model"]
    cached=Path.home()/".cache/whisper"/(model_name+".pt")
    if not cached.exists():raise ValueError("Whisper model not cached. Review download and run installer explicitly; no automatic download.")
    # Whisper normally re-downloads a corrupted named cache entry. Validate the
    # release-published checksum first, so regular transcription never requests it.
    expected=whisper._MODELS[model_name].split("/")[-2]
    if hash_file(cached)!=expected:
        raise ValueError("Cached Whisper model checksum does not match the official release. Review an explicit repair/download; no automatic download.")
    model=whisper.load_model(model_name,device=device,download_root=str(cached.parent))
    lang="fa" if voice else (None if c["source_language"]=="auto" else c["source_language"])
    data=model.transcribe(str(src),language=lang,word_timestamps=True,fp16=device=="cuda")
    write(p/"Analysis"/("voice-transcript.json" if voice else "transcript.json"),data)
def captions(p,c,mode):
    from narration import canonical_cues
    rows=canonical_cues(p,mode)
    validate_cues(rows)
    write(p/"Analysis/captions.json",rows)
    def stamp(t):
        ms=round(t*1000); h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    (p/"Analysis/captions.srt").write_text("\n\n".join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}" for i,r in enumerate(rows,1)),encoding="utf8")
def validate_cues(rows):
    end=0.
    for r in rows:
        a,b=float(r["start"]),float(r["end"])
        if not (math.isfinite(a) and math.isfinite(b) and 0<=a<b and a>=end-0.002 and isinstance(r["text"],str) and r["text"].strip()):
            raise ValueError("Invalid/overlapping caption")
        end=b
def ocr(p,c,interval):
    from PIL import Image
    from io import BytesIO
    from visual import ocr_frame,tracks
    if interval<=0:raise ValueError("Interval must be positive")
    src=ref(p,c);info=probe(src);v=info["video"];rows=[]
    scenes_file=p/"Analysis/scenes.json"
    cuts=load(scenes_file)["cuts_seconds"] if scenes_file.exists() else []
    source_fps=float(Fraction(v["avg_frame_rate"]))
    times=sorted(set([n*interval for n in range(math.ceil(info["duration"]/interval))]+[max(0,t-1/source_fps) for t in cuts+[info["duration"]]]+cuts))
    for t in times:
        data=sp.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(src),"-frames:v","1","-c:v","png","-f","image2pipe","-"])
        if not data:continue
        img=Image.open(BytesIO(data)).convert("RGB")
        rows.append({"seconds":t,"lines":ocr_frame(img,c["ocr_languages"],c["ocr_confidence"])})
    write(p/"Analysis/ocr.json",rows)
    proposed=tracks(rows,interval,(v["width"],v["height"]),cuts)
    for x in proposed:x["end"]=min(info["duration"],x["end"])
    write(p/"Analysis/caption-track-candidates.json",proposed)
def approved_boxes(p):
    f=p/"Analysis/replacements.json"
    if not f.exists(): return []
    rows=load(f)
    for r in rows:
        if not r.get("approved") or not r.get("keyframes"): raise ValueError("Replacement requires explicit approval and keyframes")
        if not (0<=r["start"]<r["end"]): raise ValueError("Invalid replacement interval")
        ts=[q["seconds"] for q in r["keyframes"]]
        if ts!=sorted(set(ts)): raise ValueError("Keyframes must be sorted and unique")
    return rows
def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def signature(p,c):
    paths=[p/"config.json",ref(p,c)]
    for name in (c["voice"],c.get("logo_path"),c.get("font"),"Analysis/captions.json","Analysis/approved-narration.json","Analysis/flow-plan.json","Analysis/visual-review.json","Analysis/replacements.json","Analysis/audio-plan.json"):
        if name and (p/name).is_file(): paths.append(p/name)
    from audio_mix import audio_plan
    paths.extend(p/r["path"] for r in audio_plan(p,probe(ref(p,c))["duration"]))
    result={str(x.relative_to(p)):hash_file(x) for x in paths}
    fallback=ROOT/"assets/fonts/Vazirmatn.ttf"
    if fallback.is_file():result["installed_font"]=hash_file(fallback)
    return result
def approve(p,c,review=True):
    preview=p/"Out/Preview/preview.mp4"
    manifest=p/"Working/preview-manifest.json"
    if not preview.is_file() or not manifest.is_file(): raise ValueError("Render preview first")
    m=load(manifest)
    if m.get("draft_alignment"):raise ValueError("Draft preview cannot be approved for final; review actual audio cues with prepare_preview.py then render a new preview.")
    if m["inputs"]!=signature(p,c) or m["preview_sha256"]!=hash_file(preview):raise ValueError("Preview inputs changed")
    write(p/"Working/approval.json",load(manifest))
def render(p,c,final=False,silent=False,draft=False):
    from PIL import Image
    from visual import position,draw_bubble,blur_box
    from audio_mix import audio_plan,mix_args
    if final and c["approval_required"]:
        a=load(p/"Working/approval.json")
        if a.get("draft_alignment"):raise ValueError("Draft alignment requires reviewed cues and a new preview before final.")
        if a["inputs"]!=signature(p,c) or a.get("silent")!=silent or a["preview_sha256"]!=hash_file(p/"Out/Preview/preview.mp4"):raise ValueError("Approval stale; review fresh preview")
    src=ref(p,c);info=probe(src); v=info["video"]
    voice=p/c["voice"]; has_voice=voice.is_file() and not silent
    if not silent and not has_voice:raise ValueError("Missing voice input; use --silent only when visual-only output is intended.")
    fps=float(Fraction(v["avg_frame_rate"])); w,h=v["width"],v["height"]
    if fps<=0:raise ValueError("Invalid input fps; normalize VFR video manually")
    if final:
        ow,oh=w,h; ofps=fps
    else:
        scale=min(1,c["preview_long_edge"]/max(w,h));ow,oh=max(2,round(w*scale/2)*2),max(2,round(h*scale/2)*2)
        ofps=fps  # Lower resolution for preview, never hide motion with low frame rate.
    if c["final_resolution"]!="auto" and final:ow,oh=map(int,c["final_resolution"])
    if c["final_fps"]!="auto" and final:ofps=float(c["final_fps"])
    if not (ow%2==oh%2==0 and ofps>0): raise ValueError("Resolution must be even and FPS positive")
    if has_voice and probe(voice)["duration"]>info["duration"]+.02:raise ValueError("Voice exceeds video duration. Shorten pauses or regenerate; no truncation.")
    captions_file=p/"Analysis/captions.json"; cues=load(captions_file) if captions_file.exists() else []
    if has_voice:
        from narration import canonical_cues, require_visual_review, draft_cues
        require_visual_review(p)
        if not final:
            try:
                expected=canonical_cues(p,c["subtitle_mode"])
                if cues!=expected:raise ValueError("Stale cues")
            except ValueError:
                # A draft can be useful for the user's review, never for final approval.
                draft=True
            if draft:
                cues=draft_cues(p)
                write(p/"Analysis/draft-captions.json",cues)
                print("DRAFT: exact approved wording and ASR boundaries, timing needs listening review; not eligible for final.")
        else:
            expected=canonical_cues(p,c["subtitle_mode"])
            if cues!=expected:raise ValueError("Captions must come from approved reviewed wording.")
    validate_cues(cues);starts=[q["start"] for q in cues]
    boxes=approved_boxes(p)
    fontfile=p/c["font"]
    if not fontfile.is_file():
        fallback=ROOT/"assets/fonts/Vazirmatn.ttf"
        if fallback.is_file():fontfile=fallback
    if (cues or boxes) and not fontfile.is_file():raise ValueError("Supply Vazirmatn font in config or install assets/fonts/Vazirmatn.ttf")
    logo=p/c["logo_path"] if c.get("logo_path") else None
    mark=Image.open(logo).convert("RGBA") if logo and logo.is_file() else None
    out=p/("Out/Final/final.mp4" if final else "Out/Preview/preview.mp4")
    temp=p/"Working/render-video.mp4"
    if src.resolve() in (out.resolve(),temp.resolve()) or voice.resolve() in (out.resolve(),temp.resolve()):raise ValueError("Output overlaps raw input")
    n=0
    decoder=sp.Popen(["ffmpeg","-v","error","-i",str(src),"-vf",f"fps={ofps}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE)
    encoder=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{ow}x{oh}","-r",str(ofps),"-i","-","-c:v","libx264","-preset","fast","-crf","16" if final else "26","-pix_fmt","yuv420p",str(temp)],stdin=sp.PIPE)
    try:
        while n/ofps<info["duration"]-0.5/ofps:
            t=n/ofps
            frame=decoder.stdout.read(w*h*3)
            if not frame:break
            if len(frame)!=w*h*3:raise ValueError("Partial decoded frame")
            img=Image.frombytes("RGB",(w,h),frame)
            active=[r for r in boxes if r["start"]<=t<r["end"]]
            for r in active:img=blur_box(img,position(r,t))
            img=img.resize((ow,oh),Image.Resampling.LANCZOS)
            fpx=max(14,round(c["subtitle_size"]*oh/1080))
            for r in active:
                if r.get("mask_only"):continue
                x,y,bw,bh=position(r,t);img=draw_bubble(img,r["text"],((x+bw/2)*ow/w,(y+bh/2)*oh/h),fontfile,fpx,c,min_width=(bw+max(16,bh*.65))*ow/w)
            j=bisect.bisect_right(starts,t)-1
            if j>=0 and t<cues[j]["end"]:
                u=cues[j];center=(ow/2,oh*.75)
                if any(not r.get("mask_only") for r in active): center=(ow/2,oh*.64)
                if u.get("box"):
                    x,y,bw,bh=u["box"];center=((x+bw/2)*ow/w,(y+bh/2)*oh/h)
                img=draw_bubble(img,u["text"],center,fontfile,fpx,c)
            if mark:
                mw=max(12,round(ow*.10));mh=max(1,round(mw*mark.height/mark.width))
                m=mark.resize((mw,mh));factor=min(1,t/.5,(info["duration"]-t)/.5)*c["logo_opacity"]
                m.putalpha(m.getchannel("A").point(lambda x:round(x*factor)))
                img.paste(m,(round(ow*.07) if int(t/8)%2==0 else round(ow*.93)-mw,round(oh*.09)),m)
            encoder.stdin.write(img.tobytes());n+=1
    finally:
        decoder.stdout.close();decoder.wait();encoder.stdin.close();code=encoder.wait()
    if code!=0 or n==0:raise ValueError("Video encoding failed")
    args=["ffmpeg","-v","error","-y","-i",temp]
    if has_voice:
        actual_video=n/ofps
        if probe(voice)["duration"]>actual_video+.001:raise ValueError("Voice exceeds rendered video; shorten or regenerate rather than clipping.")
        args += mix_args(p,voice,audio_plan(p,actual_video),actual_video)
    else: args += ["-map","0:v","-an"]
    staged=p/"Working"/("final-candidate.mp4" if final else "preview-candidate.mp4")
    args += ["-c:v","copy","-movflags","+faststart",staged]
    run(*args); validate(staged,info["duration"],ofps)
    if out.exists():
        prior=out.with_name(out.stem+"-"+hash_file(out)[:12]+out.suffix)
        if not prior.exists():shutil.copy2(out,prior)
    staged.replace(out)
    if not final:write(p/"Working/preview-manifest.json",{"inputs":signature(p,c),"preview_sha256":hash_file(out),"silent":silent,"draft_alignment":draft})
def validate(out,expected=None,fps=None):
    info=probe(out)
    if not info["video"]:raise ValueError("No video")
    if expected is not None and abs(info["duration"]-expected)>max(.1,2/fps):raise ValueError("Unexpected output length")
    run("ffmpeg","-v","error","-xerror","-i",out,"-f","null","-")
    print("Validated:",out,info["duration"])
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["init","analyze","transcribe","voice-transcribe","captions","ocr","preview","approve","final","validate"])
    parser.add_argument("project",type=Path);parser.add_argument("--interval",type=float,default=2)
    parser.add_argument("--mode",choices=["word","sentence"])
    parser.add_argument("--reference",type=Path,help="Input video for init; copies without replacing existing source")
    parser.add_argument("--silent",action="store_true",help="Render visual-only demonstration")
    a=parser.parse_args()
    if a.command=="init":init(a.project,a.reference);return
    p,c=project(a.project)
    if a.command=="analyze":analyze(p,c,a.interval)
    elif a.command in ("transcribe","voice-transcribe"):transcribe(p,c,a.command=="voice-transcribe")
    elif a.command=="captions":captions(p,c,a.mode or c["subtitle_mode"])
    elif a.command=="ocr":ocr(p,c,a.interval)
    elif a.command=="preview":render(p,c,silent=a.silent)
    elif a.command=="approve":approve(p,c)
    elif a.command=="final":render(p,c,final=True,silent=a.silent)
    else:
        candidate=p/"Out/Final/final.mp4"
        if not candidate.is_file():candidate=p/"Out/Preview/preview.mp4"
        validate(candidate)
if __name__=="__main__":main()
