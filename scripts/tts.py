"""Explicitly opt-in Gemini stock speaker TTS; no voice cloning."""
import argparse, base64, os
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--text",type=Path,required=True);p.add_argument("--style",required=True)
    p.add_argument("--speaker",required=True);p.add_argument("--model",default="gemini-3.8-flash-tts")
    p.add_argument("--out",type=Path,required=True);p.add_argument("--allow-external",action="store_true")
    a=p.parse_args()
    if a.model!="gemini-3.8-flash-tts":p.error("This skill uses only Gemini 3.8 Flash TTS")
    if not a.allow_external:p.error("Explicit authorization required to transmit text/style to Gemini.")
    if not os.getenv("GEMINI_API_KEY"):p.error("Set GEMINI_API_KEY in environment, never commit it.")
    if a.out.exists():p.error("Refusing to overwrite an existing file.")
    from google import genai
    client=genai.Client(api_key=os.environ["GEMINI_API_KEY"],http_options={"api_version":"v1beta"})
    result=client.interactions.create(model=a.model,input=[{"type":"user_input","content":[{"type":"text","text":a.text.read_text(encoding="utf-8-sig"),"annotations":[{"type":"speech_metadata","style":a.style}]}]}],response_format={"type":"audio"},generation_config={"speech_config":[{"voice":a.speaker}]})
    wav=base64.b64decode(result.output_audio.data)
    if not wav.startswith(b"RIFF"):raise ValueError("Provider did not return WAV")
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(wav)
if __name__=="__main__":main()
