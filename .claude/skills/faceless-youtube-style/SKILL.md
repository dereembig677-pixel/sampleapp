---
name: faceless-youtube-style
description: The user's editing style for faceless long-form YouTube videos (16:9, Persian, business / personal development / explainer "vlog" videos built from a narration audio file with no footage of the speaker). Fixed brand background, conceptual motion graphics instead of subtitles, blur-in text, licensed B-roll in cards and full-screen breaks, sparse meaningful SFX, very quiet mood-based music, retention-first structure. Includes a reusable code pipeline (template/). Use whenever the user gives narration / voice-over for a YouTube video to edit, asks for a faceless YouTube video, "ویدیوی فیسلس", "یوتیوب بدون چهره", or says "like the business-structure video".
---

# Faceless YouTube editing style (long-form, 16:9)

Built and refined over five versions of the first project ("ساختار یه کسب‌وکار",
`output/faceless-business-structure-project/`, final `output/business-structure-v5.mp4`).
**This is a living document:** after every new faceless YouTube edit, add the user's feedback to the
*Feedback log* at the bottom and promote anything general into the rules above it.

Also load: `video-references` (standing preferences), `joseph-editing-style` (the motion vocabulary this style
borrows from), `graphic-design-principles` (pre-delivery checklist). Before the edit, still ask the CLAUDE.md
question about the Joseph style; for this format the answer so far has been "yes, on a fixed background".

---

## 1. Look

- **Fixed brand background for the whole video**; everything lives inside it (no cuts to raw full-frame
  footage except the deliberate full-screen breaks in §4).
  - Default palette (user approved for business / personal development): **deep navy `#0F1E33`**
    (gradient `#16294A` → `#0F1E33` → `#070F1B`), **gold accent `#F5B942`** (soft `#F9D58E`), **cream text
    `#F4F1EA`**, muted blue `#9FB8D9`, grey `#8C9AAD` for "bad/old" options, green only for money,
    red `#FF5A5F` only for the cross-out X. Ratio about 60 % background · 30 % cream + dark glass cards · 10 % gold.
  - If the user names a brand colour (e.g. `#6C151E` burgundy in v1), use it as the background instead.
- Background life: soft light blob, faint grid, slow diagonal streaks, a few floating outline shapes, vignette,
  film grain. Subtle; it must never compete with the content.
- Type: Vazirmatn (UI FD, Persian digits) for everything, Lalezar for the occasional key word. Correct RTL, ZWNJ.
  Text colours: cream/white + gold only.
- Dark glass cards (`rgba(8,18,32,.62)`, thin light stroke, 28 px radius, soft gold glow) for footage and UI.

## 2. Text

- **No reel-style subtitles.** Convey each idea *conceptually*: a motion graphic, B-roll, a diagram, or one key
  word/phrase. Text only where it adds meaning; never a wall of text (especially not in the hook).
- **Every text enters with a Gaussian blur that clears as it arrives** (~18 px → 0 with fade, ~0.5 s per word,
  timed to the spoken word). No blurred "ghost" words waiting on screen.
- On-screen labels must **match what the narrator actually says**. Never invent a chapter label the speaker
  doesn't say (v4 had a "بخش دوم" card that confused the user).
- When the voice asks a question over footage: **one big simple question above the footage**.
- A camera shot first, then the text arrives over it (not both at once).

## 3. Motion vocabulary (each idea gets a visual)

Map the sentence to a concept, not to its words. Proven mappings (all exist as engine components):

| Narration idea | Visual (component) |
|---|---|
| Scrolling social media / a video pops up | phone mockup feed with swipes, push-in (`phone`) |
| "Last year nothing, this year a Bugatti" | wallet icon crossed out (`iconpop`) + car card flying out of the phone (`card` `origin`) |
| excited / send to a friend / story | floating hearts (`hearts`), paper plane to an avatar (`plane`), story ring (`story`) |
| Honest moment / reality check | soft flash → B&W footage, full-screen, big question above (`flash`, `card full bw`, `kinetic`) |
| Make money | banknote rain + money footage (`rain`, `card full`) |
| A spark of motivation that dies | pure motion spark, no label (`spark`) |
| "Nothing behind it" | red X drawn over the footage (`card cross`) |
| A cut-off 15 s piece of a 3 h talk | timeline with a piece snipped out by scissors (`cutbar`) |
| Structure / foundation of a business | building: foundation, pillars, roof; foundation lights up (`blocks`) |
| Digital vs traditional business | living network around a laptop vs a grey shop (`network`) |
| "In this video, 3 things…" | **this same video inside a YouTube player** with chapter markers (`ytplayer`) |
| "It has 5 parts" | root that **branches into the parts one by one** (`branch`) + 5-step tracker (`tracker`) |
| YouTube thumbnail / title / homepage | rebuilt YouTube homepage: scroll, highlight, call-outs, cursor click, zoom (`ythome`) |
| Process / chain | flow of icons with arrows (`flow`), money in = bank notification (`notif`) |
| Split of money | bars with percentages (`bars`), labels never under the bars |
| Options / list | chips (`chips`), people options = cards side by side |
| Chapter | gold rhombus with number + title (`chapter`), soft riser into it |
| Subscribe ask | subscribe button with cursor click (`subscribe`) |

Motion rules:
- Ease-out entrances ≥ 0.7 s, exits ≥ 0.4 s, blur-to-sharp, no bounce/overshoot, no camera shake.
- **Nothing static:** text, chips, quotes and players get a slow push-in (4–7 %) over their life. QC with
  `freezedetect=n=0.003:d=2.5` must report nothing.
- **No two centre-stage elements at once**; the earlier one finishes leaving before the next arrives.
- **When the topic changes (a chapter), everything from the previous topic fades out.**
- **Framing:** footage fully inside the frame, ≥ 90 px margin; three cards side by side at x = 360 / 960 / 1560.
- No empty stage: gaps between visuals ≤ 4.5 s are bridged by holding the previous visual; empty moments
  > 0.6 s are reported by the build and fixed.

## 4. Footage

- Licensed stock only (Mixkit free licence so far; Pexels/Pixabay if the user uploads). **Not** Pinterest /
  Google Images (copyright-strike risk). Keep `CREDITS.txt` with every clip/track/SFX id.
- B-roll in rounded cards most of the time, plus **a full-screen footage shot every 30–40 s** as a pattern break
  (`card` with `full: true`: slow push, top/bottom gradients so text and the tracker stay readable).

## 5. Sound

- **Narration** is king: cut pauses > 0.3 s down to 0.3 s (CTC-aligned word times), 12 ms fades, ~1.05–1.06×
  speed with pitch kept (`atempo`). Remove stumbles, false starts and stray words that are not in the script
  (look for speech energy between aligned words: `REMOVE_RAW` in `build.py`). No dead pause between parts.
- **SFX only where they mean something** (~25–30 in a 5 min video): title hit, an object flying, the B&W moment,
  money, spark, cross-out, snip, agenda, chapters, clicks, final question. No SFX on every diagram or swipe.
  Soft: high-passed, low-passed, 30 ms fade-in, about −20 to −25 dB, ≥ 0.45 s apart. Chapters = reversed soft
  whoosh riser ending on a soft whoosh; the heavy trailer impact only for the opening title and the final question.
  The user prefers **Pixabay** SFX, but Pixabay blocks automated downloads; use Mixkit unless the user uploads files.
- **Music: copyright-free, very low, mood-based.** One bed per section, crossfaded (3 s in / 4 s out), each
  section loudness-matched (`loudnorm I=-18`) then about **30 dB under the voice** with gentle sidechain ducking.
  First project: Night Sky (hook) → Silent Descent (reality check) → Deep Urban (promise/agenda) → Skyline
  (main explanation) → Possible Dreams (final question/ending). Pick by the track's actual mood, not only its title.
- Master: −14 LUFS integrated, limiter at about −1 dBTP.

## 6. Retention structure (agreed with the user)

1. **Cold open (0–5 s): the promise first.** The narrator's "in this video…" line over fast flashes of the best
   visuals, then a title sting, then the story.
2. **Hook told with motion**, almost no words on screen for the first ~20 s.
3. **Reach the main content early** (by ~35 % of the runtime). Cut asides, repeated examples, disclaimers.
4. Pattern break every 5–10 s (new visual), full-screen footage every 30–40 s, a progress tracker in the main part.
5. Open loops where the script allows (needs narration lines from the user).
6. Ending: point to the next episode + subscribe; leave room for YouTube end-screen elements if the user wants.
7. After publishing, ask for the YouTube Studio audience-retention graph and recut from its dips.

## 7. Pipeline (template/)

`template/` holds the working code from the first project (copy it into a new `output/<project>/` folder):

1. `build/transcribe.py`: faster-whisper large-v3 (CPU int8) with a domain `initial_prompt`; re-run windows
   without VAD if Whisper drops lines. Correct the text by context into `script.json` (`[start, end, text]` per sentence).
2. `build/align.py`: CTC forced alignment, `jonatasgrosman/wav2vec2-large-xlsr-53-persian` → `aligned.json`.
3. `build/cutmap.py`: pauses → keep intervals (`-38 dB`, max pause 0.30 s) → `cutmap.json`.
4. `build/build.py`: pieces (cold open / part 1 / part 2), `REMOVE` (whole sentences), `REMOVE_RAW` (stumbles),
   `SPEED`, time mapping `M()`, helpers `S/E/W(key, seg, word)`, the **scene plan** (every visual triggered by a
   spoken word), post-rules (hold-extension, centre no-overlap, chapter clears stage, gap fill, gap report),
   music windows → `engine/timeline.js` + `edit_meta.json`. **The scene plan is the part to rewrite per video.**
5. `build/audio.py`: narration pieces placed sample-exactly with numpy (ffmpeg `adelay` inside `amix` proved
   unreliable), SFX cue sheet placed with numpy (a 30-input ffmpeg `amix` hung), music windows, final mix.
6. `engine/index.html`: canvas engine with deterministic async `render(t)` and all components above.
   `engine/render.js`: `node render.js <out> <workers> [s0] [s1] [step]` (Playwright, 4 workers, JPEG → x264
   CRF 17; `step > 1` writes stills for previews). A warm-up frame per worker avoids a blank first frame.
7. Stock: `build/mk.py video|sfx <queries>` (Mixkit search), `build/extract.sh` (clips → `engine/clips/<id>/NNNN.jpg`,
   ≤ 8 s at 30 fps). Fonts in `engine/fonts/` (OFL, may be committed; never commit licensed fonts).
8. QC before delivery: preview contact sheets (`node render.js ../prev 4 0 <dur> 75`), `blackdetect`,
   `freezedetect`, loudness, check every user timestamp. Delivery: two-pass x264 (~2–2.4 Mbps) so the file stays
   **under 100 MB** (GitHub limit); commit + push to the session branch; send with `SendUserFile`.
9. Render time: ~13–17 min for 5 min at 30 fps with 4 workers. Run it in the background; wait for notifications.

## 8. Packaging / SEO checklist (for title, description, tags)

- Title (Persian): the promise in plain words + one curiosity element, ≤ 60 characters visible; main keyword early.
- Thumbnail and title must match the first 10 seconds of the video.
- Description: first 2 lines repeat the promise with the main keywords (shown above "more"); then a short summary,
  **chapter timestamps** (first at 0:00, read them from the final timeline), a call to subscribe / next episode,
  credits line, 3 hashtags.
- Tags: main Persian keyword phrases, spelling variants (کسب و کار / کسب‌وکار / بیزینس), English equivalents,
  long-tail questions people search.

---

## Feedback log (add a new entry after every faceless YouTube edit)

### Project 1: "ساختار یه کسب‌وکار" (business structure), 5 versions
- **v1 → v2:** palette chosen by Claude (navy + gold); no full subtitles, convey ideas conceptually; music far too
  loud, use it only where needed; SFX too fast, make everything smooth; text enters with a Gaussian blur that
  clears; research what makes faceless YouTube attractive.
- **v2 → v3 (18 timestamped notes):** hook weak and text-heavy → explain with professional motion graphics; big
  simple question above footage; money motion on "make money"; spark as motion only; cross on footage; camera
  shot before text; show "a cut-off piece" with motion; conceptual graphics for "structure of a business" and
  "digital business"; "in this video, 3 things" = this video inside a YouTube player frame; remove a pause between
  the parts; 5 parts branch by branch; images must be inside the frame; previous motion fades on topic change;
  too static → build the YouTube UI section; fix the costs graphic text; SFX only where necessary; soft music
  throughout at very low volume.
- **v3 → v4 (retention pass, proposed by Claude, approved):** cold open with the promise, ~30 s shorter intro,
  1.06× narration, full-screen footage breaks, chapter risers, music change for the main part.
- **v4 → v5:** a "part two" card unrelated to the speaker's words → removed and replaced with a visual of what
  he says; a stumble and a stray word ("ei ki") in the narration → cut; SFX only where necessary; copyright-free
  music at low volume changing with the mood of each part.
