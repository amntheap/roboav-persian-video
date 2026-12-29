# Original soundtrack & effect plan
Inspect the reference audio only when supplied/authorized. Describe broad mood, tempo range, energy curve, instrument families, ambience and scene timing; do not transcribe or reconstruct recognizable music, melody, instrumental hooks, arrangement or proprietary samples. Never fetch protected music externally. If the reference has music, choose a **new original soundtrack** matching broad genre, mood, energy and duration; use Sound plugin (audiogen:generate-audio) by default when available. The user's existing Lemo-Opuscar composition workflow is appropriate only for original music or effects where explicitly preferred, not for replication of protected reference material. Use authorized user-supplied separable audio if the user requests it; do not reconstruct missing parts. If no authorized composition tool exists, leave soundtrack absent and report it, rather than sourcing or copying protected music.

Plan each original effect by class (soft click, whoosh, ambience, door sound, etc.), duration, scene timestamp, and intention. Generate newly original SFX (Sound plugin or existing legitimate original procedural method); avoid exact recreation of branded/proprietary sounds. Keep music/effects away from speech; tune levels after review. Use separate WAV stems under project Assets, not the source track. In Analysis/audio-plan.json, only after rights and listening review:

```json
[
  {"kind":"music","rights":"original","approved":true,"path":"Assets/original-score.wav","start":0,"gain_db":-20},
  {"kind":"sfx","rights":"original","approved":true,"path":"Assets/soft-click.wav","start":3.2,"gain_db":-14}
]
```

Source reference audio is still excluded from render. The mixer resamples separate voice and stems to 48k stereo, pads to video duration, delays each cue, applies requested dB attenuation, sums and peak-limits, and refuses speech longer than video. Stems may be trimmed at the visual end; voice is never clipped. Review timing and vocal intelligibility by listening to preview; no automatic ducking or soundtrack generation CLI is claimed. This renderer mixes supplied assets, and the skill directs the actual original-generation workflow. Approval hashes the plan and all stems; edits invalidate preview approval.
