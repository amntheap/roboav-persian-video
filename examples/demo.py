"""Generate new, silent synthetic reference, original logo and reviewed text track."""
import sys,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import localize
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1] if len(sys.argv)>1 else "ExampleProject")
localize.init(p);p=p.resolve()
f=p/"Reference/video.mp4"
fontfile=localize.ROOT/"assets/fonts/Vazirmatn.ttf"
if not fontfile.exists():raise SystemExit("Install assets first")
if not f.exists():
    im=Image.new("RGB",(360,640),"#304658");d=ImageDraw.Draw(im)
    d.rounded_rectangle((24,80,336,270),radius=18,fill="#18384c")
    d.text((180,170),"REFERENCE",font=ImageFont.truetype(str(fontfile),32),fill="white",anchor="mm")
    d.rounded_rectangle((60,322,300,330),radius=4,fill="#2da8a0")
    for x,h in [(86,70),(156,100),(226,135)]:d.rectangle((x,500-h,x+42,500),fill="#80a9cf")
    still=p/"Working/synthetic.png";im.save(still)
    subprocess.run(["ffmpeg","-v","error","-loop","1","-i",still,"-t","3","-r","24","-c:v","libx264","-pix_fmt","yuv420p",str(f)],check=True)
mark=Image.new("RGBA",(100,40),(0,0,0,0));md=ImageDraw.Draw(mark)
md.rounded_rectangle((0,0,99,39),radius=8,fill="#80a9cf")
md.text((50,20),"DEMO",font=ImageFont.truetype(str(fontfile),22),fill="#18384c",anchor="mm")
mark.save(p/"Assets/logo.png")
cfg=localize.load(p/"config.json");cfg["logo_path"]="Assets/logo.png";localize.write(p/"config.json",cfg)
localize.write(p/"Analysis/captions.json",[{"start":.1,"end":1.5,"text":"سلام"},{"start":1.5,"end":2.8,"text":"فارسی‌سازی ویدیو"}])
localize.write(p/"Analysis/replacements.json",[{"approved":True,"start":0,"end":3,"text":"ویدیوی مرجع","keyframes":[{"seconds":0,"box":[55,142,250,57]}]}])
print("New silent synthetic fixture:",p)
