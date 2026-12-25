# scene.js guide

Stage 720×1280 units, captured at 1.5× → 1080×1920, 30 fps, 243 frames (8.1 s).

## Shots

| Shot | Frames | What happens |
|---|---|---|
| 1 | 1–62 | Fast zoom-out onto the seated character in front of a blue phone panel; frosted light sweep down the body (1.6–20); squiggle draws; words at 5.5, 10, 14; white pill leaves the panel, loops round the left side and streaks right into the cut |
| 2 | 63–110 | Streak hits a dark glass card and breaks into pixels; arrow swings from up to down, white → red → white; words at 66, 70, 73.5; background chart line turns red |
| 3 | 97.5–184.7 | Lit crescent grows into a moss planet; lime light floods up; pixel squares; line 1 at 111.5, 116, 119; line 2 at 127 and 131; 15 task cards pop from 144.5; negative/noise glitches at 158–159 and 163–168 |
| 4 | 184.7–243 | Blur-in on the character; smirk becomes neutral (206–214); small words at 192.5 and 198; giant word 202.5–215; thought bubble with flying money from 212.6 |

## Helpers worth reusing

- `K([[frame, value], …])` smooth keyframes without overshoot; `CK` for colours; `prog(f,a,b)`, `easeOut`, `smooth`, `lerp`.
- `W(parent, [text, cls, baseline, size, ls])` creates a word; `line(words, cx, gap)` centres a line and respects `rtl`.
- `blurIn(el, f, start, end, {dx, dy, blur})` is the house text entrance: blurred and offset → sharp.
- `GL(w, h, shader, images)` is a one-quad WebGL layer. `puppet(f, neutralMix, sweep)` draws the character with head sway, breathing, blink and light sweep.
- `studio(parent)` paints the navy backdrop with grain; `shadowSVG()` the floor shadows from `CHAR.shadows`.
- `window.ONLY='s3'` renders one shot alone (used for the glitch layers).

## If the character image changes size

Update `window.CHAR` in `pack_assets.py`: stage position, pixel size, `neck` pivot (0–1 of the image) and floor shadows.
