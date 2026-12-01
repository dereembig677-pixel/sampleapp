# کمک‌فنر ایرانی — YouTube Short (edit project)

**Final video:** `../shock-short.mp4` — 1080×1920, H.264 High, 59.94 fps (matches the GoPro source), AAC 320 kb/s,
42.6 s, 88 MB, −13.9 LUFS integrated / −2.5 dBFS peak. No sound effects.

## Source
Google Drive folder supplied by the user: `راش خام/1.MP4` (52.7 s, POV walk through the shop) and `راش خام/2.MP4`
(127 s, the mechanic + the gas charge), both 1080×1920 59.94 fps after rotation; `فونت/` (Yekan Bakh and Morabba families).
The rushes (≈1 GB) and the licensed fonts are **not** in git — keep them in the Drive folder. `rebuild.sh` regenerates
the whole video from them.

## Story (restructured, meaning preserved)
| # | Line (as spoken) | Source | Role |
|---|---|---|---|
| 1 | چهار هزار دلار، پنج هزار دلار، سه هزار دلار پول می‌دید، بدون گارانتی | clip 2 · 8.96 s | **Hook** (the strongest line, moved to the front) |
| 2 | تعمیراتش خدا تومن هزینه‌شه | clip 2 · 16.6 s | stakes |
| 3 | این افترمارکت چینیه / تایلندیه / استرالیاییه | clip 1 · 38–48 s | the competition, fast |
| 4 | به جای این چیزا، بیاید این رو بگیرید | clip 2 · 19.3 s | **turn** — hero shock enters frame |
| 5 | از اول سال به این‌ور توی توسعه‌ی این کمک‌فنر… مونوتیوب افترمارکت، ولی ایرانی‌سازی… کلاً ایرانیه | clip 1 · 20–36 s | proof |
| 6 | شما با این ولوم می‌تونید نرمی و سفتی کمک‌فنرتون رو تنظیم کنید / هشت حالت / نیتروژن می‌خوره | clip 2 · 97, 56, 60 s | features |
| 7 | دیگه این‌که این چه‌جوری ساخته شده… دیگه این برمی‌گرده به ما | clip 2 · 102 s | close (smile) |
| 8 | اگه از این‌جور محتواها دوست دارید، لایک و سابسکرایب کنید | clip 2 · 113 s | CTA |

Cut: unintelligible opening of clip 1 (0–20 s, overlapping voices), the steel/aluminium passage in clip 2 (32–48 s —
the verb could not be made out, so it was left out rather than guessed), off-camera chatter, the gas-filling banter,
and «فراز دادش اینجا رو کات کن». Every phrase in the final was re-transcribed after cutting to confirm nothing is clipped.

## Design system
- **Fonts (2):** Yekan Bakh — Bold (subtitles, kickers), ExtraBlack (hero words/numbers). Morabba Heavy — only the
  emphasis words (بدون گارانتی، ایرانیه، نیتروژن).
- **Colour:** white + yellow `#FFD60A` only, on dark translucent pills; soft top scrim behind hero type on bright walls.
  Yellow was chosen against the footage's own palette: saturated blue benches, red vices/plaid, white fluorescent walls.
- **Motif:** one yellow hairline that draws itself — strike-through on the prices, index rule in the montage,
  corner brackets around the hero shock, the 8-step dial, underlines under the kashida words and «به ما».
- **Motion:** blur-to-sharp reveals, expo ease-out, no bounce; text leads speech by ~3 frames.
- **Subtitles:** 2–4 word phrases, force-aligned (wav2vec2 Persian CTC), hidden in pauses, suppressed while a hero
  graphic says the same thing; safe zone x 60–900, y 250–1420; correct RTL shaping, ZWNJ and Persian digits.

## Edit techniques
- **Grade** (`luts/clip1.cube`, `luts/clip2.cube`, built by `scripts/grade.py`): neutralised a magenta cast (walls now
  R=G=B), matched the over-saturated POV clip to the mechanic clip (sat 127→97), lifted crushed blacks, soft highlight
  roll-off for the fluorescent walls, blues held back, skin protected. See `references/grade-before-after.jpg`.
- **Camera:** every move is motivated — slow push during the price stack, punch-in on «خدا تومن», pull-back that
  reveals the hero shock on «این رو بگیرید», punch on «کلاً ایرانیه», slow push on the closing smile, zoom-out for the CTA.
- **B-roll:** the knob close-up from the same shoot, in a rounded card (0.44× motion-interpolated slow motion) that
  **expands into the next full-screen shot** — a mask-based match transition, landing on the identical frame.
  No stock footage was needed: every visual comes from the shoot itself.
- **Kashida (کشیده) stretch** on «ایــــرانیه» and «نیتــــروژن» — the word physically extends as the gas goes in.
- **Audio:** denoise (stronger on the noisy POV clip), 85 Hz high-pass, −2.5 dB at 280 Hz (GoPro boxiness), +2 dB
  presence at 3.2 kHz, de-ess, 3:1 compression; music bed ~18 LU under the voice and side-chain ducked; two-pass
  loudnorm to −14 LUFS.

## Pinterest research → decisions (`references/pinterest-moodboard.jpg`)
Searched Pinterest (logged-out browser) for: editorial kinetic typography reels, minimal line motion graphics
typography, talking-head text behind subject, premium subtitle design reels, Persian typography motion, cinematic
workshop colour grade. Techniques adapted (not copied):
- "FEW / Very few can **actually**" and "I don't have **time**" pins → small kicker + one heavy keyword in the accent
  colour: the hierarchy of every hero beat.
- Persian «عــــرض» kashida pin → the kashida-stretch animation (a Persian-native kinetic device instead of a Latin one).
- Single drawn line / "LINE" struck-through pins → the hairline motif (strike-through prices, brackets, rules).
- "Raw file / Final video" card pin with pill labels → the rounded B-roll card with a «ولوم تنظیم» pill.
- Colour-grading pins (natural, restrained looks) → no teal-orange; correct and match rather than stylise.

## Music
**Digital Clouds** — Alejandro Magaña (A. M.), Mixkit track #175, downloaded from `https://assets.mixkit.co/music/175/175.mp3`
(identical checksum to the copy used). Listed on https://mixkit.co/free-stock-music/electronic/.
Licence: **Mixkit Stock Music Free License** — allowed: "YouTube videos", social media video posts; commercial use OK;
no attribution required. Not allowed: CDs/DVDs, TV/radio broadcast, video games, remixing into a music-only track,
registering the track with a rights-management service (e.g. Content ID). Mixkit: "If you receive a claim, please
forward the details to team@mixkit.co". Licence text captured on the day of the edit: `music/mixkit-license-page.txt` / `.pdf`.

## Files
| file | what |
|---|---|
| `rebuild.sh` | one command: rushes + fonts → final MP4 |
| `scripts/transcribe.py`, `scripts/align.py` | Whisper large-v3 transcript; CTC forced alignment of the corrected text |
| `scripts/build_base.py` | the edit decision list (all cut points), grading, voice denoise, output-timeline word times |
| `scripts/grade.py`, `luts/*.cube` | colour grade (LUTs open in Resolve/Premiere too) |
| `gen_data.py` → `data.js` | subtitle phrases + highlight words from the aligned words |
| `gfx.html`, `render.js` | all typography and motion graphics (deterministic `render(t)`), rendered to transparent PNGs |
| `composite.py` | zooms, knob card + match transition, graphics overlay |
| `mix.py` | voice processing, ducked music, loudness |
| `data/` | raw transcripts (t1/t2), aligned words, output-timeline words, timeline |
| `fonts/` | **not committed** (licensed) — `rebuild.sh` copies YekanBakh-Bold, YekanBakh-ExtraBlack, Morabba-Heavy from the Drive font folder |

## Limitations
- Pinterest was reached logged-out: the first page of results per search behind the sign-in overlay; pins were studied
  as still images (motion inferred from the designs, not played).
- Two passages could not be transcribed reliably and were excluded (see Story). People's names heard in the audio were
  not certain, so no names appear on screen.
- The GoPro fisheye was left uncorrected (straightening it would crop the already-tight frame).
- In «دیگه این‌که این چه‌جوری ساخته شده» the camera points at the floor/legs; there is no better angle for that line
  in the rushes, so the subtitle carries it.
- The knob card covers the top of the frame for ~3.7 s, where the mechanic's face is partly visible at the edge.
- Clip 1 has a constant workshop noise bed; it was reduced, not removed, to keep the voice natural.
