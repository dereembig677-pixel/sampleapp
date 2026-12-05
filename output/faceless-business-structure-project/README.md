# Faceless video: "ساختار یه کسب‌وکار" (structure of a business)

Joseph editing style on a fixed `#6C151E` brand background, Persian, 1920×1080, 30 fps.

## Pipeline
1. `build/transcribe.py`: Whisper large-v3 on both narration files. Then corrected by context into `build/script.json`.
2. `build/align.py`: CTC forced alignment (wav2vec2 Persian) gives exact word times (`aligned.json`).
3. `build/cutmap.py`: finds every pause longer than 0.3 s and shortens it to 0.3 s (`cutmap.json`).
4. `build/build.py`: maps word times onto the cut timeline, builds captions (2–4 words per line, by meaning)
   and the scene plan (each visual is triggered by a spoken word), and writes `engine/timeline.js`.
5. `build/audio.py`: cut narration, SFX cue sheet, two music beds (drop on part 2), ducking, -14 LUFS / -1.5 dBTP.
6. `engine/index.html`: canvas engine with a deterministic `render(t)`. Background, palette, Persian RTL captions
   and all the components (cards, phone, chips, flow, agenda, 5-part tracker, YouTube grid, bars, counter, quote,
   subscribe, chapter rhombus, spark, line, flash).
7. `engine/render.js`: Playwright renders the frames in 4 parallel workers and pipes them into ffmpeg.

Stock clips go in `engine/clips/<id>/NNNN.jpg` (`build/extract.sh`, sources in `build/mk.py`). They are not
committed because of their size. Fonts (Vazirmatn, Lalezar, both OFL) go in `engine/fonts/`.

## Palette (v1, burgundy; v2 uses navy `#0F1E33` + gold `#F5B942` + cream `#F4F1EA`)
- burgundy `#6C151E` (gradient `#7A1824` → `#4C0E16`), 60 %
- cream text `#F7EEE4` and dark glass cards, 30 %
- gold `#F2B544` accent, 10 %
- grey `#B9A9AB` for "bad" options, green only for money
