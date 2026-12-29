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
