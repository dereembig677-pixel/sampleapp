# Neon car trade-in reel - render project

Style: `neon-glow-style` skill (reference 22), not Joseph. Fonts: Morabba Black (neon keywords) +
Peyda Bold / Peyda Black (subtitles, pills, numbers). **Fonts are licensed and not committed**: put the
`.ttf` files in `fonts/` (Morabba-Black.ttf, Peyda-Bold.ttf, Peyda-Black.ttf).

Raw footage: Drive file `lv_0_20261215061526.mp4` (4K 60 fps, 24.1 s).

## Pipeline
1. `align.py a16.wav lines.json align.json` - Persian CTC forced alignment (wav2vec2-large-xlsr-53-persian) of the
   corrected transcript; word start times are used in `gfx.html`.
2. `pmask.py proxy.mp4 pmask u2net_human_seg` - person masks on a 360x640 proxy -> `track.json` (head top, height, x).
3. `node render_gfx.js gfx 0 23.2 0.0333333333 <worker> 4` - graphics layer (deterministic `render(t)` in `gfx.html`).
4. `composite.py raw.mp4 track.json gfx video.mp4 23.2` - 60 fps reframe: one smooth scale curve per shot (no shake), head top fixed at y=300 so text sits on the chest, max 1.15x base / 1.5x with punch-ins, Lanczos/area resampling, no grade or sharpening, CRF 15; graphics follow the speaker sideways.

v2 notes (after review): graphics rendered at 60 fps (`node render_gfx.js gfx 0 23.2 0.0166667 w 4`), neon recoloured to warm amber-gold taken from the footage (caramel shirt, cool grey cars), word entrances = fade + rise + blur-to-sharp with motion trail, soft neon ignition, 8-ghost motion blur on fly-ins, comment bubble sized from the text with a gap to the icon and the arrow below.
5. `make_audio.py <dir> 23.2` - synthesised 112 BPM bed + sparse SFX; mixed with ffmpeg (voice compressed,
   bed -23 dB with sidechain ducking, SFX -13 dB), -14 LUFS.

## Script (as subtitled)
1. تو شیراز معاوضه‌ی ماشین مثل آب خوردن شده
2. چون ماشینی که زیر پاته رو به بهترین قیمت برات می‌دیم دست مصرف‌کننده
3. و ماشینی که دنبالشی رو زیر ۴۸ ساعت واست می‌خریم
4. نگران کارشناسی رنگ و فنی هم نباش
5. ما خودمون واست انجام می‌دیم و به زمانت بهت تحویل می‌دیم
6. پراید یا لندکروزر هم هیچ فرقی نمی‌کنه
7. ماشینی که می‌خوای بخری یا بفروشی رو این پایین کامنت کن
