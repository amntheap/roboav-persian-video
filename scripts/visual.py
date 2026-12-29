"""Language-aware OCR candidates, conservative linking, approved caption blur and glass overlay."""
import csv, io, math, subprocess as sp
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features, ImageOps
def ocr_frame(img,languages,min_conf=50):
    from PIL import ImageOps
    # Native Tesseract CLI, no extra Python wrapper required.
    available=set(sp.check_output(["tesseract","--list-langs"],text=True,encoding="utf8").splitlines()[1:])
    requested=languages.split("+")
    if any(x not in available for x in requested):raise ValueError("Missing OCR language data: "+",".join(x for x in requested if x not in available))
    scale=max(1,min(3,round(960/img.width)))
    # OCR pass on enlarged contrast-balanced gray, second pass on original-style RGB.
    candidates=[]
    for source in (ImageOps.autocontrast(img.convert("L")),img.convert("RGB")):
        source=source.resize((img.width*scale,img.height*scale),Image.Resampling.LANCZOS)
        raw=io.BytesIO();source.save(raw,format="PNG")
        proc=sp.run(["tesseract","stdin","stdout","-l",languages,"--psm","11","tsv"],input=raw.getvalue(),capture_output=True,check=True)
        groups=defaultdict(list)
        for row in csv.DictReader(io.StringIO(proc.stdout.decode("utf8",errors="replace")),delimiter="\t"):
            if not row.get("text","").strip() or float(row["conf"])<min_conf:continue
            groups[tuple(row[k] for k in ("block_num","par_num","line_num"))].append(row)
        for words in groups.values():
            l=min(int(r["left"]) for r in words);t=min(int(r["top"]) for r in words)
            rr=max(int(r["left"])+int(r["width"]) for r in words);bb=max(int(r["top"])+int(r["height"]) for r in words)
            box=[round(l/scale),round(t/scale),max(1,round((rr-l)/scale)),max(1,round((bb-t)/scale))]
            item={"text":" ".join(r["text"] for r in words),"confidence":round(sum(float(r["conf"]) for r in words)/len(words),1),"box":box,"caption_candidate":box[1]+box[3]/2>=img.height*.55}
            if not any(iou(box,o["box"])>.6 for o in candidates):candidates.append(item)
    return candidates
def iou(a,b):
    x,y,w,h=a;u,v,j,k=b
    overlap=max(0,min(x+w,u+j)-max(x,u))*max(0,min(y+h,v+k)-max(y,v))
    return overlap/max(1,w*h+j*k-overlap)
def tracks(samples,interval,frame_size,cuts=()):
    """Propose tracks from lower-region lines, never approve automatically. Split at cuts/gaps/text changes."""
    out=[]
    for sample in samples:
        t=sample["seconds"]
        for line in sample["lines"]:
            if not line["caption_candidate"]:continue
            b=line["box"];best=None;score=0
            for tr in out:
                last=tr["keyframes"][-1];delta=t-last["seconds"]
                if not 0<delta<=interval*1.6 or any(last["seconds"]<cut<=t for cut in cuts):continue
                previous=last["box"];dist=math.hypot((b[0]+b[2]/2)-(previous[0]+previous[2]/2),(b[1]+b[3]/2)-(previous[1]+previous[3]/2))
                same=line["text"].casefold()==tr["source_text"].casefold()
                q=iou(b,previous)
                if same and (q>.12 or dist<frame_size[0]*.15) and q+.1>score:best=tr;score=q+.1
            if best is None:
                best={"id":len(out)+1,"approved":False,"start":t,"end":t+interval,"source_text":line["text"],"text":"","keyframes":[],"method":"blur"}
                out.append(best)
            best["keyframes"].append({"seconds":t,"box":b});best["end"]=t+interval
    return out
def position(r,t):
    keys=r["keyframes"]
    if t<=keys[0]["seconds"]:return keys[0]["box"]
    if t>=keys[-1]["seconds"]:return keys[-1]["box"]
    for a,b in zip(keys,keys[1:]):
        if a["seconds"]<=t<=b["seconds"]:
            q=(t-a["seconds"])/(b["seconds"]-a["seconds"])
            return [round(x+(y-x)*q) for x,y in zip(a["box"],b["box"])]
def blur_box(img,box):
    x,y,w,h=box;pad=max(6,min(18,round(h*.15)))
    rect=(max(0,x-pad),max(0,y-pad),min(img.width,x+w+pad),min(img.height,y+h+pad))
    if rect[0]>=rect[2] or rect[1]>=rect[3]:return img
    crop=img.crop(rect);blur=crop.filter(ImageFilter.GaussianBlur(radius=max(7,min(28,h*.28))))
    # Blurring first, before any glass layer. Full weight on original glyphs; feather padding edge.
    mask=Image.new("L",crop.size);d=ImageDraw.Draw(mask);d.rectangle((2,2,crop.width-3,crop.height-3),fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(radius=max(3,min(12,pad*.65))))
    result=img.copy();result.paste(blur,rect[:2],mask);return result
def draw_bubble(img,text,center,fontfile,fontpx,c,min_width=0):
    if not features.check_feature("raqm"):raise ValueError("Pillow RAQM required for Persian")
    w,h=img.size
    f=ImageFont.truetype(str(fontfile),fontpx,layout_engine=ImageFont.Layout.RAQM)
    pad=max(5,round(fontpx*.42))
    def wrap(value,font):
        lines=[];line=""
        for token in value.split():
            trial=(line+" "+token).strip()
            if line and font.getlength(trial,direction="rtl")>w*.80:
                lines.append(line);line=token
            else:line=trial
        if line:lines.append(line)
        return "\n".join(lines)
    text=wrap(text,f)
    lay=Image.new("RGBA",img.size);d=ImageDraw.Draw(lay)
    spacing=max(2,round(fontpx*.25))
    l,u,r,b=d.multiline_textbbox((0,0),text,font=f,direction="rtl",spacing=spacing,align="center")
    if r-l+2*pad>w*.9 or b-u+2*pad>h*.25:
        raise ValueError("Caption too long; split into shorter reviewed spoken phrases, never shrink unreadably.")
    bw=min(w*.90,max(r-l+2*pad,min_width));bh=b-u+2*pad
    x=round(min(max(center[0]-bw/2,w*.05),w*.95-bw));y=round(min(max(center[1]-bh/2,h*.06),h*.88-bh))
    rect=(x,y,x+round(bw),y+round(bh));crop=img.crop(rect);avg=crop.resize((1,1)).getpixel((0,0))
    lum=.2126*avg[0]+.7152*avg[1]+.0722*avg[2]
    # Scene-adaptive choice: bright scene => light glass and dark text; dark => dark frost/white text.
    light=lum>145;rgb=tuple(round(k*.15+(205 if light else 12)) for k in avg)
    text_color=(14,28,38,255) if light else (248,249,250,255)
    if c["adaptive_bubble"]:
        radius=round(bh*.42)
        mask=Image.new("L",crop.size);ImageDraw.Draw(mask).rounded_rectangle((0,0,crop.width-1,crop.height-1),radius=radius,fill=255)
        frost=crop.filter(ImageFilter.GaussianBlur(radius=max(3,fontpx*.38)))
        frost=Image.blend(frost,Image.new("RGB",crop.size,rgb),min(.9,max(.58,c["bubble_opacity"])))
        img=img.copy();img.paste(frost,rect[:2],mask)
        d.rounded_rectangle(rect,radius=radius,outline=(255,255,255,100 if light else 75),width=max(1,round(fontpx*.045)))
    d.multiline_text((x+(bw-(r-l))/2-l,y+pad-u),text,font=f,direction="rtl",spacing=spacing,align="center",fill=text_color if c["adaptive_bubble"] else (247,247,247,255))
    return Image.alpha_composite(img.convert("RGBA"),lay).convert("RGB")
