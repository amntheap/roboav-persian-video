"""Build validated review files from human/agent-reviewed cue timing and pixel masks.
Never infers approved text or timing from ASR.
"""
import argparse,json,math,sys
from pathlib import Path
import localize,narration

def parse_mask(v):
    try:x,y,w,h,start,end=map(float,v.split(","))
    except ValueError:raise argparse.ArgumentTypeError("Use x,y,width,height,start,end in SOURCE pixels/seconds")
    if w<=0 or h<=0 or x<0 or y<0 or start<0 or end<=start:raise argparse.ArgumentTypeError("Invalid mask")
    return [int(x),int(y),int(w),int(h)],start,end

def prepare(p,mode,cues_file,text_file,source_captions,masks,tracks_file=None):
    p,c=localize.project(p); a=p/"Analysis"
    cues=localize.load(cues_file)
    text=narration.clean(text_file.read_text(encoding="utf-8-sig"))
    localize.validate_cues(cues)
    transcript=a/"voice-transcript.json"
    anchors=[]
    if transcript.is_file():
        for seg in localize.load(transcript).get("segments",[]):
            anchors.extend([seg["start"],seg["end"]])
            for w in seg.get("words",[]):anchors.extend([w["start"],w["end"]])
    for q in cues:
        basis=q.get("timing_basis")
        if q.get("needs_review") is True or basis not in ("asr-reviewed","manual-listened"):
            raise ValueError("Use timing_basis=asr-reviewed after reviewing actual word/phrase anchors, or manual-listened after listening. Unresolved ASR candidates cannot be promoted.")
        if basis=="asr-reviewed" and (not anchors or any(min(abs(t-x) for x in anchors)>.065 for t in (q["start"],q["end"]))):
            raise ValueError("Cue boundary is not an observed voice ASR anchor. Do not equally interpolate earlier timestamps.")
        if basis=="manual-listened" and not q.get("timing_note"):
            raise ValueError("Manual timing needs a brief listening note.")
    if any((len(narration.clean(q["text"]).split())!=1 if mode=="word" else len(narration.clean(q["text"]).split())>6 and not q.get("title")) for q in cues):
        raise ValueError("Use one word per word bubble or short (<=6 words) spoken phrase bubbles; manually align to actual ASR timing candidates.")
    if narration.clean(" ".join(q["text"] for q in cues))!=text:raise ValueError("Cues must exactly match approved text; never use ASR spellings.")
    plan=a/"flow-plan.json"
    if plan.is_file() and narration.clean(localize.load(plan)["text"])!=text:raise ValueError("Flow plan differs. Preserve earlier draft as a versioned file and explicitly reconcile the current plan to the supplied approved text.")
    info=localize.probe(localize.ref(p,c)); v=info["video"];dur=info["duration"]
    audio=localize.probe(p/c["voice"])["duration"]
    if not cues or cues[-1]["end"]>min(dur,audio)+.03:raise ValueError("Cue exceeds voice/video duration")
    tracks=localize.load(tracks_file) if tracks_file else []
    for box,start,end in masks:
        tracks.append({"approved":True,"mask_only":True,"start":start,"end":end,"keyframes":[{"seconds":start,"box":box},{"seconds":end,"box":box}]})
    if source_captions=="present" and not tracks:raise ValueError("Foreign captions present: supply reviewed source-pixel masks/tracks")
    for t in tracks:
        if t.get("approved") is not True or not t.get("keyframes") or not 0<=t["start"]<t["end"]<=dur+.25:raise ValueError("Invalid reviewed track")
        for k in t["keyframes"]:
            x,y,w,h=k["box"]
            if not (x>=0 and y>=0 and w>=1 and h>=1 and x+w<=v["width"] and y+h<=v["height"]):raise ValueError("Mask must use source pixel coordinates inside frame")
    # Keep one layer per speech. Attach position of a mask-only caption band when no cue box given.
    if len(tracks)==1 and tracks[0].get("mask_only") and len({tuple(k["box"]) for k in tracks[0]["keyframes"]})==1:
        for q in cues:q.setdefault("box",tracks[0]["keyframes"][0]["box"])
    localize.write(a/"approved-narration.json",{"approved":True,"timing_reviewed":True,"text":text,"words" if mode=="word" else "segments":cues})
    localize.write(a/"visual-review.json",{"reviewed":True,"source_captions":source_captions,"coverage_reviewed":True})
    localize.write(a/"replacements.json",tracks)
    c["subtitle_mode"]=mode;localize.write(p/"config.json",c)
    localize.captions(p,c,mode)
    print("Validated review files and canonical caption timings; preview is ready to render.")

def main():
    q=argparse.ArgumentParser(description=__doc__);q.add_argument("project",type=Path);q.add_argument("--approved-text",required=True,type=Path);q.add_argument("--timed-cues",required=True,type=Path);q.add_argument("--mode",choices=["word","sentence"],required=True);q.add_argument("--source-captions",choices=["present","absent"],required=True);q.add_argument("--mask",action="append",type=parse_mask,default=[]);q.add_argument("--tracks",type=Path);q.add_argument("--reviewed",action="store_true",help="Confirm comparing the supplied voice to the approved wording and reviewing masks across the reference")
    a=q.parse_args()
    if not a.reviewed:q.error("Review exact voice timing and original caption coverage before running.")
    prepare(a.project,a.mode,a.timed_cues,a.approved_text,a.source_captions,a.mask,a.tracks)
if __name__=="__main__":main()
