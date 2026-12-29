"""Validate a reviewed, copyable Gemini 3.8 Flash TTS prompt."""
import argparse,json,re
from pathlib import Path
MODEL="gemini-3.8-flash-tts"
TAGS={"short pause","long pause","breath","laugh","sigh","cough"}
def packet(d):
    if d.get("model",MODEL)!=MODEL:raise ValueError("Only Gemini 3.8 Flash TTS is supported by this workflow.")
    for k in ("speaker","speaker_reason","style","text"):
        if not isinstance(d.get(k),str) or not d[k].strip():raise ValueError("Required: "+k)
    tags=re.findall(r"<([^<>]+)>",d["text"])
    plain=re.sub(r"<[^<>]+>"," ",d["text"])
    if any(t not in TAGS for t in tags) or "<" in plain or ">" in plain:raise ValueError("Use documented, English inline expression tags only.")
    if not re.search(r"[\u0600-\u06ff]",plain):raise ValueError("Supply the actual Persian spoken text")
    return ("Model: Gemini 3.8 Flash TTS ("+MODEL+")\nSpeaker: "+d["speaker"]+"\nSpeaker rationale: "+d["speaker_reason"]+"\n\n=== STYLE (paste into Style) ===\n"+d["style"]+"\n\n=== TEXT (paste into spoken Text) ===\n"+d["text"]+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan",type=Path);p.add_argument("--out",type=Path);a=p.parse_args()
    out=packet(json.loads(a.plan.read_text(encoding="utf-8-sig")))
    if a.out:a.out.write_text(out,encoding="utf8")
    else:print(out)
if __name__=="__main__":main()
