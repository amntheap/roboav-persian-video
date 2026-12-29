![RoboAV Persian Video Localizer](assets/banner.svg)

# RoboAV Persian Video Localizer

[English](README.md) | [فارسی](README.fa.md)

AI-assisted, local-first Codex skill for Persian video localization, narration planning, OCR-assisted text replacement, adaptive RTL subtitles and reviewed rendering. **Beta**: it is not a one-click translator or autonomous dubbing service.

## Quick start
Clone the repository:
```bash
git clone https://github.com/amntheap/roboav-persian-video.git
cd roboav-persian-video
```
Windows PowerShell (Python 3.11 recommended):
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Profile standard -InstallSystemTools -InstallAssets
.\.venv\Scripts\Activate.ps1
python doctor.py --profile standard
```
The bypass applies only to this PowerShell process; inspect the script before running it. Winget installs missing system tools only if requested. If new tools are not in PATH until terminal restart, reopen and rerun. Set TESSDATA_PREFIX to the repository's assets/tessdata if the system lacks Persian/English data.

Linux (Debian/Ubuntu):
```bash
sudo apt install python3 python3-venv git ffmpeg tesseract-ocr tesseract-ocr-eng tesseract-ocr-fas
bash install.sh --profile standard --install-assets
source .venv/bin/activate
python doctor.py
```
macOS (Homebrew):
```bash
brew install python@3.11 git ffmpeg tesseract tesseract-lang
bash install.sh --profile standard --install-assets
source .venv/bin/activate
python doctor.py
```
Ensure python3 on PATH is compatible (Whisper/PyTorch safest Python 3.11). System package installs need privileges; inspect distro instructions. No system tools are changed on Linux/macOS by install.sh. Installer profiles: minimal = FFmpeg and Whisper; standard = image/OCR/subtitle/render packages; full = optional audio/vision Python packages. CPU PyTorch is default; use [official PyTorch selector](https://docs.pytorch.org/get-started/locally/) to install a compatible GPU build in a separate environment. To prevent unwanted large downloads, installers ask before fetching multi-GB packages and do not download speech models unless selected. Use -WhisperModel base on Windows or --whisper-model base on Unix. Approx weights tiny 78 MB/base 148 MB/small 488 MB/medium 1.54 GB/large-v3 3.1 GB. Actual size and memory vary. To choose another model, change project config. Add -TTS/--tts only for optional Gemini API; -Yes/--yes opts in to downloads.

### Install the Codex skill
After cloning, make the repository discoverable as a skill. Ask Codex:
> Install the roboav-persian-video skill from https://github.com/amntheap/roboav-persian-video. Run the provided installer and doctor after showing download requirements. Preserve any existing skill with the same name.
Or use the built-in skill-installer (if available) to install a skill from the repo. For manual discovery, copy or link the clone containing SKILL.md under `$HOME/.agents/skills/roboav-persian-video` (see [Codex skills](https://learn.chatgpt.com/docs/build-skills)); do not overwrite existing same-name skill. Restart Codex if necessary. Install dependencies in the actual clone; run commands from that folder.

## Workflow
```mermaid
flowchart TD
 A[Reference] --> B[Probe & scene detection] --> C[Whisper transcription]
 C --> D[Persian translation & timing] --> E[Speaker/style] --> F{Approve text}
 F --> G[Manual or authorized TTS] --> H[Audio synchronization]
 H --> I[OCR & reviewed text tracks] --> J[Adaptive subtitles and branding]
 J --> K[Low-quality preview] --> L{User approval}
 L --> M[Final render] --> N[Decode and quality checks]
```

```bash
python scripts/localize.py init MyVideoProject
# Copy your reference to MyVideoProject/Reference/video.mp4.
python scripts/localize.py analyze MyVideoProject --interval 2
python scripts/localize.py transcribe MyVideoProject
python scripts/timing.py MyVideoProject/Reference/video.mp4 --wpm 128
# Review STYLE.md, draft translated narration and obtain text approval.
# Place approved Persian narration in MyVideoProject/Raw/voice.wav
python scripts/timing.py MyVideoProject/Reference/video.mp4 --voice MyVideoProject/Raw/voice.wav
python scripts/localize.py voice-transcribe MyVideoProject
python scripts/localize.py captions MyVideoProject --mode word
python scripts/localize.py ocr MyVideoProject --interval 0.5
python scripts/localize.py preview MyVideoProject
# After human review and approval:
python scripts/localize.py approve MyVideoProject
python scripts/localize.py final MyVideoProject
python scripts/localize.py validate MyVideoProject
```
Preserve raw files; edit only config/analysis plans. If no narration is intended, explicitly choose --silent for both preview and final. The visual-only beta renderer omits reference audio intentionally. The final file is MP4 H.264/AAC with original dimensions/FPS by default; variable-frame-rate input, rotation metadata, HDR and other formats need manual normalization/review. Change config for sizing and captions. Do not mix copyrighted music or generate recognizable copies. Use personally owned/authorized audio only. Optional authorized music/SFX mixing must be manually performed & checked; fields reserve future support.

### Project layout
- Reference/video.mp4 input, Raw/voice.wav input voice, Assets/ user font and logo.
- Analysis/ probe.json, scenes.json, frames/, STYLE.md, transcript.json, voice-transcript.json, ocr.json, captions.json and captions.srt.
- Working/ review manifests and intermediates; Out/Preview/preview.mp4 and Out/Final/final.mp4.
- config.json: source/voice paths, Whisper model/device, OCR languages, typography, preview/final resolution/rate and opacity. Manual approval check hashes original files and plans. Any change requires new preview approval. Never run approve without the human's actual approval.

### Gemini speech
Manual default: use the prepared approved Persian transcript, selected stock voice and English style in an authorized TTS interface; provide WAV. [Gemini docs](https://aistudio.google.com/docs/speech-generation), exact model gemini-3.8-flash-tts. Test voice fit; only documented cues. TTS API is optional, availability and billing depend on region and authorization. Never use as a means to bypass provider restrictions; no credentials required for local work. For a lawful opted-in API:
```bash
python scripts/tts.py --text approved.txt --speaker Sulafat --style "Warm reflective Iranian Persian" --out MyVideoProject/Raw/voice.wav --allow-external
```
Set GEMINI_API_KEY locally first; never commit. No automatic voice cloning or uploaded reference speech. API path is not live tested.

### OCR, subtitles and branding
Pillow RAQM shapes Persian. Installer --install-assets fetches Vazirmatn and OFL license, Tesseract English/Persian data. Set language to eng+fas if both present. Confirm OCR boxes manually, create Analysis/replacements.json per [visual guide](references/visual.md); use explicit authorization to replace only eligible text. Review fast-moving objects, cuts, readability and original watermarks. Inpainted text regions and interpolated positions can require repair. Set optional logo_path relative to project, e.g. Assets/logo.png, opacity .35. No RoboAV logo required. Original logos/watermarks preserved unless authorized. Background/music settings are future placeholders; no automatic sourcing.

### Optional advanced editors and skills
Not needed for the core renderer. Install separately after verifying upstream versions/licenses:
- [Remotion](https://www.remotion.dev/docs/agents/skills): in your own project run `npx remotion skills add`; use official Remotion setup and review [license](https://www.remotion.dev/docs/license/pricing).
- [HyperFrames](https://github.com/heygen-com/hyperframes): Node >=22.19 and FFmpeg; `npx hyperframes skills update` obtains hyperframes, hyperframes-cli, hyperframes-registry, media-use, reverse-any-video, style-sampling. Review upstream installation and render commands.
- [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar): clone upstream, use its README for local setup, Node 20+, FFmpeg7+, Python3.11+. Mixed licenses; don't copy styles or documentation into redistributed products.
These integrations are documented but not installed/tested by this beta. No automatic external skill install because it may modify existing environments and license terms differ.

### Examples
1. "Use $roboav-persian-video on Reference/video.mp4. Give narration, proposed speaker, style and timing; wait for approval."
2. "Approved narration is in Raw/voice.wav. Build a preview with Persian word bubbles aligned to the approved transcript and OCR text tracks."
3. "Make the bubbles less opaque, use sentence subtitles for titles, and place my logo unobtrusively. Show new preview."
4. "Preview approved. Render full resolution and check duration, sync and decode."

### Troubleshooting and update
- No Persian shaping: doctor requires RAQM. Select an official Vazirmatn font or run install_assets.py.
- Missing Tesseract data: install system languages or set TESSDATA_PREFIX to downloaded assets/tessdata.
- Voice too long: timing.py estimates safe pause savings; rewrite/re-render or conservatively time-stretch without clipping words.
- Approval stale: produce and review new preview. Never alter source.
- Run tests: `python -m unittest discover -s tests -v`.
- Update: `powershell -ExecutionPolicy Bypass -File .\update.ps1` or `bash update.sh` (fast-forward only, stops on tracked changes).

## Demo and limitations
The example generator creates a new silent synthetic chart/title with Persian subtitles (no personal video, no protected music). It demonstrates RTL, OCR-assisted text replacement plan and preview approval only; genuine Persian speech example and complex tracked graphics are future work. See [synthetic before](examples/demo-before.mp4), [synthetic after (silent)](examples/demo-after-silent.mp4) and examples/demo.py. Actual visual quality varies; beta relies on agent/human for translation, language nuance, style and OCR review, speaker audition and complex masks, VFR and color management. No fully automatic optical-flow/perspective/voice-duration correction yet. Review before publishing content.

## Privacy and license
Local processing except optional dependency/model/font downloads and opted-in Gemini. User is responsible for media rights; never remove marks unauthorized. MIT for our own code; [third-party notices](THIRD_PARTY_NOTICES.md) apply to dependencies. [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md).
