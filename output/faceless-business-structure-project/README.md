# Faceless video: "ساختار یه کسب‌وکار" (structure of a business)

Joseph editing style on a fixed brand background (v1 burgundy `#6C151E`, v2/v3 navy `#0F1E33` + gold), Persian, 1920×1080, 30 fps.

## Pipeline
1. `build/transcribe.py`: Whisper large-v3 on both narration files. Then corrected by context into `build/script.json`.
2. `build/align.py`: CTC forced alignment (wav2vec2 Persian) gives exact word times (`aligned.json`).
3. `build/cutmap.py`: finds every pause longer than 0.3 s and shortens it to 0.3 s (`cutmap.json`).
4. `build/build.py`: maps word times onto the cut timeline, builds captions (2–4 words per line, by meaning)
   and the scene plan (each visual is triggered by a spoken word), and writes `engine/timeline.js`.
5. `build/audio.py`: cut narration, a sparse SFX cue sheet (placed with numpy), one very soft looped music bed
   (about 30 dB under the voice, gentle ducking), -14 LUFS, limiter.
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

## v3 changes (from the user's timestamped notes on v2)
- Hook told with motion: phone feed with a push-in, clock, wallet icon, car flying out of the phone, hearts,
  share plane, story ring; the phone drops away at "گوشی رو می‌ذاری کنار".
- Big "یه سؤال ساده" question above B&W footage; banknote rain on "پول دربیار"; motion-only spark; red X over
  footage; camera shot first, then text; a 3-hour timeline with a 15 s piece snipped out.
- Conceptual diagrams: business structure (foundation, pillars, roof), digital network vs traditional shop,
  this video inside a YouTube player (chapters 1-2-3), root branching into the 5 parts, rebuilt YouTube homepage
  with cursor, call-outs for thumbnail/title and a click.
- Framing: side-by-side cards at x 360/960/1560. A chapter clears everything from the previous topic.
- Pause between part 1 and part 2 removed (`cutmap_v3.json` is written by `build.py`).
- Slow push-in on text, chips, quotes and the player so no shot sits still.
- New engine components: iconpop, hearts, plane, story, rain, cutbar, blocks, network, ytplayer, branch, ythome.

## v4 changes (retention pass)
- Cold open: the promise line ("in this video, 3 things...") plays first over fast flashes of the structure,
  the 5-part branch and money footage, then a title sting, then the story.
- Intro shortened by about 30 s (removed: the "comment money" influencer beat, "these talks are useless",
  and the "I'm not an expert in everything" aside). The main part now starts at 1:55 instead of 2:28.
- Narration 1.06x faster (pitch kept). Total 4:56.
- Full-screen footage roughly every 30-40 s (`full: true` cards) as pattern breaks.
- Reversed-whoosh riser into each chapter; music bed changes for part 2.
- Narration pieces are placed sample-exactly with numpy (`audio.py`); `build.py` writes the pieces into
  `edit_meta.json`. Fixed an invalid interval that shifted part 2 visuals ~0.3 s early in v3.

## v5 changes
- No "part two" chapter card at the start of part 2 (the speaker never says it): the building assembles and the
  foundation lights up as "پایه = ارزش" on «پایه‌ی کار ارزشه».
- Removed a stumble (part 2 raw 170.9–172.2 s) and a stray word (raw 176.4–177.85 s) that are not in the script
  (`REMOVE_RAW` in `build.py`).
- SFX trimmed to 26 meaningful cues; chapters use a soft riser + soft whoosh; the heavy impact is kept only for
  the opening title and the final question.
- Music by mood, all Mixkit free licence, each section loudness-matched and ~30 dB under the voice:
  Night Sky (hook) → Silent Descent (reality check) → Deep Urban (promise, agenda) → Skyline (5 parts)
  → Possible Dreams (final question, ending).
