---
name: persian-text-styles
description: Library of 12 After-Effects-style animated text styles for Persian/Arabic (RTL) Instagram Reels and Shorts — blur-to-sharp words, dark pill subtitles, marker highlight, karaoke active word, masked rise, kicker/keyword/tail, outline→fill, retro Lalezar poster, RTL typewriter, Persian-digit counter, light sweep, line split. Code lives in output/persian-text-styles/ (canvas, deterministic, renders to MP4 or transparent ProRes 4444). Use for any Persian/Arabic title, caption or kinetic-text request.
---

# Persian / Arabic reel text styles

Project: `output/persian-text-styles/` · `gfx.html` (all styles) · `render.js` (frames) · showcase `output/persian-text-styles.mp4`.

## Use
```bash
cd output/persian-text-styles
node render.js /tmp/fr 30 0 1                 # full showcase, then: ffmpeg -framerate 30 -i /tmp/fr/%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
node render.js /tmp/al 30 0 1 --alpha=2       # style #3 alone, transparent → ffmpeg ... -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le x.mov
node render.js /tmp/st 30 0 1 --times=1.2,4   # quick stills
```
Workers: run `node render.js <dir> 30 i 4` for i=0..3 in parallel. Each style is an entry in `STYLES`
(`{fa, en, dur, mb, draw(ctx,t)}`); change the sample text in its `draw`. `*word` in `W_('...')` = yellow key word.

## The 12 styles (index for --alpha)
0 محو به وضوح blur-to-sharp words · 1 کپسول زیرنویس dark pill subtitle · 2 ماژیک هایلایت marker wipe (R→L, text turns ink) ·
3 کلمه‌به‌کلمه karaoke active word · 4 بالا آمدن از ماسک masked rise + motion blur · 5 سلسله‌مراتب تیتر kicker/keyword/tail ·
6 دورخط به پُر outline→fill wipe · 7 پوستر لاله‌زار retro Iranian film-poster extrude · 8 تایپ راست‌به‌چپ RTL typewriter + caret ·
9 شمارنده عدد Persian-digit count-up (٬ separator) · 10 عبور نور light sweep · 11 تقسیم با خط line split reveal.

## Rules learned from research (why it is built this way)
- **Never split Persian/Arabic into separate letters** for animation: per-character AE presets (Typewriter,
  Fade Up Characters) break the letter joins and run LTR. Animate by **word**, by **line**, or with **masks /
  clip wipes** that move right→left. The typewriter draws growing substrings so letters re-shape as typed.
- Wipes, sweeps, karaoke order, caret position all run **right → left**.
- No letter-spacing on Persian; ZWNJ (نیم‌فاصله) kept inside words (`حرفه‌ای`, `می‌کنه`); Persian digits.
- House look (user prefs): white + yellow `#FFD60A` only, expo ease-out, blur-to-sharp, motion blur via
  sub-frame samples (`mb`), no overshoot/bounce, text centred on x=480 inside the Shorts safe zone.
- Fonts: `BOLD`/`SEMI`/`LIGHT` try licensed Peyda ExtraBold / Peyda Medium / Morabba UltraLight placed next
  to gfx.html first (never commit them), else fall back to Vazirmatn 900/500/300 (OFL, in `fonts/`).
  `POSTER` = Lalezar (OFL, 1960s–70s Iranian film-poster lettering) — display only, never subtitles.

## 3D glossy thumbnail text (`glossy.html`, `render-glossy.js`)
YouTube/Instagram-thumbnail look from the user's reference (8 colour variants of «استایل»): gradient face,
light bevel rim, thick dark outline, extruded side (darker at the back), drop shadow, light inner top edge,
dark inner bottom edge, soft gloss. Presets: `yellow orange chrome silver red purple amber gold` (edit `PRESETS`).
Font `GLOSSY` = Kalameh Black if `Kalameh-Black.ttf` is next to the page, else Lalezar.
These were explicitly requested in colour, so they are an exception to the white+yellow-only rule.
```bash
node render-glossy.js still out.png "متن"        # 1920×1080 grid of all 8 on a grunge background
node render-glossy.js png outdir "متن"           # one transparent PNG per preset (crop with PIL getbbox)
node render-glossy.js anim framedir "متن"        # 2.2 s staggered blur-in, then ffmpeg → mp4
```
Reuse in any page: `drawGlossy(ctx, text, cx, baselineY, px, PRESETS.red, {scale, alpha, blur, depth})`.
Gotcha: when cutting text out with `destination-out`, set an opaque fillStyle first, or the cut is only partial
and greys the whole face.
