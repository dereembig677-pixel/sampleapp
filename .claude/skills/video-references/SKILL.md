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
  **Exception - Joseph editing style:** text is **white + blue** (blue highlights), not yellow.
- **Respect the YouTube Shorts safe zone** (1080×1920): keep all text inside x 60–900, y 250–1420
  (clear of the header, right-hand action buttons, and the title/description area at the bottom).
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
- **"Use the video's own colour palette"** = sample the palette from the footage being edited (k-means on
  frames) and build the graphics from it (its darks, neutrals, and its most characteristic hue as the
  accent) instead of the reference's colours. Report the swatches used.
- **Car-dealer client (car reels, «تجارت خودرو خسروانی» brand context):** current chosen look = **reference 23
  style with the footage's own palette** (v2 car-expo edit). Write on-screen text in the client's own
  narration voice (see ref 24): casual spoken Persian, exact spec numbers, superlatives, question CTA.
- **Car-dealer client B-roll montage (ref 25):** in a car review, gather the B-roll into ONE rhythmic montage
  block (~10 s, 16 beats) placed near the middle, at a natural narrative hook (e.g. right after «از نزدیک
  ببینیدش»). Narration pauses there; the montage carries a beat bed and whooshes locked to its cuts. Fix
  speaker mistakes by cutting the flubbed take, and make logo shots "flash" with a light sweep/glint.
  **Don't change the footage colour in a montage** (no moody re-grade): keep the same neutral treatment
  as the rest of the video. "Closer to the reference" = copy its cut points frame-for-frame and use the
  reference's own music + sound design (its audio track), so every cut lands on its hits.
- **Reference 22 is NOT Joseph style.** When the user asks for the ref-22 look ("red neon armchair"
  style), do not load or mix in `joseph-editing-style` rules — use the ref-22 breakdown below.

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

## 03-blue-premium-reel-five-keys.mp4 - Joseph editing style (53 s, 1080×1920 upscaled crop, English)
The finished "Getting Hired" reel from Joseph's tutorial "How to Edit Premium Instagram Reels Using
ONLY Claude" (cropped out of the 16:9 video, 15:49–16:42). Also saved: the whole tutorial
`03-…tutorial-720p.mp4` (18:22) + its English `.srt`. Full rulebook distilled into the
**`joseph-editing-style`** skill ("سبک ادیت جوزپ") (with the source PDF breakdown) - read that for exact values.
- Format: dark moody A-roll (slatted wall, plant, blue/purple practicals) alternating ~50/50 with
  full-screen blue scenes (`#609FE3` top → `#2976C7` bottom, diagonal light streaks, faint grid).
- Captions: centred at y ≈ 1180, two fonts (geometric sans + Garamond italic for one special word),
  small regular + bold key phrase, tight leading; word-by-word pop+fade+blur (~6 frames per word);
  the lower 40 % of the A-roll is progressively blurred/darkened behind them.
- Chapters: cyan-blue rhombus (`#1B8EC4`→`#23A1D2`, thin light stroke, white number), 1-2-3 pop in a
  row at y ≈ 1425 with a 5-frame stagger, re-used with the chapter title.
- UI pop-ups triggered by the script: Stripe "+$1,500.00" frosted notification, Instagram profile,
  blueprint-grid bar chart, quote card with cut-out portrait, orbiting user icons, recap chips +
  stacked message notifications.
- Transitions: out-of-screen zoom into a rounded card on blue and pans between cards with arrows;
  white flash → B&W tight close-up for the "problem" line; showcase cards above the speaker's head.
- Sound: an SFX on nearly every visual event (164 cues in 51 s), music drop on chapter 1, music
  17–22 dB under the voice. Measured loudness of this copy: -16.5 LUFS.
- Weak points: springy overshoot and green/blue text clash with this user's white+yellow / no-bounce
  preferences; text sometimes small for phone viewing; very dense SFX can feel busy; ends abruptly
  with no CTA.

## 22-persian-red-neon-armchair-kinetic-cta.mp4 - NOT Joseph style (21 s, 720×1280 25 fps, Persian)
Persian brand/agency promo ("custom content for your brand"): one speaker in a cream bouclé armchair,
dark green panelled library set, warm tungsten practicals, wooden floor. ~-14 LUFS, LRA 2.8 (dense,
voice + soft bed). The user wants this style learned in full **without Joseph**.

**Storytelling (problem → reframe → goal → question → solution → CTA, a beat every ~2–3 s):**
0–3 s hook question «چرا بعضی برندها در اینستاگرام بیشتر دیده می‌شوند؟» → 3.5–7 s reframe «راز آن محتوای خوب
نیست / بلکه محتوای حرفه‌ای است» → 7–9 s «هدف ما ساخت یک ویدیو نیست!» → 9.5–12 s «هدف ما … که **برند** شما
دیده شود» → 12–16 s «آیا وقت آن نرسیده که برند شما **متفاوت دیده شود**» → 16.5–19 s «پس برای ساخت محتوای
اختصاصی برندتان» → 19–21 s CTA «همین حالا با ما در ارتباط شوید…». Each beat opens with a one-word
question/connector word (چرا / راز / بلکه / هدف ما / آیا / پس / همین حالا) as the visual anchor.

**Shots / camera:** a single take cut into 3 framings — wide (full chair + floor), medium (waist-up,
digital punch-in), and a profile/side close-up (7–8.5 s, likely a second camera) for the "not just a
video" line. Every cut is hidden inside a transition; slow continuous push-in on each shot.

**Typography system (the core of the style):**
- **Hero word**: one short word, huge (~1/3 frame width), heavy rounded Persian display weight, **red
  neon** (`#FF2A2A`-ish fill with a soft red outer glow / bloom, sometimes a white-hot core); sits top
  third, beside the head (right side when the speaker is left/centre).
- **Support lines**: 2–4 tiny light-weight white lines stacked under/beside the hero word, right-aligned,
  wide letter-spacing (kashida-stretched, e.g. «برنـــد تـــان», «نیســـت»). Big/small contrast ≈ 6:1.
- **Thin accent rules**: hairline white bar beside a small kicker («راز آن ——») and a thin red underline
  bar under «هدف ما».
- **Keyword highlight inside a white line**: one word swapped to red («که **برند** شما دیده شود»).
- **Marker highlight**: orange/amber text on a soft orange highlighter band («متفاوت دیده شود»), placed
  on the chest — the one "subtitle-like" low-position caption. Orange also used for 1–2 lower lines.
- Text depth: hero word goes **behind the head/body** (matte) in medium shots («محصول خوب»).

**Text motion:**
- Letter/stroke **write-on** for hero words (چرا builds stroke by stroke, glow flares then settles).
- **Horizontal wipe/slide with motion blur** for red hero lines (محصول خوب slides in from the left edge,
  stretched kashida trails), exits by sliding out the same way.
- Small lines: soft **blur + fade, staggered per line** (~3–4 frames apart); on exit they dissolve/
  scramble out letter by letter.
- «بلکه» enters below then **swaps places** with the line above it (position flip) — a playful re-layout.
- CTA «همین حالا» glitches/flickers in red with an RGB-ish jitter, then the line under it types on.

**Motion graphics / effects:**
- **Intro**: frame starts as a **warped/bent page** (fisheye/cylindrical curl with black around), the video
  unbends into full frame within ~0.5 s; the bottom edge stays a black curved mask for the first ~2.8 s.
- **Glowing circle**: big warm-orange semi-transparent disc behind the speaker's head with a **white neon
  ring drawing around it** (stroke write-on, bright leading tip) for the hook — a spotlight/halo.
- **Light streak**: a gold/amber curved light ribbon sweeps across the frame (4.3–4.8 s) as a beat accent.
- **Neon outline stars**: white star outline top-left and orange star outline bottom-right, slowly
  rotating/drifting in corners during the «هدف ما» section — decorative frame dressing, then fade out.
- **Practical bloom**: the ceiling lamp in the profile shot gets a big glow; warm orange light leaks and
  floor reflections are graded up.
- Grade: dark teal-green shadows, warm skin and wood, slightly desaturated mids; vignette.

**Transitions (each one different, 0.2–0.4 s):**
fast **whip pan / horizontal motion blur** (3 s, 16 s) · **zoom-through to the shoulder** with heavy
blur into the next shot (8.5 s) · **pink-magenta light-leak / gradient flash** sweep (11.3 s) · hard
punch-in cut from wide to medium · warped intro unbend. Transitions land on the beat-start words.

**Sound:** steady music bed under voice, whooshes on whip/zoom transitions, shimmer/riser on the light
streak and the ring draw-on (inferred from the visual hits; loudness -14 LUFS integrated).

**How to apply (our version):** one hero word per beat in neon + tiny stretched support lines; rotate
2–3 framings of one take; use a different short transition per beat; keep the circle/ring and streak as
the "signature" accents. **Keep the user's colour rule in mind**: the reference uses red/orange text;
ask whether to keep red neon for this style or map it to yellow `#FFD60A`.

**Weak points to avoid:** text sometimes too small/thin to read on a phone (support lines ~14 px at
720 p); hero text sits near the top edge (outside the Shorts safe zone, y < 250 at 1080×1920); the
orange marker caption is low-contrast; the black curved mask lingers too long in the intro; star
outlines are a bit decorative/template-like; the CTA is cut off abruptly at the end with no hold.

## 23-arabic-warm-glass-ui-pills-countup.mp4 - NOT Joseph style (17.3 s, 720×1280 30 fps, Arabic)
Arabic talking head (woman in black suit, cream armchair, dark warm-brown studio with plants and
practicals). Personal-brand promo ("after 20 years in medicine… your expertise deserves a name that
lives online"). -14.5 LUFS, LRA 3, voice + soft bed. Look = **premium warm "glass UI"**: every graphic is a
clean interface element (counter, pill, glass card, badge, wheel, tag), palette strictly
**orange/peach gradient + cream white + dark brown**.

**Structure / pacing:** a new graphic idea every ~2–3 s, 7 distinct devices in 17 s, never two of the same
type in a row. Framing alternates **wide (full chair)** and **medium/close (punch-in cut)** on each beat;
hard cuts, one inverted flash.

**Devices (in order):**
1. **Count-up number** (0:00–0:05): "2 → 20" counts up in a big rounded bold numeral with peach→cream
   vertical gradient + soft glow; a small 2-line stacked label beside it («بعد / سنة»). Behind the speaker's
   head a **segmented radial dial** (thin concentric arcs + a thick wedge) sweeps open, then fades.
2. **White pill caption with badge** (1.0 s): white rounded pill, heavy dark text («الطـب» with kashida),
   wrapped by a translucent **glass outer pill (double outline)**; a small **round orange badge with a white
   icon (+)** sits on the pill's top edge. Text wipes in RTL inside the pill.
3. **Glass collage** (1.5–4.8 s): semi-transparent photo cards (B-roll stills) tile the top half behind
   the speaker (person stays in front via matte); **tall glass cards with vertical rotated big text**
   («معلومات», «مدرسة») slide up from the bottom corners, rounded top corner, frosted blur.
4. **Inverted negative flash** (4.8 s, 2–3 frames, cyan-tinted negative) as the transition.
5. **Thin glowing word** (5.0–7.4 s): huge ultra-light weight word stretched with kashida («طريقـــــة»),
   white with soft glow, written on; tiny **bold** sublines pop at its two ends («بالتفكير», «بالتشخيص»);
   a thin arc line hugs the word's end.
6. **Bold gradient keyword** (7.5–10.3 s): «مواقـــف» heavy, orange gradient, long kashida bar acting as an
   underline, small white subline under it («علمتك اشياء»), placed mid-frame beside the speaker.
7. **Rotating half-wheel** (9.0–10.4 s): big orange circle rises from the bottom edge, **curved text runs
   around its rim and rotates** («ما بتنعطا بالكتب»), a white line icon (open book) in the centre.
8. **Expanding pill subtitle** (10.6–13.4 s): white pill at chest, dark text types in; the pill then grows to
   add a second small grey line. **Thin decorative circle outlines** (huge, partly off-frame) drift in corners.
9. **Accent tag bubble** (13.5–15 s): small orange rectangle with a speech tail, grows from a point, then
   shows an Instagram icon + handle — the CTA.
10. **Ending lockup** (15–17.3 s): thin glowing «خبرتـــك» → bold peach «لاســـم» with small white
   «بيعيش» above and «اونلاين» below; holds to the end.

**Motion:** expo/back-out eases, short (0.3–0.5 s); counters tick; wipes RTL; cards slide with slight blur;
glass blur on cards; nothing bounces hard. Elements exit fast (0.2 s fade/scale) right before the next beat.
**Typography:** one rounded geometric family in two extremes, Thin (glow words) and Black (pills,
keywords), with kashida stretching as a signature.

**Weak points to avoid:** the collage + vertical cards get busy and cover the face area edges; the orange
tag text is tiny; the inverted flash is harsh; dial and pill appear simultaneously at the start (two focal points).

## 24-client-car-review-narration-sample.mp4 - previous edit for the car-dealer client (NARRATION reference, 2:44, 720×1280)
Given by the user "so you can see the narration" of this client; **not a style to copy** (the user keeps the
ref-23 style). Maybach GLS 600 walkaround review, outdoors in a tree-lined lot, presenter (beard, vest) on
camera ~35 % of the time, the rest detail B-roll of exactly what he is naming. Raw Whisper transcript saved
next to it (`.whisper-raw.fa.txt`; many words mis-heard, corrected list below). -14 LUFS.

**Narration structure (reuse this arc for the client's reels):**
1. **Hook in one line over a logo close-up** (0–3 s): «هر جای این لوگو رو دیدید، بدونید مایباخ اینجاست».
2. **Positioning claim**: «این لوکس‌ترین شاسی‌بلند … که تو ایران پلاک ملی هست».
3. **Spec run, numbers first** (14–33 s): «هشت سیلندر، چهار لیتری، توین توربو / ۵۵۰ اسب بخار و ۷۳۰ نیوتن‌متر
   گشتاور / مایلد هیبرید ۴۸ ولتی / طول ۵۲۰۵ میلی‌متر، فاصله محورها ۳۱۳۵ / رینگ ۲۳ اینچ».
4. **Show-don't-tell feature moment** with a direct order to the viewer: «ریکاوری مود — نگاه کنید چی میشه، ببینید».
5. **Cabin tour, feature by feature** (one short sentence per feature, each matched by a cut to that detail):
   چرم و چوب، کلاستر یک‌تیکه، شیفترهای پشت فرمون، هداپ دیسپلی، Burmester با ۱۳ بلندگو.
6. **Turn / "the real story"**: «اما من اصل داستان رو اینجا نمی‌بینم، بیایید … عقب رو نشونتون بدم»
   → «اصل داستان ردیف عقبه، این ماشین در اصل چهارنفره، فرست‌کلاسه».
7. Rear-seat feature list (VIP seats with cooling/heating/massage, 2 monitors, panorama roof, ambient light,
   fridge, heated/cooled cup holders, electric blinds, memory) → electric running boards → boot (fridge,
   carpet, ride-height button, soft-close).
8. **Closing claim + question CTA**: «این جزو گرون‌ترین شاسی‌بلندهای بازار ایرانه» → «نظرتون درموردش چیه؟».

**Voice / wording:** casual spoken Tehrani Persian (داره، میشه، نشونتون بدم، ها), first person, enthusiastic
superlatives (خفن‌ترین، فوق‌العاده، واقعاً عالیه، پت و پهن), direct address (نگاه کنید، ببینید، شما اینجا … دارید),
English model/tech names kept in Latin (GLS 600, Burmester, Recovery Mode, Head-up Display).
Whisper mis-hears for this client: میواخ→مایباخ، جیلسه شیستده مونه→GLS 600، هیچ سیلند→هشت سیلندر،
عصب و بخوار→اسب بخار، نیوتومتر→نیوتن‌متر، مایتیبرید→مایلد هیبرید، محفر→محور، بیس و سه→بیست و سه،
فیلس کلاس→فرست کلاس، کابپولر→کاپ‌هولدر، ترده→پرده، شرم→چرم، جزب گیرون→جزو گرون‌ترین. Use these in the
Whisper `initial_prompt` for this client.

**How the old edit visualised it (for content mapping only):** every spoken feature gets (a) a cut to that
detail and (b) a 1–2-line caption quoting the words; spec numbers as a stacked list over the engine; a
dimension line with "5200 mm" under a side profile; logo pop-ins; channel handle tag at the bottom; ending
question as a caption. Weak points: generic captions low in the frame, serif spec font clashes, long
static presenter shots (100–127 s) with no graphic beats, no visual hook beyond the logo.

**Apply in ref-23 style:** spec numbers → count-up counters with stacked label; feature list → white pills
with badge icon (one per feature); "real story" turn → thin glowing stretched word; dimensions → glass card
with a measured line; price/positioning claim → bold keyword; CTA question → accent tag bubble.

## 25-broll-car-montage-rhythm.mp4 - luxury-car B-roll beat montage (10.5 s, 720×1280 30 fps, music only)
Reference for **how to cut B-roll into a rhythmic montage** (user: "do it on the B-rolls you have, put them
together in one place in the middle of the main video, with rhythm and tempo").
- **Content:** Rolls-Royce/Bentley in a dark showroom: details (Spirit of Ecstasy, badges, grille, wheels,
  starlight headliner, cream seats, steering wheel, console knob) intercut with wide hero shots.
- **No text, no narration.** Music bed with a steady pulse ≈97 BPM (onsets every ~0.61 s from 1.9 s);
  ~2 s build, then the drop at ~2.5 s; −14 LUFS.
- **Cutting:** ~20–25 shots. Cuts land on the beat, with half-beat double cuts on details (0.3 s),
  1-beat shots (0.6 s) for most, a longer 1.2–2 s hold for the opening and the final hero shot.
- **Transitions:** whip pans with heavy directional motion blur (2–4 frames), lens-twirl/swirl warps
  with zoom blur, Dutch-angle roll rotations (±10–15°) in and out, zoom punch-ins on the beat.
  Shots are almost never static: push-ins, roll, and speed ramps (fast into the cut, slow-mo on the hold).
- **Grade:** dark and moody: crushed blacks, highlights rolled off, slightly desaturated, cool/teal
  shadows with warm highlights, strong vignette, light grain.
- **Weak points:** some twirls are over-strong and smear the subject; very little air — fine for 10 s.
- **v2 (accepted direction, `montage2.py`):** 27 shots on the reference's exact cut frames
  (0,14,28,38,47,60,72,94,103,112,121,139,149,166,176,185,194,203,222,239,249,259,268,277,286,295 → 316),
  reference audio used as the bed, footage colour untouched (review's neutral LUT + light vignette).
- **v1 (rejected: re-graded colour, synthesised music) (car3 project, `montage.py` + `music.py`):** 16-beat grid at 97 BPM, shot list
  (clip, in, speed, beats, transition, zoom/roll), OpenCV whip/twirl/rot/punch on ±3 frames around
  cuts, the LUT grade above, synthesised beat (kick/clap/hats/sub drop/pad) + whooshes and hits at
  the exact cut times, inserted after «از نزدیک ببینیدش» with the narration paused.

## 04–21 - Joseph's 18 reference reels (Joseph editing style)
720×1280, 30 fps, 43–122 s each, English talking-head promos and explainers by the creator of reference 03.
Studied frame by frame per the PDF method. Full per-video breakdowns, timelines, measured values and weak
points are in `joseph-editing-style/breakdowns/`; every animation is in `joseph-editing-style/lookbook/`.
The combined rules are in `joseph-editing-style/SKILL.md` section 9. Headline findings:
- The accent colour follows the set lighting (red, green, purple or blue); money is always green.
- Two caption tiers: designed interlock blocks on key lines, plain hard-cut captions elsewhere;
  centred at y≈1000–1120.
- Plain ease-out grows from the mic or hand, no overshoot. Full-screen share is 0–30 %.

| ref | file | breakdown |
|---|---|---|
| 04 | `04-joseph-red-set-three-things-captions.mp4` | [breakdown](../joseph-editing-style/breakdowns/01-red-set-three-things-captions.md) |
| 05 | `05-joseph-green-set-viral-editor-steps.mp4` | [breakdown](../joseph-editing-style/breakdowns/02-green-set-viral-editor-steps.md) |
| 06 | `06-joseph-purple-student-success-story.mp4` | [breakdown](../joseph-editing-style/breakdowns/03-purple-student-success-story.md) |
| 07 | `07-joseph-blue-set-ai-replace-editors.mp4` | [breakdown](../joseph-editing-style/breakdowns/04-blue-set-ai-replace-editors.md) |
| 08 | `08-joseph-cream-split-circle-tracker.mp4` | [breakdown](../joseph-editing-style/breakdowns/05-cream-split-circle-tracker.md) |
| 09 | `09-joseph-blue-set-personal-branding.mp4` | [breakdown](../joseph-editing-style/breakdowns/06-blue-set-personal-branding.md) |
| 10 | `10-joseph-blue-set-3k-case-study.mp4` | [breakdown](../joseph-editing-style/breakdowns/07-blue-set-3k-case-study.md) |
| 11 | `11-joseph-blue-set-design-in-60s.mp4` | [breakdown](../joseph-editing-style/breakdowns/08-blue-set-design-in-60s.md) |
| 12 | `12-joseph-green-price-lifetime-offer.mp4` | [breakdown](../joseph-editing-style/breakdowns/09-green-price-lifetime-offer.md) |
| 13 | `13-joseph-blue-set-zahir-story.mp4` | [breakdown](../joseph-editing-style/breakdowns/10-blue-set-zahir-story.md) |
| 14 | `14-joseph-blue-set-three-reasons-282k.mp4` | [breakdown](../joseph-editing-style/breakdowns/11-blue-set-three-reasons-282k.md) |
| 15 | `15-joseph-blue-gradient-personal-branding.mp4` | [breakdown](../joseph-editing-style/breakdowns/12-blue-gradient-personal-branding.md) |
| 16 | `16-joseph-blue-claude-skill-training.mp4` | [breakdown](../joseph-editing-style/breakdowns/13-blue-claude-skill-training.md) |
| 17 | `17-joseph-blue-video-engineering-thesis.mp4` | [breakdown](../joseph-editing-style/breakdowns/14-blue-video-engineering-thesis.md) |
| 18 | `18-joseph-ultimate-editors-closing-offer.mp4` | [breakdown](../joseph-editing-style/breakdowns/15-ultimate-editors-closing-offer.md) |
| 19 | `19-joseph-claude-replicates-my-style.mp4` | [breakdown](../joseph-editing-style/breakdowns/16-claude-replicates-my-style.md) |
| 20 | `20-joseph-282k-secret-program-offer.mp4` | [breakdown](../joseph-editing-style/breakdowns/17-282k-secret-program-offer.md) |
| 21 | `21-joseph-purple-set-guarantee-plan.mp4` | [breakdown](../joseph-editing-style/breakdowns/18-purple-set-guarantee-plan.md) |
