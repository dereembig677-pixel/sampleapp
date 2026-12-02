---
name: story-reel-style
description: Reverse-engineered "creator story reel" editing style (Darius Cheong brief references 03–06 in video-references) — first-person hook line, voiceover story over a fast B-roll montage, mixed serif/grotesk/marker kinetic type with a red accent, tiny word-by-word captions, subtle digital push-ins, whip/motion-blur transitions, filmic grade. Use when cutting a viral 15–60 s reel/short from vlog, travel, lifestyle or founder raw footage, or when the user says "Darius style", "story reel", "like the inspo/references from the brief".
---

# Story-reel style (reverse-engineered from 4 references)

References: `.claude/skills/video-references/references/03…06-*.mp4` (watch the contact sheets first).
All numbers below were measured (ffmpeg scene detection, optical-flow zoom/pan per shot, EBU R128, Whisper word times).

## 1. The formula (all 4 references follow it)
1. **Hook = one first-person, contrarian or shocking sentence in the first 0–3 s**, spoken, with the keywords
   on screen as big type: "How the f*ck did I just turn 34?", "I f*cked off to Dubai 10 days ago and it changed
   everything", "She never opened Ads Manager… and did $20,000 in her first month", "I hate Bangkok."
   It contains a **number, a place or a confession** and opens a loop (why? how?).
2. **Reframe / twist (3–6 s)**: "I think it's time I re-introduced myself", "That's what I used to say".
3. **Story beats over B-roll**: voiceover continues while picture changes every beat; one idea per shot.
4. **Payoff line** + open ending (the refs stop mid-sentence at 15 s — the cut-off itself pulls people to the full reel).
Never start with a logo, a greeting or silence. First frame already has a face or the hook word.

## 2. Pace (cut rhythm)
| ref | format | avg shot | notes |
|---|---|---|---|
| 03 portrait high edit | 9:16 | **0.9 s** (15 cuts/15 s) | every shot a new location/outfit, VO continuous across cuts (jump-cut "continuity of thought") |
| 04 landscape story | 16:9 | hook 3.4 s → **0.3–0.5 s** montage (5–13 s) → 1.5–2.5 s story shots | three speeds: hook / hype montage / breathing story |
| 05 portrait story | 9:16 | 0.7 s at hook, then 1.3–3.3 s | sepia/B&W story inserts between talking head |
| 06 4:3 cinematic | 4:3 | **2.0 s** | slow doc pace, locked-off shots |
Rule: **cut on the word** (a new shot lands on the stressed word of each phrase), never mid-word; for 15–30 s
viral clips use ref 03/04 pace: 0.5–1.0 s shots, a "breath" shot of 1.5–2 s right after the hook payoff.

## 3. Camera motion & zoom graph
- Digital push-in on almost every static shot: **+2 % to +5 % over the shot** (measured zoom/s 1.01–1.05),
  linear-to-ease-out, centred on the face/eyes. Story slow push: **+18 % over 2 s** (ref 06), ease-in-out.
- Alternate direction between shots sometimes (slight pull-out −2…−3 %) so the motion never feels templated.
- Handheld/selfie footage keeps its natural movement — don't stabilise it flat; no fake camera shake.
- **Whip / speed transition** (ref 04 at 4.6 s): 3–5 frames of heavy directional motion blur + scale 1→1.3, used
  once or twice, on a hard musical hit. Car / movement shots carry it naturally.
- Graph shape for keyword punch-ins: 0 → 100 % in 4–6 frames with expo-out (cubic-bezier(.16,1,.3,1)),
  hold, no overshoot/bounce.

## 4. Typography system (three layers)
1. **Hook display type** (first 3 s only, 2–3 words at a time):
   - ref 03: tall **condensed serif** (Times/Playfair-like, tight tracking −2 %), off-white #F2EFE8 with a soft
     glow, ~11 % of frame width per glyph, **placed BEHIND the head** (person matte) at the top third;
     plus a tiny bold sans tag ("PLAY") as a design accent.
   - ref 04: **mixed pairing on one line**: serif numeral "10" + heavy grotesk "days" + small "ago" offset
     down-right; **red keyword** ("dubai" in red serif, "changed" in red heavy sans) with a small white
     sub-word under it ("everything."); a condensed heavy "10K"/"PIF" for numbers.
   - ref 05: **red handwritten marker** font ("she never opened / ads manager"), 2 sizes stacked.
   - ref 06: **red text colour-matched to a real red sign in the shot** ("I hate" above "Bangkok" sign) —
     type that belongs to the environment.
   Words appear **word by word exactly on the spoken word** (≤2 frames early), hard cut-on (no fade) or
   4-frame blur-in; previous words stay until the phrase ends, then the whole line cuts out with the shot.
2. **Captions** (rest of the video): very small (≈ 2.8–3.5 % of frame height), white, one to three words,
   centred on the chest / lower-middle (ref 03/04) or bottom letterbox italic (ref 06); serif in 03, bold sans
   in 04, red marker in 05. Soft shadow only, no boxes, no pills, no emoji.
3. **Emphasis numbers**: big, one per moment ("34", "$20,000", "10K"), centred on the face or a UI mockup.
Accent colour: **red #E0151B** (one accent only) + white/off-white. Never more than one red element at a time.

## 5. Picture / grade
- 03: natural phone colour, wide selfie lens. 04: warm daylight + saturated blue night. 05: **film-frame look**
  — rounded-corner vignette frame on black, B&W/sepia story B-roll vs teal/orange talking head.
  06: **filmic teal-green**, lifted blacks, soft highlight roll-off, 4:3.
- Keep one look per reel. For mixed sources, unify with a light grade + fine grain.

## 6. Graphics / inserts
- UI mockups that prove the claim (ref 05: phone with stacked Stripe "payment received" cards + big red total).
- Film-frame / projector border for "memory" shots. No other widgets.

## 7. Sound
- Integrated loudness **−14 LUFS** (measured −13.1…−14.5), true peak ≤ −1 dB.
- VO dominant and dry; music bed low and emotional (piano/ambient pad) under story, louder hit-driven bed under
  the hype montage; music drops out for the hook line or the confession line (silence = emphasis).
- Whoosh only on whip transitions; subtle riser into the payoff. Ambient sound of the B-roll (car, crowd)
  mixed low under VO.

### Sound design rules (user feedback: synthesized whooshes/sub hits were annoying)
- Never synthesize SFX. Use real library sounds: Mixkit SFX works from this container
  (`assets.mixkit.co/active_storage/sfx/<id>/<id>.wav`); Pixabay/Zapsplat block bots, Freesound needs a login.
- Sound only where it means something: a hit on the hook keyword, a woosh on 1-2 real transitions, a camera shutter on
  "camera", a click on "dropped out", airport/cabin/wind ambience under travel shots, applause on "a million views".
  No woosh on every cut, no sound on montage cuts.
- Align each one-shot by its measured peak (impacts/whooshes) or onset (clicks, shutters) to the word or cut.
- Levels: VO -16 LUFS (denoise, de-ess, ratio 2.5); music -20 LUFS normalised, EQ dip -5 dB at 2.5 kHz, ducked
  -9 dB under speech with a 250 ms smooth envelope; ambiences -32...-35 dBFS RMS; one-shots peak -10...-17 dBFS;
  final limiter + loudnorm -14 LUFS / TP -1.5.

## 8. Build recipe (this container)
1. Transcribe raw (faster-whisper, word timestamps). Pick the hook sentence first — it must stand alone.
2. Paper edit: hook (≤3 s) → twist → 3–6 story beats → payoff. Target 15 s or 30 s (±0.5 s).
3. Match B-roll to each beat literally (said "Dubai" → Dubai shot; said "money" → money shot).
4. Render graphics as transparent PNGs from an HTML canvas `render(t)` (Playwright) or PIL; composite with
   OpenCV/ffmpeg: push-ins, whip blur, type behind head (rembg/MediaPipe matte), captions.
5. Mix → −14 LUFS; export 1080×1920 H.264 High, 30 fps, AAC 192 k.
6. QC: first frame strong, every caption in sync (±1 frame), no text in the platform UI zones
   (top 250 px, bottom 480 px, right 160 px), no black/frozen frames.

## 9. Text placement rules (user feedback)
- **Never put text on a face.** Pipeline: pass 1 renders the cut at half size, detects faces every 2nd frame
  (MediaPipe BlazeFace + selfie-multiclass face-skin/hair components, boxes padded 3.5 % of width); then every
  text block is laid out **per shot segment**: try y (10 px steps) x five x positions near the designed spot,
  inside the safe zone, not colliding with other visible text, with zero face overlap.
- **Text behind the subject** (ref 03): big display words may overlap a head by up to ~12 % of their box; the head
  (face + hair mask, dilated + feathered) is composited over the text. Matte the head only, never the whole body,
  or the words disappear.
- Long lines auto-shrink to fit 930 px; captions get a soft dark halo so thin serif/italic stays readable on white.
- Close-ups where the face fills the frame leave no room for captions: swap the shot rather than hide the text.

## 10. Version recipes (one per reference)
| version | reference | text animation | grade / frame |
|---|---|---|---|
| mixed type hook | 04 | serif + condensed red keyword + small sans sub-word, blur-in 5 f | warm natural, whip blur |
| personal story | 03 | tall serif (Instrument Serif) hard-cut word by word, serif captions, big number/phrase behind head | warm natural, fast 0.8-1.5 s cuts |
| marker story | 05 | red Permanent Marker, two stacked sizes, list builds line by line | sepia film, rounded projector frame, grain |
| cinematic | 06 | small italic serif subtitles at the bottom (fade), one red sans word per beat placed in the scene | teal-green filmic, letterbox, slow 2 s shots |

## Weak points seen in the references (avoid)
- Captions in 03/04 are so small they are hard to read on a phone — go ~20 % bigger.
- 04 runs 66 s with a slow middle; for clipping keep the 0–15 s energy level.
- 05 hand-drawn red text sometimes over busy backgrounds — add a faint dark shadow.
