---
name: video-references
description: The user's saved reference videos for short-form editing style (vertical reels/Shorts), with breakdowns of each one and the user's standing style preferences. Use whenever editing a talking-head reel, YouTube Short, Instagram reel or Persian/Farsi short video for this user, or when they say "like the reference", "use my reference style", or ask for subtitles, motion graphics or B-roll in their style.
---

# Video style references

**Standing rule:** every new reference video the user gives must be saved here (see `CLAUDE.md` at the
repo root for the steps: numbered copy + contact sheet in `references/`, a breakdown section below, new
preferences added, commit and push).

Reference videos live in `references/` (each with a `.sheet.jpg` contact sheet, 2 frames/s).
Watch the relevant one (contact sheet + a few full-res frames) before designing an edit.
**Take inspiration, don't copy** — the user explicitly asked for this.

## The user's standing preferences (learned from feedback)
- **Text colours: white and yellow only** (yellow `#FFD60A`). No neon, no red/green/cyan text.
- **Respect the YouTube Shorts safe zone** (1080×1920): keep all text inside x 60–900, y 250–1420
  (clear of the header, right-hand action buttons, and the title/description area at the bottom).
- **Instagram Reels: use the Instagram safe zone** — text **centred on x=540**, inside x 120–960, y 270–1450
  (the user said text pushed to the left looked wrong). Ask which platform if unclear; Reels is the default for podcast clips.
- **Motion must look professional, not template-like**: blur-to-sharp reveals, expo ease-out,
  directional motion blur on moving elements. No springy/bouncy overshoot, no camera shake,
  no gimmick widgets (crack lines, X stamps, padlocks, power meters, thermometers, badges).
- **Subtitles must be exactly in sync.** For Persian, Whisper word timestamps are not accurate enough:
  transcribe with Whisper large-v3 (with a domain vocabulary `initial_prompt`), correct the text by
  context, then CTC force-align with `jonatasgrosman/wav2vec2-large-xlsr-53-persian`. Split subtitle
  lines by meaning (2–4 words), hide them during pauses.
- Listen to what the user literally asks for: "بکس/box" in a mechanic context = socket wrench, not boxing.
  Ask or check context before picking a pun-based interpretation. Car names/labels: use what the user says.
- Persian text: correct RTL, ZWNJ (half-space), Persian digits. User-provided fonts: Peyda (ExtraBold) for
  main text, Morabba (UltraLight) for light secondary text — fonts are licensed, never commit them.
- Never use Gemini / Nano Banana for any asset.
- **Exactly two fonts per video**, like the references: a clean sans (Inter) + an italic serif accent
  (Instrument Serif) for keywords in yellow. No third (mono) font.
- **Text animation must look pro, not amateur**: words appear exactly on their spoken onset, rising out of a mask
  with a short blur (≈0.22 s quint ease-out); the line grows from the centre; lines cut cleanly at the next line or at a
  scene cut (never linger onto the next shot). Big title moments (numbers, key nouns) as separate kinetic lockups.
- **Sound effects: good, popular ones from the internet** (Freesound CC0 sorted by downloads works from the container;
  Mixkit's generic whooshes were judged bad). Add a ducked music bed (Mixkit music works).
- **Minimal and soft (user, v3 feedback)**: nothing that tires the eye, easy for the brain to process, not complex.
  Calm phrase captions (whole 2–4-word phrase fades in, centred, in a soft dark pill; only the keyword turns yellow
  when spoken), soft crossfades instead of punch-ins, slow drifts, lifted blacks / soft contrast, one consistent warm
  grade, no gimmick HUDs, at most ~3 simple graphic ideas per reel, bright B-roll toned down.
- **Sound effects: very few** (the v2 mix was "too busy"): ~4 soft whooshes/sub on scene changes only, well under the voice.
- The user may supply background songs: pick the one whose energy sits outside the voice band (bass-heavy, steady),
  start it on a strong downbeat, duck ~7 dB under speech, keep it ~14 LU below the voice.
- **Always re-watch the reference videos before every edit** (contact sheet + a few seconds at 5 fps of the caption motion).
- **Never put text on the speaker's face or head** — text sits on the chest/table area. Verify automatically: detect faces
  on the rendered frames and check no opaque text pixels fall inside face boxes (+chin).
- **Must not look AI-edited**: prefer real assets (the guest's actual article/website screenshot, real logos) over generic
  UI cards; cut in host reaction shots; hard jump-cut punch-ins instead of animated zooms; captions like ref 08
  (1–3 words, key word bigger, small words stacked, line grows from the centre); yellow on 2–3 words per reel at most;
  no symmetrical template widgets, HUDs or progress-bar gimmicks.
- Deliver a version without music too, so a commercial song can be added from Instagram's library.
- **Endings must breathe (user: "the end was too fast")**: no speed-up on the last section; after the last line hold
  1.5–3 s on a reaction shot (host listening) with the last caption + a small comment prompt still on screen, like the
  references. Trim the hold so the music ends on a bar line for a clean loop.
- Only one thing to read at a time: hide captions while an on-screen document/card is up; captions groups ≥2 words;
  only nouns/numbers get the big size; punch-ins only on 3–4 key words (not on every cut).
- **Story first**: end on a payoff line that calls back to the hook (but not the identical sentence, so the loop doesn't
  repeat); the hook title must be a full thought with a subject ("Palantir can predict your next 50 years").
- **No stock/Pinterest B-roll that may itself be AI-generated** — prefer the podcast's own footage (other angles, host
  reaction shots found by scanning the episode) and real documents.
- **Crop each shot on the detected face automatically** (Haar frontal + profile incl. mirrored, restricted to the speakers'
  zone so background statues/posters are ignored), never from hand-guessed camera positions; check previews.
- Speed changes ramp in steps (1.08 → 1.04 → 1.0), never a sudden jump.
- **Attribute claims**: never state a guest's claim about a real company/person as fact in a title — quote it and name
  the speaker (e.g. a notification card "Professor Jiang: “Palantir can predict…”").
- **Glassy Apple-UI motion (user asked, v7)** — use only where it helps (hook card, document frame, CTA pill):
  real backdrop blur of the video under the panel (compositor blurs the frame inside the panel mask), light white
  tint, thin bright gradient edge, soft shadow, critically-damped spring (no overshoot); no brand logos/impersonation.
- **(v10, latest) NO motion on text — the blur/motion-blur text animations looked bad.** Text cuts on and off.
  Shot changes are plain cuts. No glass panels unless asked again.
- **Follow ONE reference style consistently** (user: "watch the Drive references and follow one style"). For podcast
  clips the chosen one is **reference 10**: small white bold subtitles (~46 px @1080, 1–3 words, y≈64% of height,
  static); explanation moments cut to a dark "stage" = the episode's own wide shot placed low with dark space above,
  big heavy italic serif statements (Playfair Display Black Italic with lining numerals: white first line + yellow
  glowing second line) that swap by cutting; a year/number counter for numbers; mono name strap with a thin bar;
  cooler, darker grade. Visuals are built in code — no user-made images needed.
- **The first 3–4 seconds must never be static**: text from frame 0, a visual change every ~1 s (words, punch-in,
  camera change), and the key hook word must stay up long enough to read (add a short beat if needed).
- Quote marks only for the speaker's exact words; paraphrases are attributed without quotes ("X says …").
- Deliver a designed cover image (face + attributed hook line) with every reel.
- UI SFX from the user's packs (references 13–15, extracted to `sfx/`): soft tick for list items, short click for big
  words, soft pop for cards/pills, airy whoosh on scene cuts, low hit on the hook and the payoff — quiet, ~15 events max.
- Podcast reels: cold-open on the strongest line, cut so the ending loops into the start, no fade-out, a comment prompt.
- Podcast → reel: find the strongest viral hook yourself, 30–40 s, sound effects from the internet, and move to a
  separate background with motion graphics whenever an idea needs explaining; B-roll from Pinterest first, then the web.

## 01-red-kinetic-talking-head.mp4 (9.7 s, 720×1280, English)
Talking head on a light grey seamless studio, one locked-off take; all variety comes from digital
zooms and motion graphics, a new graphic beat roughly every 1.5 s.
- Type hierarchy: small italic kicker line → huge extra-bold italic keyword (red gradient) → small tail word.
- Keyword text sits **behind the speaker's head** (matte), other words in front of the body.
- Motifs repeated as a system: red pixel squares, halftone dot rings, red pill labels, rounded photo
  cards with a red stroke; transitions: glowing light streak, zoom-blur exit, white flash, 1–2 frame
  inverted glitch flash.
- Keyword appears 2–6 frames *before* it is spoken. Music bed with heavy sub-bass, ~-14 LUFS.
- Weak points to avoid: broken first frame, typos, no CTA, abrupt ending.

## 02-persian-pill-subtitles-split-card.mp4 (90 s, 720×1280, Persian)
Persian talking head on a dark red-curtain set — **the user's preferred motion/subtitle feel**.
- Subtitles: short phrase (2–4 words) in a **dark rounded pill**, small white text, placed on the chest
  area mid-frame; blur-in reveal, quick and calm.
- Layout changes: B-roll shown in a **rounded card at the top** with thin light border and a small pill
  label (view count) at its bottom-left; the speaker stays visible below. Cards slide with motion blur.
- Title moments: heavy Persian bold text revealed word by word with blur, layered over photo-cutout
  collages; collage photos fly in with blur/glow and settle with a slow float.
- Overall: clean, restrained, every effect serves the story.

---
## Podcast-clip reference set (03–12), given together with a raw English podcast (Nov 2026)
The user's chosen style for **podcast → reel** work. Common DNA across the set:
dark, moody, cinematic podcast footage cropped to 9:16 (single speaker per frame, cut between cameras);
**small, clean white sans subtitles (2–4 words) at chest height**, word-by-word or phrase-by-phrase;
a few **keyword moments** where one word gets big/bold (or a script/serif font with glow);
**cutaways to a dedicated "stage" or plain background** where an idea is explained with motion graphics;
minimal effects, nothing cheesy; short logo/CTA outro.

### 03-pink-script-keyword-captions-podcast.mp4 (25 s, 720×1280)
Bright studio, one woman, punch-in on second half. Captions = single words, white medium sans, under the chin.
Key phrases stacked as a 3-level lockup (small sans + huge bold script keyword in magenta + small sans),
placed upper-right next to the head; blur/wipe in. Takeaway: the 3-level lockup for key phrases.
Weak: magenta script is busy and hard to read.

### 04-dark-podcast-white-explainer-cutaways.mp4 (30 s)
Dark interview (host + 17-year-old founder). Opening Q in mixed sizes ("How much **money** do you make?"),
white flash transition, "$1,000,000 per month" with money falling. **Cutaway to a white page**: Cal AI logo,
burger photo with "Calculating…" scanning frame, "this burger has **310** calories" counter — a mini product
explainer on a clean background, then back to the speaker. Phone mockups floating beside the speaker.
Outro: brand word with purple glow on black. Takeaway: explain the product/idea on its own clean background.

### 05-dual-cam-minimal-small-subtitles.mp4 (15 s)
Two singles cut on every line (reaction shots), tiny white subtitles, warm red diner set, no graphics.
Takeaway: reaction cutaways sell the moment; subtitles can be very small when the footage carries it.

### 06-landscape-keyword-hook-broll-ending.mp4 (10 s, 16:9) — same podcast as the user's raw footage
Hook question with a **lens-flare light leak** on the "?", subtitle words scaling up for the key word
("p*ssy" huge), then a B-roll montage (office meeting, photo studio, suits) to illustrate the answer.

### 07-landscape-two-cam-phrase-subtitles.mp4 (14 s, 16:9) — same podcast
Plain cut-between-two-cameras, small white phrase subtitles low-centre. The baseline treatment.

### 08-mixed-size-word-captions-number-pop.mp4 (39 s) — same channel
Captions one/two words at a time, **mixed sizes**: normal words medium, key nouns/numbers large & bold,
a dimmed grey "ghost" of the next word, numbers swap ("$20,000" → green "$80,000,000"), "4 hours / a night"
stacked. Camera alternates host/guest; punch-ins every few seconds; occasional zoom-blur transition.

### 09-dark-stage-glow-diagram-cutaways.mp4 (38 s)
Hook text on a **dark seamless "stage" with two tiny silhouettes at a glowing table** (wide shot), then a
**diagram on that stage**: a pyramid that fills from the bottom, a bracket marking "the line", red glow when
"you're f*cked". Speaker name lower-third in a mono font with a thin red vertical bar.
Takeaway: concept → one clean glowing diagram on a dark stage, built in sync with the words.

### 10-dark-stage-glowing-serif-statements.mp4 (37 s)
Same system: big **glowing italic serif** statements on the dark stage ("No Girlfriends. No Going Out.
No Nothing."), white word + coloured glow word, revenue counter "$7 million → $95 million", mono name tag.
Calm pacing, mostly speaker shots with small subtitles in between.

### 11-yellow-jacket-word-captions-logo-outro.mp4 (12 s)
Small word captions, one or two big bold words ("extremely", "incredibly", "it's a skill"), glowing logo
outro "Follow → Growth".

### 12-lime-glow-kinetic-ui-cards.mp4 (23 s)
Busier: lime glow keywords, strike-through on "Content", ring/focus circle around the face, REC viewfinder
frame, glassy UI alert cards ("what to say?"), icon tiles (PLAN / SHOOT / SCRIPT / EDIT / POST).
Takeaway: UI-card explanations; too many effects for the user's taste — borrow sparingly.

**Applying the set with the standing preferences:** the red/magenta/lime glows in these references become
**yellow `#FFD60A` glow** (white + yellow only). Use the dark-stage cutaway, small white subtitles,
mono name tag, mixed-size keyword captions, and a short outro.

## 13–15: sound-effect pack demos (given as the SFX source for v8, Nov 2026)
- **13-sfx-demo-phone-ui-highlighter** (13.5 s): phone mockup on grey seamless; % counter, book page with a pink
  highlighter sweep, chat bubbles stacking in with blur. Sounds: whoosh/riser, clicks, low boom, sparkle.
- **14-sfx-demo-premium-ui-sounds-blur-text** (15.6 s): red/black, waveform timeline; title words arrive with
  Gaussian + motion blur in Inter Display italic with pink glow. Sounds (no speech): 9 soft ticks, short clicks,
  bright 1 s whoosh, soft pops, low hits, airy whooshes — the cleanest source; extracted files are in `sfx/`.
- **15-sfx-demo-gold-kinetic-podcast** (11.8 s): talking head with gold kinetic keywords ("$30,000", "SELLING"),
  a cutaway to a 3D illustration; audio is mostly music/hits (no speech detected) — less usable as SFX.
