"""Generate a synthetic bilingual caption-motion demo; audio contains test effects, not music or speech."""
import argparse,sys,subprocess as sp, json, shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import localize
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("project",type=Path);a.add_argument("--font",type=Path,required=True);args=a.parse_args()
    p=args.project.resolve();localize.init(p)
    shutil.copyfile(args.font,p/"Assets/demo-font.ttf")
    c=localize.load(p/"config.json");c["font"]="Assets/demo-font.ttf";c["subtitle_size"]=62;localize.write(p/"config.json",c)
    font=ImageFont.truetype(str(args.font),27)
    # Original graphic with moving embedded English/French words, and changing scene palette.
    out=p/"Reference/video.mp4"
    if out.exists():raise ValueError("Choose a fresh demo project")
    enc=sp.Popen(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","360x640","-r","24","-i","-","-c:v","libx264","-pix_fmt","yuv420p",str(out)],stdin=sp.PIPE)
    tracks=[]
    for n in range(96):
        t=n/24;dark=t<2
        bg=(24,52,75) if dark else (235,212,175)
        fg=(245,247,250) if dark else (25,40,55)
        im=Image.new("RGB",(360,640),bg);d=ImageDraw.Draw(im)
        for k in range(5):d.rounded_rectangle((24+k*65,100,64+k*65,240+(k*25)),radius=8,fill=(60,165,184) if dark else (190,99,66))
        x=180+round(18*(t%2-1));y=430+round(8*(t%2))
        d.text((x,y),"HELLO WORLD" if dark else "BONJOUR MONDE",font=font,fill=fg,anchor="mm")
        enc.stdin.write(im.tobytes())
    enc.stdin.close()
    if enc.wait():raise ValueError("fixture encoding failed")
    sp.run(["ffmpeg","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t","3","-c:a","pcm_s16le",str(p/"Raw/voice.wav")],check=True)
    sp.run(["ffmpeg","-v","error","-f","lavfi","-i","anoisesrc=color=white:amplitude=0.15:duration=0.20","-af","afade=t=out:st=0.05:d=0.15","-c:a","pcm_s16le",str(p/"Assets/test-effect.wav")],check=True)
    localize.write(p/"Analysis/audio-plan.json",[{"kind":"sfx","rights":"original","approved":True,"path":"Assets/test-effect.wav","start":1.1,"gain_db":-10}])
    print("Fixture complete; run analyze and ocr; review candidates before approving.")
if __name__=="__main__":main()
