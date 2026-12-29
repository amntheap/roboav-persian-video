"""Read-only planning. Requires ffprobe and, with --voice, ffmpeg on PATH."""
import argparse, json, math, re, subprocess
from pathlib import Path

def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf8", errors="replace")

def duration(path, stream):
    result = json.loads(run("ffprobe","-v","error","-select_streams",stream,
        "-show_entries","stream=duration:format=duration","-of","json",str(path)).stdout)
    if not result.get("streams"):
        raise ValueError(f"Missing {stream} in {path}")
    value = result["streams"][0].get("duration")
    if value in (None,"N/A"):
        value = result["format"]["duration"]
    return float(value)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("reference",type=Path)
    p.add_argument("--voice",type=Path)
    p.add_argument("--text",type=Path,help="UTF-8 narration text FILE, not literal prose")
    p.add_argument("--wpm",type=float,default=128)
    p.add_argument("--reserve",type=float,help="Seconds for non-speech sections and tail")
    p.add_argument("--keep",type=float,default=.35)
    a=p.parse_args()
    length=duration(a.reference,"v:0")
    reserve=min(1.,length*.04) if a.reserve is None else a.reserve
    if not (0<=reserve<length and a.wpm>0 and a.keep>=0):
        p.error("Check reserve, keep and wpm")
    target=length-reserve
    out=dict(video_s=length,voice_target_s=target,wpm=a.wpm,word_budget=math.floor(target*a.wpm/60))
    if a.text:
        raw=a.text.read_text(encoding="utf-8-sig")
        text=re.sub(r"<[^>]*>"," ",raw)
        cue_seconds=sum({"short pause":0.25,"long pause":0.7,"breath":0.25,"laugh":0.5,"sigh":0.5,"cough":0.5}.get(t,0) for t in re.findall(r"<([^>]+)>",raw))
        count=sum(any(c.isalnum() for c in w) for w in text.split())
        out.update(words=count,estimated_s=count*60/a.wpm+cue_seconds,expression_estimate_s=cue_seconds,estimated_excess_s=max(0,count*60/a.wpm+cue_seconds-target))
    if a.voice:
        actual=duration(a.voice,"a:0")
        log=run("ffmpeg","-hide_banner","-nostats","-i",str(a.voice),"-map","0:a:0",
                "-af","silencedetect=n=-42dB:d=0.32","-f","null","-").stderr
        pauses=[float(v) for v in re.findall(r"silence_duration: ([0-9.]+)",log)]
        possible=sum(max(0,v-a.keep) for v in pauses)
        out.update(voice_s=actual,excess_s=max(0,actual-target),detected_pauses=len(pauses),
                   potential_pause_savings_s=possible,remaining_excess_s=max(0,actual-target-possible))
        if a.text:
            out["measured_wpm"]=count*60/actual
    print(json.dumps({k:round(v,3) for k,v in out.items()},indent=2))

if __name__=="__main__":
    main()
