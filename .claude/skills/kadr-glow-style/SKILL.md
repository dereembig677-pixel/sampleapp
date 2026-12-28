---
name: kadr-glow-style
description: Rulebook and working kit for the "Kadr" editing style (سبک کادر), reverse-engineered frame by frame from the user's reference video 25 (Persian question-and-answer reel by kadr_team - teal low-key set, dimmed question shots, glowing orange / red Persian keywords on the speaker's chest, app-icon badges that tumble in, one signature 2 Hz spring, negative-flash and exposure-pop cuts). Use when the user asks for "سبک کادر", "the Kadr style", "reference 25 style", "the font Q&A video style", or a Q&A / comparison / recommendation talking-head reel with this look. Fully independent style - never mix it with Joseph, Neon Glow (blue) or any other style.
---

# Kadr glow style (سبک کادر) - reference 25

Source: `video-references/references/25-kadr-persian-spring-glow-font-qa.mp4` (37.5 s, 720×1280, 25 fps).
Timeline, measurements and evidence: [`breakdown.md`](breakdown.md). Working code: [`kit/`](kit/).
Pixel values below are for **1080×1920**; frame counts are for **25 fps** (×1.2 for 30 fps).

**Independence rule:** use only this file for the look. Technical skills (transcript, matte, render, sound, QC) are fine.
Take the system, not the content: no reuse of the reference's footage, audio, wording or badges.

## 1. The idea in one paragraph
A fast interview: an off-screen voice asks, the expert answers. **Light tells you who is talking.** The question is a
dark, tight, still shot; the answer explodes to full exposure and a wider shot. Every sentence becomes a two- or
three-line block of glowing type on the speaker's dark hoodie, and **colour carries the verdict**: orange = the thing
itself, red = what is wrong with it, white = connecting words. Everything that enters obeys one and the same spring,
so 40+ graphic events in 37 s still feel like one hand made them.

## 2. Script shape (the style depends on it)
`Hook skit (4 s) → [Question → known answer → "but because…" → my recommendation → reason] × 3-5 → objection → CTA`

| Beat | Length | Screen text pattern |
|---|---|---|
| Question | 2.6 s, then shorter each round (1.7, 1.5, 1.4) | white «پیج…» + orange «…چی؟؟» + white line icon |
| Known answer | 1.0-1.6 s | white «ببین» + orange name + **green** badge |
| But | 1.1-1.7 s | white «ولی چون:» + **red** flaw |
| Recommendation | 1.8-2.7 s | white «پیشنهاد من:» + orange name + **orange-brown** badge + small white reason |
| Objection + CTA | 5 s | white question, then white-glow command with the comment keyword in red |

Works for any "which X for Y?" topic (fonts, phones, apps, treatments, products). If the script has no question/verdict
structure, say so and suggest another style.
**Form = content:** when the subject has its own look, show it in that look. In the reference every font name, and the
white line beside it, is set in that very font.

## 3. Picture
1. Set: dark teal wall, one warm practical lamp upper left, soft depth of field, speaker in a **plain dark top**.
   Grade teal shadows + natural warm skin; low key. No B-roll, no full-screen graphics.
2. `bottom_fade`: the frame sinks to black from ≈ 62 % of the height down, always on.
3. Two light states. **Question:** ≈ 50 % exposure, slightly desaturated, ramped down in 7 frames. **Answer:** full exposure.
4. Two shot sizes. Question tight: face ≈ 44 % of frame width. Answer: 29-34 %. Change the answer size every
   round (reference: 32 → 34 → 44 → 29 %) so the rounds do not look copied. The tight answer (round 3) drifts sideways
   slowly (≈ 65 px/s) instead of standing still. Others hold with an almost invisible creep.

## 4. Type
| Tier | Look | Size (1080 wide) |
|---|---|---|
| White line | Regular/Light Persian sans, pure white, soft dark shadow. Turns slightly pink-white and quieter when the colour word arrives | 72-90 px |
| Keyword | Black weight, flat orange `#F05A0B` (range `#E65D10`-`#F04D07`), thin dark edge right/below, wide orange bloom | 110-140 px (long lines 100) |
| Flaw | Same weight, red `#D5000A`, dirtier wide red bloom | 100-112 px |
| CTA | ExtraBold white with a strong white halo, one word `#F0604A` with red halo; the line above drops to ≈ 55 % | 90 px, or 72 px when the line would pass x 900 |

5. Block sits on the chest: x 100-900, y ≈ 860-1330 (inside the safe zone). White line on top, keyword directly under it with **almost no
   gap** (dots and descenders may touch), reason line under that. Ragged, never perfectly centred: the white line is
   shifted toward the side opposite the badge.
6. Every coloured line also does three things: (a) blurred black bed under it, which also hides prints on the clothes,
   (b) bloom, (c) **coloured light spilled over the whole chest** (about +15 levels in red). Without (c) it looks pasted on.
7. Stretch one short word per video or two with kashida (چـــــی، کلمـــه). Punctuation is part of the voice: «!!», «؟؟», «:», «…».
8. Text stays in front of the hands (no matte in the reference). It never touches the face.

## 5. Motion - one spring for everything (measured, not guessed)
`value(t) = target + A · sin(2π·2.0·t) · e^(−3.0·t)` after a 3-frame slide-in. Seven independent measurements gave
2.0 Hz and 3.0/s. First overshoot at +5-6 frames, second at +12, calm at about +25.

| Property | Overshoot |
|---|---|
| Y of a word | drops ≈ 54 px too low, then 25 px too high, 12, … (white lines half of that) |
| Line width (words breathe apart) | ± 22-30 %: long lines collapse first (`dir:"in"`), short keywords burst first (`dir:"out"`) |
| Badge / icon size | 0 → 100 % in 5 frames, then + 15 %, − 5 % |
| Badge / icon rotation | tumbles in (≈ −160° works, start angle not measurable), overshoots + 20°, − 8°, lands upright |

9. Entry is **word by word, right to left**, 1-2 frames apart, each word from blur + 0 opacity to sharp in 4-5 frames. The delay makes
   the line ripple like a wave: this ripple is the signature of the style.
10. No exit animation. The whole block **hard-cuts off** on the first word of the next phrase.
11. CTA words ignite: dark teal → mint → white over 7 frames, ~2 frames apart, collapsed spacing opening up, no vertical bob.
    (Second CTA line: olive-yellow → white.)
12. The first caption after the hook can ride on a thick red bar that slides up from below 3-4 frames before the words.

## 6. Badges and icons
- **Badge** = app icon: rounded square (radius 20 %), ≈ 160-190 px, glass gradient with a diagonal sheen, Latin name in white,
  dark gap, thin light outer ring, soft halo. **Green `#2F9079` = the common choice, orange-brown `#A85F38` = my pick.** Never swap them.
- It enters 1-3 frames **before** its word, from a dot near the keyword, and touches the block: top right, top left or
  overlapping one end of the word. Alternate the side.
- **Icon** (questions only): white line icon with a warm halo, 130-170 px, says who the question is about (heart-in-hand = medical,
  hangers = clothes shop, monogram = lifestyle, make-up bag = beauty).

## 7. Cuts (each has one job)
| Cut | Effect | Length | Kit |
|---|---|---|---|
| Hook opening and CTA start | defocus + yellow-green light leak from the bottom corners | 14-16 f | `light_leak` |
| First frames of the hook | only the front person flips to negative on every second frame | 8 f | `hook_strobe` (needs a matte) |
| Reframe inside the hook | whip push / pull with directional blur | 5-6 f | `_dir_blur` + scale |
| First question → answer | mosaic B&W → negative → edges → grey → B&W → colour | 7 f | `glitch_flash` |
| Later question → answer | exposure ×2 with motion blur, sinks back to normal (one of them a horizontal whip, no flash) | 8 f | `exposure_pop` |
| Answer → question | tinted soft frame → **negative** → flat grey → dark shot | 3-4 f | `negative_flash` |
| The recommendation word lands | whole composite, text included, smears vertically and drops | 7-9 f | `impact` |

Use `impact` on 2-3 of the recommendations, not all (the reference drops it in the last round).

## 8. Rhythm and sync
- One visual event about every 0.8 s; a new text block every 1.7 s; a cut every 2-5 s.
- Coloured words start **1 frame before** the voice (range −4…+3), white lines about 2 frames after. Never more than 4 frames late.
- Align Persian with the CTC script in `edit-video/toolkit/align.py`; Whisper's Persian word starts were up to 0.3 s early here.
- Leave the finished block on screen 0.8-1.4 s: the chaos is only in the first 0.3 s of each block.

## 9. Sound
- Music: a deep bass bed only (no drums found), starting with the first question; the hook has none, just one low boom on the whip.
- SFX on structure, not on every word: bright digital glitch (4-16 kHz) on each question/answer flash, the strongest hits on the recommendation impact,
  small click/pop on badges, soft leak whoosh at the CTA. All within 2 frames of the picture.
- Master −14 LUFS, true peak ≤ −1 dB (the reference clips at +1.0: do not copy that).

## 10. Using the kit
```bash
K=~/.claude/skills/kadr-glow-style/kit; export NODE_PATH=$(npm root -g)
node $K/render.js cues.json text.mov --fps=25                 # ProRes 4444 + alpha
node $K/render.js cues.json out.mp4 --over=graded.mp4         # burned in, keeps the audio
node $K/render.js cues.json --frames=dir                      # PNGs, for compositing with impact() on top
```
- `kit/example.json` shows all five block types (question with icon, green badge, red flaw, recommendation, CTA). Line fields: `role` white|key|crit|cta, `size`, `x`, `y` (baseline), `in`, `dir`, `stag`, `align`,
  `stretch`, `bob`, `dim`+`dimAt`; `*word` = red CTA word. Cue `badge` {label, kind: known|pick, x, y, size, in, fromX, fromY}; `icon` {path (100×100 box), x, y, size, in}.
- Check the text layer before compositing: `python3 -I ~/.claude/skills/edit-video/toolkit/safecheck.py dir 25`. Lines wider than ≈ 800 px at rest need a smaller size, because the
  overshoot widens them for a moment.
- Own fonts: `"fonts":[{"family":"Peyda","url":"file:///…/Peyda-Black.ttf","weight":900}]` and `"font":"Peyda"` on a line. Default is Estedad (open licence).
- `kit/footage_fx.py`: per-frame functions. Order: grade → `question_grade` → `bottom_fade` → cut effect → text → `impact`.
- The kit scales whole words for the breathing effect. The reference spaces single letters, which breaks Persian joins and turns the kashida into dashes.

## 11. Conflicts with the user's standing preferences
This look needs orange/red/green text and a visible overshoot; the user's defaults are white + yellow and no bounce.
A style the user names wins (MASTER WORKFLOW rules 1-2), so keep them when Kadr is requested. If they ask for "calmer", set `stretch` to 0.12 and `amp` to 0.4 before touching anything else.
Always kept: nothing on the face, safe zone, correct RTL / ZWNJ, exact sync.

## 12. Weak points of the reference to fix
«بین» instead of «ببین» in round 1; missing half-spaces (پیج های، میکنن); long lines and the CTA run to x ≈ 980 (into the button column: stay ≤ 900);
white text over a moving hand is hard to read (move the block or matte the hand); «ANJOMAN» hidden by its own word; red on dark grey is weak at phone size (lift it to `#F0141E`);
strobing negative frames in the first 0.3 s (photosensitivity: use one negative frame if in doubt); audio clips; ends on a moving hand with no last beat.

## 13. Check before delivery
Question darker than answer? · green/brown badges mean the right thing? · red only for flaws (and the CTA keyword)? · light spill under every coloured line? · all entrances share the spring? ·
blocks cut off clean on the next phrase? · nothing on the face, x ≤ 900? · impact applied above the text? · peak ≤ −1 dB?
