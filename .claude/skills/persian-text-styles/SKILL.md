---
name: persian-text-styles
description: Persian/Arabic (RTL) text styles for video editing, rendered from code, with ready presets for YouTube videos (titles, chapters, labels, thumbnails), challenge videos (slam, ۳-۲-۱ countdown, timer, score, winner banner) and fun moments (stickers, wave, zoom-punch). Two looks: 3D glossy "thumbnail" text in 8 colours, and clean white+yellow reel captions (12 animations). Outputs transparent ProRes 4444 / WebM overlays, MP4 composited over footage, or PNGs. Use for any Persian or Arabic title, caption, kinetic text, thumbnail text, challenge or funny-moment graphic, and inside every /edit-video job that needs on-screen text.
---

# Persian text styles for video editing (استایل‌های متن فارسی)

Everything is in `engine/` next to this file (self-contained: fonts, renderers, presets).
Examples: `examples/*.json`. Rendered previews: `output/persian-text-styles/`.


## 0. Saved text styles (use by name)
| Name | Persian | What it is | Preset |
|---|---|---|---|
| **`reel-glow`** | سبک گلو | Reference-22 look: Peyda two-tier block, yellow glow keywords, red neon, animated kashida, word-synced entrance, chips / banner / script / neon background word | `presets/reel-glow.json` |

When the user asks for "the glow style", "سبک گلو", "the style of reference 22" or "that text style we saved",
use `reel-glow`. Put `"textStyle":"reel-glow"` at the top of a cue file (or on one cue) and every value a cue
leaves out (position, size, line ratio, line gap, word spacing, indent, colours) comes from the style.
Template: `examples/template-reel-glow.json`; preview: `output/persian-text-styles/examples/reel-glow-template-preview.mp4`.

**Subtitles from a transcript in this style:**
```bash
E=.claude/skills/persian-text-styles/engine
node $E/captions-to-cues.js words.json cues.json --style=reel-glow     # words.json = Whisper / forced-alignment word times
node $E/render-overlay.js cues.json overlay.mov                        # or out.mp4 --over=footage.mp4
```
Before converting, edit the words in `words.json`: `*word` keyword (yellow glow), `!word` red neon, `ـ` inside a
word for the kashida stretch, `word|` ends the top line (split by meaning), `word||` forces a new caption.
Then add chips / banner / script / bg-word cues by hand where the script calls for them.
To add a new saved style later: add a preset JSON in `presets/` and the same values to `TEXT_STYLES` in
`engine/overlay.html`.

## 1. Pick the look by the kind of moment
| Moment in the video | Look | Engine |
|---|---|---|
| YouTube long-form: opening title, chapter, name/topic label | **3D glossy** (`yt-title`, `yt-chapter`, `yt-label`) | `overlay.html` |
| YouTube thumbnail text | **3D glossy** still / transparent PNG | `glossy.html` |
| Challenge video: start, countdown, timer, score, result | **3D glossy** (`slam`, `countdown`, `timer`, `score`, `result`) | `overlay.html` |
| Fun / funny parts: reactions, jokes, punchlines | **3D glossy** (`sticker`, `wave`, `zoom-punch`) | `overlay.html` |
| Talking-head reels, educational Shorts, subtitles | **Clean** white + yellow (12 animations) | `gfx.html` |
| Talking-head reel captions in the **glow / kashida style** (saved as `reel-glow`, reference 22) | `glow-caption` + `script`, `chips`, `banner`, `bg-word` | `overlay.html` |

The user's general rule is **text in white + yellow only**. The glossy colours (red, purple, orange…) were
explicitly requested for YouTube, challenge and fun parts, so they are allowed **there only**. Keep subtitles
and serious/educational parts in the clean look. Joseph style keeps its own white + blue rule.

## 2. Cue-driven overlays (YouTube · challenge · fun) — `engine/overlay.html`
Write a cue list, render it:
```bash
E=.claude/skills/persian-text-styles/engine
node $E/render-overlay.js cues.json overlay.mov                  # ProRes 4444 + alpha → Premiere / Resolve / AE
node $E/render-overlay.js cues.json overlay.webm                 # VP9 + alpha → browser / OBS
node $E/render-overlay.js cues.json out.mp4 --over=footage.mp4   # burned over the video (keeps its audio)
node $E/render-overlay.js cues.json preview.mp4                  # on dark grey, for checking
```
Options: `--fps=30` (match the footage), `--workers=4`, `--bg=#hex`. In Python compositing pipelines you can
also load the page yourself: `setup(spec)` once, then `render(t)` per frame → transparent canvas.

```json
{"w":1920,"h":1080,"cues":[
  {"style":"slam","text":"چالش!","t":0.2,"dur":1.8,"preset":"red","x":0.5,"y":0.45,"size":260}
]}
```
Common keys: `style, text, t` (start s), `dur`, `preset`, `x`,`y` (0–1, the text's visual centre), `size` (px).
For vertical video use `"w":1080,"h":1920`.

| style | category | what it does | extra keys |
|---|---|---|---|
| `yt-title` | YouTube | glossy title, blur-in from 1.18×, slow push while held | `sub` (light subtitle line) |
| `yt-chapter` | YouTube | glossy number + white chapter name, enters from the right | `number` |
| `yt-label` | YouTube | name/topic tag with a growing colour line | — |
| `slam` | challenge | drops in from 2.4× with motion blur + white shock ring | — |
| `countdown` | challenge | ۳ ۲ ۱ (last digit red) then the final word, each slams | `from`, `step`, `go`, `goPreset` |
| `timer` | challenge | m:ss countdown, last 3 s red + pulse | `seconds` |
| `score` | challenge | label + number that pops on each change | `label`, `values:[[t,v],…]` (t relative to cue) |
| `result` | challenge | winner/loser text with rotating light rays | — |
| `sticker` | fun | tilted word, pop-in + gentle ±3° wiggle | `tilt` (deg) |
| `wave` | fun | words of a phrase bob one after another | — |
| `zoom-punch` | fun | holds, then flies at the camera and blurs out | — |

Presets (`engine/glossy.js` → `PRESETS`): `yellow orange chrome silver red purple amber gold`.
Suggested use: yellow/gold = titles and wins, red = challenge/danger/last seconds, purple/amber = fun
stickers, chrome/silver = names and neutral labels. Use 1–2 presets per video for consistency, more only in
fun montages.

Example cue files: `examples/youtube.json`, `examples/challenge.json`, `examples/fun.json`.


## 2b. Glow / kashida captions (learned from reference 22) — `overlay.html`
The look of `video-references/references/22-persian-glow-kashida-captions.mp4`. Demo: `examples/glow-reel.json`.
```json
{"style":"glow-caption","lines":["اگر اون *ایده‌ای *که","به ذهنت رسیده"],"t":6.4,"dur":3,"y":0.44,"size":84,
 "times":[[0,0.25,0.5,0.7],[1.0,1.2,1.5]]}
```
- Lines: string or `{"text","big","px","fam"}`. Default: line 1 white at `ratio` 0.84 × size in `CAPM`, other lines
  in `CAPB` at `size`. Single-line cues are big unless `"big":false`. `fam` can be `CAPB`/`CAPM`/`CAPR`.
  Block is right-aligned and centred on `x`.
- **Fonts (matter most for the look):** the reference is set in **Peyda** — confirmed by scoring candidate fonts
  against the reference letter shapes (Peyda Black 0.67 overlap vs Yekan Bakh ≤ 0.61, Estedad 0.62).
  Line 2 + keywords = **Peyda Black** (`CAPB`), line 1 = **Peyda SemiBold** (`CAPM`), chips = **Peyda Regular** (`CAPR`).
  The user's licensed Peyda and Yekan Bakh files live in `engine/licensed/` (git-ignored, never commit; re-upload
  them in a new container). Without them Estedad (OFL) is used.
- **Fitted values (grid search against the reference mask, 1080×1920):** line 2 = 88 px, line 1 = 0.78 × (`ratio`),
  line gap 1.12 × (`lead`), word space 0.12 × size (`space`), line 1 indented 0.14 × size from the right
  (`indent1`), kashida ≈ 0.9 × size. The editor varies sizes per line: e.g. «اگـر بعد از» line 1 at 1.1 × line 2,
  «علـت اصلی» alone at ≈ 116 px, «حالا من برات» line 1 at 92 px over a 64 px line 2 — set `ratio`, `size`, `px`
  per cue. Block centre ≈ 47 % of the height (`y` 0.45–0.48), chips centre ≈ 56 %.
- Markup: `*word` yellow gradient (#FFEA55 → #FFD21C → #FFA40A) + orange glow · `!word` red neon
  (#FF5545 → #D80000, strong red glow) · `ـ` inside a word = **kashida that stretches** after the word appears
  («بنظـر», «علـت», «اگـر»); length `kashida` px, default ≈ 1.05 × size. White words sit on a soft dark halo.
- `times[line][word]` = seconds from cue start, from Whisper/forced alignment, so each word lands on the spoken word.
  Without it: `lineGap` (0.5 s) and `wordGap` (0.13 s). Exit: words leave in reading order over the last ~0.3 s.
- Entrance per word: slide up 0.4 × size while fading from transparent (passes through a grey, semi-transparent
  state like the reference) over 0.26 s, expo. Kashida grows 0.12 s later over 0.5 s.
- Side-by-side check: `output/persian-text-styles/examples/glow-ab-comparison.jpg`.
- Companions: `script` (handwritten accent written on R→L; `color` white/red/blue/yellow, `rot`; font = `Script.ttf`
  in `engine/` if supplied, else Aref Ruqaa), `chips` (`items`, `variant` outline|yellow, staggered pop),
  `banner` (dark pill, glowing yellow border opens from the centre), `bg-word` (big red neon Latin outline word
  behind the caption with an entry flicker; Oswald).
- Placement: block top ≈ 44 % of height on the chest; chips/banner ≈ 52–53 %; script overlaps the block's lower left.
- Colour budget: white + yellow is the base; red neon and blue/red script only as single accents.

## 3. Thumbnail / still text — `engine/glossy.html`
```bash
node $E/render-glossy.js still grid.png "متن"     # all 8 presets on a grunge background (1920×1080)
node $E/render-glossy.js png outdir "متن"         # one transparent PNG per preset (crop with PIL getbbox)
node $E/render-glossy.js anim framedir "متن"      # 2.2 s staggered blur-in frames
```
In any canvas page: `<script src="glossy.js">` then
`drawGlossy(ctx, text, cx, baselineY, px, PRESETS.red, {scale, alpha, blur, depth, angle, shadow})`.
Layers: drop shadow · extruded side · dark outline · light rim · 3-stop gradient face · inner bevel · gloss.
Thumbnails: 1280×720, 2–4 words max, huge (≥ 180 px), keep text off the bottom-right corner (video length badge).

## 4. Clean reel captions (white + yellow) — `engine/gfx.html`
12 animations, index for `--alpha`: 0 blur-to-sharp words · 1 dark pill subtitle · 2 marker wipe ·
3 karaoke active word · 4 masked rise · 5 kicker/keyword/tail · 6 outline→fill · 7 Lalezar poster ·
8 RTL typewriter · 9 Persian-digit counter · 10 light sweep · 11 line split.
```bash
node $E/render.js /tmp/fr 30 0 1               # showcase frames (run i=0..3 of 4 in parallel)
node $E/render.js /tmp/al 30 0 1 --alpha=2     # one style alone, transparent
```
Change text inside each style's `draw`; `*word` in `W_('…')` marks the yellow key word.

## 5. Rules (from research and the user's preferences)
- **Never animate Persian/Arabic letter by letter**: per-character presets (AE Typewriter, Fade Up
  Characters) break the joins and run left-to-right. Animate whole words, lines, or masks moving right → left.
- Wipes, karaoke order, entrances and the caret all go **right → left**.
- No letter-spacing; keep ZWNJ (نیم‌فاصله): `می‌کنه`, `حرفه‌ای`. Persian digits (۰–۹) and `٬` thousands separator.
  Don't zero-pad numbers in glossy text (`۰۱` can come out reversed); write `۱`.
- Motion: expo ease-out, blur-to-sharp, motion blur on fast moves, **no springy overshoot, no camera shake**.
  The fun styles' wiggle/wave are small, smooth sine motions — keep them that way.
- Safe areas: Shorts/Reels text inside x 60–900, y 250–1420 (1080×1920). YouTube 16:9: keep text inside the
  central 90 %, and keep the bottom 12 % clear for the player's controls and captions.
- One focal text per beat; don't stack more than two glossy elements at once except score + timer HUD.
- Each overlay moment gets an SFX in the edit (whoosh for slam/zoom, ticks for timer, ding for score,
  riser + hit for result) — see the `sound-effects` skill.
- Fonts: glossy `GLOSSY` = `Kalameh-Black.ttf` if placed in `engine/`, else Lalezar (OFL). Glow captions `CAPB`/`CAPM`/`CAPR` = Peyda Black/SemiBold/Regular from `engine/licensed/`, else Estedad (OFL). Clean `BOLD`/`SEMI` also use Peyda from `engine/licensed/` when present. Script accents `SCRIPT` = `Script.ttf` if placed in `engine/`, else Aref Ruqaa (OFL); `LATIN` = Oswald (OFL). Clean `BOLD`/`SEMI`/`LIGHT`
  = Peyda ExtraBold / Peyda Medium / Morabba UltraLight if placed in `engine/`, else Vazirmatn (OFL).
  Licensed fonts are never committed.
- Gotcha: when cutting text out with `destination-out`, set an opaque fillStyle first, or the cut is partial
  and greys the face.

## 6. QC before delivering
Render a contact sheet (`ffmpeg -vf "fps=2,scale=320:-1,tile=6x5"`), check every text is spelled right and
in the right order (RTL, digits), sits inside the safe area, never covers a face, and that colours follow
section 1. Then run the `graphic-design-principles` checklist.
