"""Reuse the active interpreter; inventory first and install only approved missing packages."""
import argparse, hashlib, importlib, importlib.metadata as md, json, shutil, subprocess as sp, sys, tempfile
from pathlib import Path
BASELINES={"openai-whisper":("20250625","whisper"),"torch":("2.3.1","torch"),"numpy":("1.26.4","numpy"),"Pillow":("10.3.0","PIL"),"opencv-python":("4.11.0.86","cv2"),"pytesseract":("0.3.13","pytesseract"),"scipy":("1.16.2","scipy"),"easyocr":("1.7.2","easyocr"),"pydub":("0.25.1","pydub"),"google-genai":("2.25.0","google.genai")}
REQUIRED={"minimal":("torch","openai-whisper"),"standard":("torch","openai-whisper","Pillow")}
REQUIRED["full"]=REQUIRED["standard"]+("numpy","opencv-python","pytesseract","scipy","easyocr","pydub")
def package(name):
    version,module=BASELINES[name]
    try:
        m=importlib.import_module(module);current=md.version(name)
        if name=="Pillow":
            from PIL import features
            if not features.check_feature("raqm"):return {"status":"incompatible","version":current,"reason":"RAQM missing"}
        if name=="openai-whisper" and (not hasattr(m,"available_models") or "base" not in m.available_models()):return {"status":"incompatible","version":current,"reason":"multilingual base unavailable"}
        return {"status":"working","version":current,"baseline":version}
    except ModuleNotFoundError as e:
        try:installed=md.version(name)
        except md.PackageNotFoundError:return {"status":"missing","baseline":version}
        return {"status":"incompatible","version":installed,"reason":str(e)}
    except Exception as e:return {"status":"incompatible","reason":str(e)}
def inventory(profile,tts=False):
    names=REQUIRED[profile]+(("google-genai",) if tts else ())
    result={"python":sys.version.split()[0],"packages":{n:package(n) for n in names},"commands":{n:shutil.which(n) is not None for n in ("ffmpeg","ffprobe","tesseract","git","node")}}
    cache=Path.home()/".cache/whisper"
    result["cached_whisper_models"]=[{"file":p.name,"bytes":p.stat().st_size} for p in cache.glob("*.pt") if p.is_file()]
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--profile",choices=REQUIRED,default="standard");p.add_argument("--tts",action="store_true");p.add_argument("--install-missing",action="store_true");p.add_argument("--yes",action="store_true");p.add_argument("--whisper-model",choices=["none","tiny","base","small","medium","large-v3","turbo"],default="none");a=p.parse_args()
    if sys.version_info<(3,11):p.error("Use existing Python 3.11 or newer.")
    report=inventory(a.profile,a.tts);print(json.dumps(report,indent=2))
    broken=[n for n,v in report["packages"].items() if v["status"]=="incompatible"];missing=[n for n,v in report["packages"].items() if v["status"]=="missing"]
    if broken:print("Existing incompatible packages require a reviewed repair plan; refusing automatic replacement/downgrade:",broken);return 1
    if missing and not a.install_missing:print("Missing packages:",missing,"; rerun --install-missing only after reviewing.");return 1
    if missing:
        specs=[n+"=="+BASELINES[n][0] for n in missing]
        with tempfile.TemporaryDirectory() as d:
            fp=Path(d)/"plan.json";sp.run([sys.executable,"-m","pip","install","--dry-run","--report",str(fp),*specs],check=True)
            plan=json.loads(fp.read_text());installed={x.metadata["Name"].lower().replace("_","-"):x.version for x in md.distributions() if x.metadata.get("Name")}
            conflicts=[x["metadata"]["name"] for x in plan["install"] if x["metadata"]["name"].lower().replace("_","-") in installed]
            if conflicts:raise RuntimeError("Resolver would modify installed packages: "+", ".join(conflicts))
            print("Installation plan:",[(x["metadata"]["name"],x["metadata"]["version"]) for x in plan["install"]])
            if not a.yes and input("Approve installation of missing packages? [y/N] ").strip().lower()!="y":return 1
            if plan["install"]:sp.run([sys.executable,"-m","pip","install","--no-deps",*[x["metadata"]["name"]+"=="+x["metadata"]["version"] for x in plan["install"]]],check=True)
        if not all(x["status"]=="working" for x in inventory(a.profile,a.tts)["packages"].values()):return 1
    if a.whisper_model!="none":
        import whisper
        model=a.whisper_model
        cached=Path.home()/".cache/whisper"/(model+".pt")
        expected=whisper._MODELS[model].split("/")[-2]
        valid=False
        if cached.is_file():
            with cached.open("rb") as f:valid=hashlib.file_digest(f,"sha256").hexdigest()==expected
        if not valid:
            print("Potential model download: tiny ~75MB, base ~145MB, small ~460MB, medium ~1.5GB, large-v3 ~3GB, turbo ~1.6GB.")
            if not a.yes and input("Approve Whisper weight download? [y/N] ").strip().lower()!="y":return 1
        whisper.load_model(model,device="cpu",download_root=str(cached.parent))
    return 0
if __name__=="__main__":sys.exit(main())
