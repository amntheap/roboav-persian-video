---
name: roboav-persian-video
description: Localize a supplied reference video into conversational Iranian Persian, with timed narration, OCR-assisted Persian text replacement, adaptive RTL subtitles, optional branding, preview review and approved final render. Use for فارسی‌سازی ویدیو or دوبله فارسی, not unrelated generic editing.
---

# RoboAV Persian Video Localizer

Keep original reference, voice and assets unchanged. Confirm that the user has rights to localize/reproduce the supplied media; preserve others' watermarks unless specifically authorized. Do not fetch or reconstruct copyrighted songs; default to removing original audio. Use only supplied authorized audio or newly generated original material. Never upload to a service without explicit authorization. Default speech generation is manual.

1. Find the installed package's scripts relative to this skill. Run `doctor.py`; consult README for installation. Initialize a separate project with `python scripts/localize.py init PROJECT`. Configure paths relative to PROJECT. Place the user's reference under Reference and use distinct output paths.
2. Run `analyze PROJECT --interval 2` and `transcribe PROJECT` through local Python. Densely sample high-motion sections and cuts as necessary. Review frames, source rights, visual rhythm, text locations and audio; fill Analysis/STYLE.md with actual observations. Read [voice](references/voice.md) for translating, planning and selecting a speaker, and run `scripts/timing.py` to calculate word budget. Give user TTS settings, style in English, cue-tagged Persian text, timing and speaker rationale. Get text approval; default wait for supplied audio.
3. Probe actual WAV, ensure voice fits video with natural pacing. If too long, review pause estimates and shorten unnecessary pauses without clipping words, use pitch-preserving atempo conservatively or regenerate. Transcribe the final voice using `voice-transcribe PROJECT` and generate `captions PROJECT --mode word` or sentence. Fix ASR alignment and spelling manually from approved Persian transcript.
4. Read [visual](references/visual.md); run `ocr PROJECT --interval 0.5`, review and create explicit approved replacement tracks when needed. Use detected locations, not generic guessed coordinates. Preserve logos/marks. For complex visual motion use verified external editors if suitable; review each sample.
5. Produce low-quality preview via `preview PROJECT`, show it and wait for approval. On explicit approval run `approve PROJECT` then `final PROJECT` using identical source, voice and plans. Any change requires new preview approval. Verify duration, dimensions, fps, all frames decode, voice sync, subtitle readability, visible artifacts and logo placement. Report exact output and gaps.
