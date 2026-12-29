"""Check real local capabilities; no network or model downloads."""
import argparse, importlib, importlib.util, shutil, subprocess, sys, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if (ROOT/"assets/tessdata").is_dir(): os.environ.setdefault("TESSDATA_PREFIX",str(ROOT/"assets/tessdata"))
def check(label, test, remedy, required):
    try:
        v=test()
        if not v:raise RuntimeError("Unavailable")
        print("[OK]",label, v if isinstance(v,str) else "")
        return True
    except Exception as e:
        print("[MISSING]" if required else "[OPTIONAL]",label,str(e),";",remedy);return not required
def cmd(*args):
    if not shutil.which(args[0]):raise RuntimeError("Not on PATH")
    return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",timeout=30)
def existing_font():
    dirs=[ROOT/"assets/fonts"]
    if sys.platform=="win32":
        dirs.extend([Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts",Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"Microsoft/Windows/Fonts"])
    else:dirs.extend([Path.home()/".local/share/fonts",Path("/usr/share/fonts/truetype/vazirmatn")])
    for d in dirs:
        for name in ("Vazirmatn.ttf","Vazirmatn-Regular.ttf","Vazir.ttf"):
            if (d/name).is_file():return str(d/name)
    return False
def main():
    p=argparse.ArgumentParser();p.add_argument("--profile",choices=["minimal","standard","full"],default="standard");a=p.parse_args()
    checks=[]
    def c(label,test,fix,req=True):checks.append(check(label,test,fix,req))
    standard=a.profile!="minimal"; full=a.profile=="full"
    c("Python >=3.11",lambda:sys.version_info>=(3,11),"Install Python 3.11 from python.org")
    c("FFmpeg",lambda:cmd("ffmpeg","-version").splitlines()[0],"Install FFmpeg and add to PATH")
    c("FFprobe",lambda:cmd("ffprobe","-version").splitlines()[0],"Install FFprobe with FFmpeg")
    c("Whisper",lambda:importlib.import_module("whisper").available_models(),"Run installer")
    c("PyTorch",lambda:importlib.import_module("torch").__version__,"Run installer")
    if importlib.util.find_spec("torch"):
        import torch
        print("[INFO] Processing Device:","CUDA" if torch.cuda.is_available() else "MPS available; Whisper defaults CPU" if torch.backends.mps.is_available() else "CPU")
    c("OpenCV",lambda:importlib.import_module("cv2").__version__,"Optional advanced editor",False)
    c("Pillow RAQM",lambda:importlib.import_module("PIL.features").check_feature("raqm"),"Install Pillow wheel with libraqm",standard)
    c("Tesseract",lambda:cmd("tesseract","--version").splitlines()[0],"Install Tesseract",standard)
    for lang in ("eng","fas"):c(f"Tesseract {lang}",lambda l=lang:l in cmd("tesseract","--list-langs").splitlines(),"Install language data; set TESSDATA_PREFIX",lang=="eng" and standard)
    c("Vazirmatn",existing_font,"Search installed fonts or point project config to a licensed existing font; no download needed",standard)
    c("EasyOCR",lambda:importlib.import_module("easyocr").__version__,"Install full profile",full)
    c("Node",lambda:cmd("node","--version").strip(),"Install Node >=22.19 for optional editors",False)
    c("npm",lambda:cmd("npm.cmd" if sys.platform=="win32" else "npm","--version").strip(),"Install Node/npm",False)
    print("[INFO] Optional editors: Remotion / HyperFrames / Lemo-Opuscar installed per project; see README.")
    print("[READY]" if all(checks) else "[INCOMPLETE]",a.profile)
    return 0 if all(checks) else 1
if __name__=="__main__":sys.exit(main())
