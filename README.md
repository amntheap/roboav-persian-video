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
## Reuse installed tools first
Do not create a virtual environment. The active interpreter is inventoried before any installation. The tested Windows baseline is Python 3.11.9, Whisper 20250625, PyTorch 2.3.0+cu118, Pillow 10.3.0 with RAQM, NumPy 1.26.4, OpenCV 4.11.0.86 and Tesseract 5.5.3. These are known-good starting points, not demands to downgrade other working environments.

Windows:
```powershell
python scripts/dependencies.py --profile standard
python doctor.py --profile standard
# Only after inspecting results, if essentials are missing:
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Profile standard -InstallMissing -InstallAssets -WhisperModel base
```
Linux/macOS (existing interpreter):
```bash
python3 scripts/dependencies.py --profile standard
python3 doctor.py --profile standard
# Only after reviewing missing dependencies:
bash install.sh --profile standard --install-missing --install-assets --whisper-model base
```
The installer accepts explicit install-missing only, performs a resolver dry run and refuses to modify any existing installed distribution. It requests confirmation before actually installing missing packages and assets/weights. Existing incompatible packages require a reviewed repair plan; nothing is downgraded automatically. Do not select --yes without approving downloads. System tools (FFmpeg/FFprobe, Tesseract OCR and the source-language data) are installed separately by the OS operator when missing; this project never modifies system tools. The portable standard renderer uses Pillow RAQM + FFmpeg + native Tesseract CLI, with no mandatory OpenCV wrapper. Optional full profile checks extra processing libraries for advanced tasks. Whisper release baseline is openai-whisper==20250625. Choose cached multilingual base for lightweight CPU/GPU, small or medium when memory and quality require it; large-v3/turbo optional. The CLI refuses an uncached model instead of initiating an unexpected download. Model sizes approximate tiny 75MB/base 145MB/small 460MB/medium 1.5GB/large-v3 3GB/turbo 1.6GB. TTS SDK is optional, unnecessary for Google AI Flow.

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
python scripts/localize.py init MyVideoProject --reference "INPUT_VIDEO.mp4"
# Copy your reference to MyVideoProject/Reference/video.mp4.
python scripts/localize.py analyze MyVideoProject --interval 2
python scripts/localize.py transcribe MyVideoProject
python scripts/timing.py MyVideoProject/Reference/video.mp4 --wpm 128
# Review STYLE.md, draft translated narration and obtain text approval.
# Place approved Persian narration in MyVideoProject/Raw/voice.wav
python scripts/timing.py MyVideoProject/Reference/video.mp4 --voice MyVideoProject/Raw/voice.wav
python scripts/localize.py voice-transcribe MyVideoProject
python scripts/align_candidates.py MyVideoProject/Analysis/approved-text.txt MyVideoProject/Analysis/voice-transcript.json --out MyVideoProject/Analysis/alignment-candidates.json
# Review actual timing and mask; use prepare_preview.py as described in references/visual.md.
python scripts/localize.py ocr MyVideoProject --interval 0.25
python scripts/localize.py preview MyVideoProject
# After human review and approval:
python scripts/localize.py approve MyVideoProject
python scripts/localize.py final MyVideoProject
python scripts/localize.py validate MyVideoProject
```
Preserve raw files; edit only config/analysis plans. If no narration is intended, explicitly choose --silent for both preview and final. The visual-only beta renderer omits reference audio intentionally. The final file is MP4 H.264/AAC with original dimensions/FPS by default; variable-frame-rate input, rotation metadata, HDR and other formats need manual normalization/review. Change config for sizing and captions. Do not mix copyrighted music or generate recognizable copies. Use personally owned/authorized audio only. The approved original/authorized separate music and SFX mixing workflow is explained in the audio guide; audition each track and preview.

### Project layout
- Reference/video.mp4 input, Raw/voice.wav input voice, Assets/ user font and logo.
- Analysis/ probe.json, scenes.json, frames/, STYLE.md, transcript.json, voice-transcript.json, ocr.json, captions.json and captions.srt.
- Working/ review manifests and intermediates; Out/Preview/preview.mp4 and Out/Final/final.mp4.
- config.json: source/voice paths, Whisper model/device, OCR languages, typography, preview/final resolution/rate and opacity. Manual approval check hashes original files and plans. Any change requires new preview approval. Never run approve without the human's actual approval.

### Gemini speech
Strict default: use Gemini 3.8 Flash TTS in the user's Google AI Flow speech workflow. Provide the English Style and actual Persian Text/Expression separately using [flow example](examples/flow-plan.example.json), validated by `python scripts/flow_packet.py PROJECT/Analysis/flow-plan.json`; follow [the voice guide](references/voice.md). No alternate model substitution. Provide WAV. [Gemini docs](https://aistudio.google.com/docs/speech-generation), exact model gemini-3.8-flash-tts. Test voice fit; only documented cues. TTS API is optional, availability and billing depend on region and authorization. Never use as a means to bypass provider restrictions; no credentials required for local work. For a lawful opted-in API:
```bash
python scripts/tts.py --text approved.txt --speaker Sulafat --style "Warm reflective Iranian Persian" --out MyVideoProject/Raw/voice.wav --allow-external
```
Set GEMINI_API_KEY locally first; never commit. No automatic voice cloning or uploaded reference speech. API path is not live tested.

### OCR, subtitles and branding
Pillow RAQM shapes Persian. Installer --install-assets fetches Vazirmatn and OFL license, Tesseract English/Persian data. Set language to eng+fas if both present. Confirm OCR boxes manually, create Analysis/replacements.json per [visual guide](references/visual.md); use explicit authorization to replace only eligible text. Review fast-moving objects, cuts, readability and original watermarks. Review automatic lower-region caption candidates and tracked keyframes; the original approved caption is blurred before the adaptive frosted glass layer is drawn. Dark/light text and glass follow local scene brightness. Complex masks require repair. Set optional logo_path relative to project, e.g. Assets/logo.png, opacity .35. No RoboAV logo required. Original logos/watermarks preserved unless authorized. Create Analysis/audio-plan.json to mix approved separate original soundtrack/FX stems; see [audio guide](references/audio.md). No automatic sourcing or protected-music reconstruction. Sound plugin is the default when composing original music; user workflow Lemo-Opuscar only for original composition if chosen.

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
The first example generator creates a silent synthetic chart/title with Persian subtitles (no personal video, no protected music). It demonstrates RTL, OCR-assisted text replacement plan and preview approval only; genuine Persian speech example and complex tracked graphics are future work. See [synthetic before](examples/demo-before.mp4), [synthetic after (silent)](examples/demo-after-silent.mp4) and examples/demo.py. Actual visual quality varies; beta relies on agent/human for translation, language nuance, style and OCR review, speaker audition and complex masks, VFR and color management. No fully automatic optical-flow/perspective/voice-duration correction yet. Review before publishing content.

## Privacy and license
Local processing except optional dependency/model/font downloads and opted-in Gemini. User is responsible for media rights; never remove marks unauthorized. MIT for our own code; [third-party notices](THIRD_PARTY_NOTICES.md) apply to dependencies. [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md).

### Second demo (v2)
[Synthetic English/French moving captions before](examples/demo-v2-before.mp4) / [Persian adaptive glass after](examples/demo-v2-after.mp4). The after clip contains a short original synthetic test effect over silent test voice, not narration or music. Reproduce with examples/demo_v2.py (supply a legal local font), analyze/OCR, review candidate tracks, set Persian text+approval, preview and final.

## Beta.2: reliable default workflow
A video path plus a localization request is enough; the skill handles the workflow automatically. Only the exact text/voice handoff and preview approval require the owner. Use the existing interpreter and cached multilingual model. Never install again automatically. The revised preparation helper validates exact approved text, real ASR-anchored cue timing, and source-pixel visual masking. Source-frame-rate preview uses smaller, legible adaptive glass bubbles. A stale caption plan falls back to a clearly marked draft using the exact approved words and observed ASR anchors; draft output requires timing review and a new preview before final. Prior previews remain saved. See references/voice.md and references/visual.md for exact command examples. Synthetic examples are visual tests, not evidence of speech alignment or live Gemini generation.
