# Visual review and text replacement
OCR samples are candidates, not reliable ground truth. Review keyframe crops, filter false positives and verify each interval; test dense around fast motion. Confirm replacement rights; do not mask logos/watermarks or unrelated scene details. coordinates are original-resolution x,y,width,height. Create Analysis/replacements.json only after review, e.g.:

```json
[{"approved":true,"start":1.0,"end":2.5,"text":"نمونه","keyframes":[{"seconds":1.0,"box":[120,300,100,35]},{"seconds":2.4,"box":[144,310,100,35]}]}]
```

Renderer interpolates positions and inpaints approved boxes. This is a conservative beta; complex perspective, automatic optical flow, temporal coherence and dynamic masks require manual repair or dedicated tooling. Do not blindly inpaint across cuts. Review before marking approval. Caption list is ordered non-overlapping start/end/text, optional original-source box. For word-by-word use verified ASR words; for sentence displays retain phrase timing; titles remain single phrase. The renderer uses RAQM + Vazirmatn, local-background dark tint, adaptive width, rounded corners and safe margins. Inspect safe area for target platform and unusual aspect ratios. Logo placement is small with opacity, alternating corners and global fade; not guaranteed to track surfaces. Advanced compositing tools are optional, not dependencies of the portable FFmpeg/OpenCV renderer. Use only authorized original speech and original or licensed music.
