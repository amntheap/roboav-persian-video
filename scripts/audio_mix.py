"""Approved separate original/authorized stems only; deterministic finite mix."""
import json, math, subprocess as sp
from pathlib import Path
def audio_plan(project,duration):
    p=Path(project).resolve();f=p/"Analysis/audio-plan.json"
    if not f.exists():return []
    data=json.loads(f.read_text(encoding="utf-8-sig"))
    if not isinstance(data,list) or len(data)>40:raise ValueError("Invalid audio plan")
    for row in data:
        if row.get("kind") not in ("music","sfx") or row.get("rights") not in ("original","authorized") or row.get("approved") is not True:raise ValueError("Every stem requires reviewed rights and approval")
        path=(p/row["path"]).resolve()
        if not path.is_relative_to(p/"Assets") or not path.is_file():raise ValueError("Stem must be a file under project Assets")
        for key in ("start","gain_db"):
            if not isinstance(row.get(key),(int,float)) or not math.isfinite(row[key]):raise ValueError("Invalid "+key)
        if not 0<=row["start"]<duration or not -60<=row["gain_db"]<=0:raise ValueError("Invalid start/gain")
    return data
def mix_args(project,voice,stems,duration):
    args=["-i",voice]
    filters=[f"[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={duration:.6f},atrim=duration={duration:.6f}[voice]"]
    labels=["[voice]"]
    for i,row in enumerate(stems,2):
        args+=["-i",Path(project)/row["path"]]; delay=round(row["start"]*1000)
        filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={row['gain_db']}dB,adelay={delay}:all=1,apad=whole_dur={duration:.6f},atrim=duration={duration:.6f}[s{i}]");labels.append(f"[s{i}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.90:latency=1,atrim=duration={duration:.6f}[mix]")
    return args+["-filter_complex",";".join(filters),"-map","0:v","-map","[mix]","-c:a","aac"]
