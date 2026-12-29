"""ASR-assisted monotonic alignment candidates for exact approved Persian wording.
Output is NOT approved or reviewed. Low-confidence groups need listening/manual repair.
"""
import argparse,json,re,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
from narration import clean

def norm(s):
    s=unicodedata.normalize("NFKC",s).translate(str.maketrans({"\u064a":"\u06cc","\u0643":"\u06a9","\u0622":"\u0627"}))
    return "".join(c for c in s if c.isalnum() and not unicodedata.combining(c))

def align(text,asr):
    tokens=clean(text).split()
    words=[w for s in asr["segments"] for w in s.get("words",[]) if norm(w["word"]) and w["end"]>w["start"]]
    if not tokens or not words:raise ValueError("Approved tokens or ASR word timing unavailable")
    n,m=len(tokens),len(words)
    if n*m>250000:raise ValueError("Align long narration in reviewed sections")
    # Dynamic monotonic grouping; every boundary is from real ASR.
    inf=1e9; dp=[[inf]*(m+1) for _ in range(n+1)]; back={};dp[0][0]=0
    for i in range(n):
        for j in range(m):
            if dp[i][j]>=inf:continue
            for a in range(1,min(3,n-i)+1):
                for b in range(1,min(4,m-j)+1):
                    left=norm(" ".join(tokens[i:i+a]));right=norm(" ".join(w["word"] for w in words[j:j+b]))
                    score=SequenceMatcher(None,left,right).ratio()
                    cost=(1-score)*max(a,b)+.07*(a+b-2)+.04*abs(a-b)
                    if dp[i][j]+cost<dp[i+a][j+b]:
                        dp[i+a][j+b]=dp[i][j]+cost;back[i+a,j+b]=(i,j,score)
    if (n,m) not in back:raise ValueError("Cannot map approved words to ASR anchors; manually review")
    groups=[];i,j=n,m
    while i or j:
        a,b,score=back[i,j]
        groups.append({"start":round(words[b]["start"],3),"end":round(words[j-1]["end"],3),"text":" ".join(tokens[a:i]),"asr_text":" ".join(w["word"].strip() for w in words[b:j]),"similarity":round(score,3),"needs_review":score<.72,"timing_basis":"ASR word anchor candidate"})
        i,j=a,b
    groups.reverse()
    # Do not silently fix overlapping ASR time; flag for review.
    end=0
    for g in groups:
        if g["start"]<end-.002:g["needs_review"]=True
        end=g["end"]
    return groups

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("approved_text",type=Path);a.add_argument("voice_transcript",type=Path);a.add_argument("--out",required=True,type=Path);args=a.parse_args()
    groups=align(args.approved_text.read_text(encoding="utf-8-sig"),json.loads(args.voice_transcript.read_text(encoding="utf-8-sig")))
    args.out.write_text(json.dumps({"reviewed":False,"groups":groups},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{len(groups)} candidate groups; {sum(g['needs_review'] for g in groups)} require focused review. All groups need listening/visual timing review before use.")
if __name__=="__main__":main()
