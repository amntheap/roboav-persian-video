# Additional beta.2 regression checks

Windows Python 3.11 existing environment: 11 unit tests passed, including no raw ASR captions and no preview when foreign caption masking is missing. Real private reference/voice used only on the owner computer for visual regression; never included in public repository. Independent actual Business WebUI run from a fresh conversation discovered the installed skill using a short request. After iterative regression fixes, it produced a 22-second source-frame-rate preview with 20 short bubbles, exact approved text, English subtitle blur, and prior preview retained. Draft manifest was verified; no final rendered. Precise word-by-word real audio alignment and Google Flow live generation remain owner-reviewed/manual. No private source, voice, or preview is included here.

# Initial beta validation
Performed on Windows with Python 3.11, FFmpeg developer build dated 2024-06-13, Tesseract 5.5.3, OpenCV 4.11, Pillow RAQM and installed local tools. No user media or account credentials used.

- Official Codex quick_validate: passed.
- Python compileall: passed.
- PowerShell install script parser: passed.
- Unit tests: 6 passed (config validation, cue ordering, project init/re-run preservation, hash, real FFmpeg probe/timing and SRT construction).
- Isolated fresh venv: 5 original core tests passed without external Python packages, with FFmpeg on PATH. The sixth config test was added subsequently and passed in the existing environment. This is not a full installation test.
- Doctor standard: passed with real FFmpeg/FFprobe, Whisper import/models list, CUDA PyTorch, OpenCV, Pillow RAQM, Tesseract eng/fas, font. Dependencies already installed; official font + Tesseract data downloaded successfully in local ignored assets.
- Independent synthetic source: 360×640, 24 fps, 3 seconds. English REFERENCE OCR detected all three samples (confidence 89–90%), rendered approved text replacement, Persian subtitles, adaptive bubbles and subtle generic demo logo. Visual checked at 1.8 s: correctly shaped RTL and no original English title visible. Preview and final video decoded successfully, matching 3-second duration.
- Silent synthetic WAV mux: 2-second 24 kHz mono source padded to 3 seconds; preview and final validated, ffprobe verified both streams exactly 3 seconds. Rejected attempt to change approved audio/visual-only mode after approval.
- Original sample videos and personal logos/audio were NOT copied. Public demonstration is silent and synthetic.

Not verified: full fresh heavyweight Windows installation, Linux or macOS execution, actual spoken Persian ASR alignment and real external TTS network call, optional editor/skill integrations, complex moving/deforming perspective masks, audio/music mix, HDR/VFR. Release beta, not production release. The generated examples do not demonstrate Persian speech.

GitHub Actions workflow is supplied as docs/ci-workflow-example.yml; not activated because the authenticated GitHub integration lacks workflow scope. Local tests were run independently. A maintainer can review and activate it by adding it to .github/workflows with appropriate authorization.

## 0.2.0-beta.1 cloud retest
The Windows laptop disconnected before editing; its inventory had Python 3.11.9, Whisper 20250625, PyTorch 2.3.0+cu118, Pillow 10.3.0, NumPy 1.26.4, OpenCV 4.11.0.86 and cached base/tiny models. No installs or changes were done there. Public checkout was updated on cloud Python 3.12.16 with Pillow 13.0.0 RAQM, FFmpeg 7.1.6, Tesseract English data. No packages installed. Cloud Torch/Whisper absent; inventory correctly reported missing and refused to install by default.

Nine unit tests passed (six existing plus exact Gemini packet/tags, audio rights validation, and synthetic motion/cut tracking). Python compilation and shell parser passed. English/French synthetic reference (360×640, 24fps, 4s) analyzed, OCR sampled every 0.25s plus scene/end boundaries: English HELLO WORLD and French BONJOUR MONDE gave two 9-keyframe candidate tracks. Operator reviewed and assigned Persian text; final glass layer covers approved blurred text. Visual frame review verified white-on-dark / dark-on-light adaptive styling and correct RTL. Real preview and final render decoded, video/audio streams both exactly 4.0 seconds; silent synthetic voice padded and one original burst/noise test SFX at 1.1s, no copyrighted audio or sampled speech. Included example videos use no personal data. French text is Latin-script recognition using English OCR data, not a fully validated French language model. Non-Latin language data and complex real-world videos remain untested. No live Flow/Gemini call, no actual narration generation, no original music generation in this test, no Windows or full fresh installation retest (laptop offline). Beta only.

Root verified the complete nine-test suite independently and hardened the named Whisper cache path: ordinary transcription now checks the official model checksum before loading (no silent repair downloads). The checksum branch has not been exercised with the actual Windows model after disconnection.
