"""Fetch only official font/license and Tesseract language data into private repo-local directories."""
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def download(url,dest):
    if dest.exists():print("Exists",dest.name);return
    dest.parent.mkdir(parents=True,exist_ok=True)
    with urllib.request.urlopen(url,timeout=60) as r: data=r.read()
    if not data:raise ValueError("Empty file")
    dest.write_bytes(data)
def main():
    font="https://raw.githubusercontent.com/google/fonts/main/ofl/vazirmatn/"
    download(font+"Vazirmatn%5Bwght%5D.ttf",ROOT/"assets/fonts/Vazirmatn.ttf")
    download(font+"OFL.txt",ROOT/"assets/fonts/OFL.txt")
    for lang in ("eng","fas"):
        download("https://raw.githubusercontent.com/tesseract-ocr/tessdata/main/"+lang+".traineddata",ROOT/"assets/tessdata"/(lang+".traineddata"))
    print("Set TESSDATA_PREFIX to the assets/tessdata directory when using supplied languages.")
if __name__=="__main__":main()
