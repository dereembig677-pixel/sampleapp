# Faceless YouTube video: «کدوم ایجنت هوش مصنوعی به درد تو می‌خوره؟»

Final video: `../ai-agents-faceless.mp4` (1920×1080, 30 fps, 8:49, H.264 + AAC, -14 LUFS / -1.5 dBTP).
Captions for YouTube upload: `subtitles_fa.srt`.

Pipeline (re-run in this order):
1. `transcript.tsv`: Whisper large-v3 transcript, corrected by context; retakes left out (source times + optional hard bounds).
2. `align.py`: CTC forced alignment (wav2vec2-large-xlsr-53-persian), giving `aligned.json`.
3. `build_edit.py`: removes 6 retakes and long pauses, snapping cuts to silence, giving the edited voice and `edit.json`.
4. `build_timeline.py`: storyboard (32 scenes, each item cued to its word) and 2–4-word subtitles, giving `timeline.json`.
5. `render.js` + `engine.html`: deterministic canvas render (`render(t)`) through Playwright to H.264 chunks.
6. `build_audio.py`: voice + ducked Mixkit bed + synthesized whooshes, then limiter and two-pass loudnorm.
