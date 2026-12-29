"""Canonical reviewed narration, independent from ASR spelling."""
import json,re,math
from pathlib import Path

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def clean(text):
    return " ".join(re.sub(r"<[^<>]+>"," ",text).split())
def canonical_cues(p,mode):
    f=p/"Analysis/approved-narration.json"
    if not f.is_file():raise ValueError("Save the user's approved Persian Text and reviewed timing first; Whisper alone cannot supply captions.")
    d=read(f)
    if d.get("approved") is not True or d.get("timing_reviewed") is not True:raise ValueError("Narration and timing must be reviewed.")
    text=clean(d["text"])
    if not re.search(r"[\u0600-\u06ff]",text):raise ValueError("Expected Persian narration.")
    plan=p/"Analysis/flow-plan.json"
    if plan.is_file() and clean(read(plan)["text"])!=text:raise ValueError("Approved narration differs from the saved Flow text; reconcile explicitly.")
    key="words" if mode=="word" else "segments"
    rows=d.get(key)
    if not isinstance(rows,list) or not rows:raise ValueError("No reviewed "+key+" timing; listen and align against the supplied voice. Do not invent timing or substitute ASR text.")
    if clean(" ".join(r["text"] for r in rows))!=text:raise ValueError("Caption words do not exactly match approved Persian text.")
    end=0.
    for r in rows:
        a,b=float(r["start"]),float(r["end"])
        count=len(clean(r["text"]).split())
        if mode=="word" and count!=1:raise ValueError("Word mode requires one approved word per bubble.")
        if mode=="sentence" and count>6 and not r.get("title"):raise ValueError("Narration bubble exceeds six words; split on actual spoken timing.")
        if not (math.isfinite(a) and math.isfinite(b) and 0<=a<b and a>=end-.002):raise ValueError("Invalid reviewed timing")
        end=b
    return rows

def require_visual_review(p):
    f=p/"Analysis/visual-review.json"
    if not f.is_file():raise ValueError("Review reference captions before preview: create visual-review.json.")
    d=read(f)
    if d.get("reviewed") is not True:raise ValueError("Visual review incomplete.")
    if d.get("source_captions") not in ("present","absent"):raise ValueError("State whether source has burned-in captions.")
    if d["source_captions"]=="present":
        r=p/"Analysis/replacements.json"
        if not r.is_file() or not read(r):raise ValueError("Burned-in captions must be masked before preview.")
        if not d.get("coverage_reviewed"):raise ValueError("Review actual caption coverage, including OCR misses and animated frames.")

def draft_cues(p):
    """Create short, unapproved visual-review cues from the approved script and observed audio anchors."""
    from align_candidates import align
    d=read(p/"Analysis/approved-narration.json")
    if d.get("approved") is not True:raise ValueError("No explicitly approved narration.")
    text=clean(d["text"]);plan=p/"Analysis/flow-plan.json"
    if plan.is_file() and clean(read(plan)["text"])!=text:raise ValueError("Approved script differs from current Flow text.")
    groups=align(text,read(p/"Analysis/voice-transcript.json"))
    rows=[];cur=None
    for g in groups:
        q={k:g[k] for k in ("start","end","text")}
        if cur is not None and not cur["text"].endswith((".","!","?","\u061f")) and len((cur["text"]+" "+q["text"]).split())<=4 and q["end"]-cur["start"]<=1.65 and q["start"]-cur["end"]<=.25:
            cur["end"]=q["end"];cur["text"]+=" "+q["text"]
        else:
            if cur:rows.append(cur)
            cur=q
    if cur:rows.append(cur)
    if clean(" ".join(q["text"] for q in rows))!=text:raise ValueError("Draft mismatch")
    # Keep visual position tied to the existing reviewed source subtitle region.
    tracks=read(p/"Analysis/replacements.json") if (p/"Analysis/replacements.json").is_file() else []
    if len(tracks)==1 and tracks[0].get("mask_only") and len({tuple(k["box"]) for k in tracks[0]["keyframes"]})==1:
        for q in rows:q["box"]=tracks[0]["keyframes"][0]["box"]
    return rows
