# Canvas motion-graphics pipeline: techniques that worked (and mistakes to avoid)

Learned on the "Pako.frames" Persian intro (rebuild of reference 22), Dec 2026.
Working project: `output/persian-yellow-intro-project/` (`gfx.html`, `render.js`, `prep_assets.py`).
Start new code-drawn motion pieces from that project rather than from scratch.

## 1. Render setup
- One `gfx.html` with a 1080×1920 canvas and a deterministic `render(t)`; `render.js` (Playwright) writes
  PNG frames; run 6 workers in parallel: `node render.js <dir> <fps> <nframes> - <i> 6`.
- Render at **60 fps** when the user wants smooth motion (they asked for it). 11 s = 665 frames, ~3–4 min.
- Mux: `ffmpeg -framerate 60 -i %05d.png -i audio.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 60 -movflags +faststart -c:a aac -b:a 192k -t <dur>`.
- `window.ready` must await every FontFace and image before the first frame (a missing font silently
  falls back and wrecks layout). A 404 for an optional asset is fine if its `onerror` resolves.

## 2. Motion blur (the biggest quality lever)
Accumulate sub-frames inside `render(t)`: draw the scene at N times across the shutter and average with
`globalAlpha = 1/(i+1)` per draw (an exact running mean).
- Shutter `1/60 s` at 60 fps reads like the reference's heavy cinematic blur.
- **Dense sampling on fast moves:** 6 samples is fine for slow drifts, but fast moves (ball sweeps,
  stripes sliding in, a car entering) show *stepped ghost copies*. Use 24 samples in those time windows.
- **Never blur across a hard cut:** clamp sub-frame times to the same side of the cut as the frame
  (`ts = t < CUT ? min(ts, CUT-ε) : max(ts, CUT)`), otherwise the cut frame is a muddy double exposure.

## 3. Crisp, not muddy (user feedback: "the image gets very bad / blurry")
- Don't fade saturated stripes/text through half-transparency while also scaling them: with motion blur
  and additive glow it turns into a brown smear. **Wipe to solid colour** behind a moving element
  (opaque rect + a 40 px soft gradient edge) instead.
- Additive (`lighter`) glows: keep them small over bright yellow, or they blow out.

## 4. Camera
- Treat act scenes as a **world** drawn under a camera transform (`translate(0,-cam(t))`, then zoom about a
  point). "The title is on set from the start and the camera reveals it" = a tilt, not a title animation.
  Moving objects then need world positions = screen path + camera offset.
- The user wants the camera to breathe: zoom-out on reveals (stripes landing, the logo scene), slow
  push-ins on holds, a punch-in that follows the moving element into a cut (`ei` easing, zoom centre
  lerps to the element).
- Exponential settles (`target + Δ·e^(-k·dt)`) look more natural than fixed-duration eases for drifting
  cars and long camera moves.

## 5. Text
- **Persian in canvas:** set `direction='rtl'`; draw mixed-style lines segment by segment from the right
  (`textAlign='right'`, measure each segment). ZWNJ in «می‌شود». Kasra on «سفرِ» renders with Peyda/Vazirmatn.
- **Vertical words on stripes:** `rotate(-90°)` makes Persian read top-to-bottom (start of the word at
  the top). With LTR word order across stripes the user wanted the first word on the **left** stripe,
  the same reading direction as the English reference.
- **Fit display type by pixel bounds**, not `measureText` (its bounding box is unreliable for Persian
  and tall display fonts): draw to an offscreen canvas, scan alpha for the real bbox, then draw that
  crop into the target box.
- Write-on that looks premium: sharp text behind the front, a blurred band at the front, a yellow-hot
  additive band right at the front, and a core-less glow *inside* the letters; the ball/light only pops
  out of the line once it is complete.
- Text that "appears from under" an object: draw it *below* that object's layer and slide it out from the
  object's centre to its final position (blur → sharp).
- Words that belong to a moving card/stripe are printed on it from the first frame and travel with it
  (the user rejected words that were written on after the stripe landed).

## 6. Generated details beat stock images
- **Tyre tracks from the car's own motion:** sample the car pose from scene start to `t` at 240 Hz,
  transform each wheel's contact point to world space, stroke the polylines (base stroke + dashed tread +
  thin light groove). They grow from under the car and always match the drift. The user preferred this
  over a supplied tyre-mark image.
- Light sweep on a title: `source-atop` gradient band over a cached title sprite.
- Fine animated film grain: 6 random-noise canvases at half size, `overlay` at 7 % on the final composite.
  It also hides banding in dark gradients.

## 7. Assets
- **Fonts:** GitHub raw is blocked from the container; npm works. `npm i @fontsource/<family>` gives OFL
  woff2 files (Vazirmatn, Lalezar, Noto Nastaliq Urdu, League Gothic, Mrs Saint Delafield...).
  The user's licensed fonts (Peyda, Morabba) go in `fonts/` and are git-ignored.
- **Photo cut-out:** `rembg` (alpha matting), then zero out low-alpha pixels close to the ground colour,
  crop to the alpha bbox. Ask generators for a flat solid background in the scene's own colour, object
  orthographic and pointing a fixed direction (e.g. car nose LEFT) so it can be rotated in code.
- **Remove real brand marks** (car crests etc.) with `cv2.inpaint` on a small circular mask placed by
  position (an automatic colour mask missed it).
- Image prompts for the user: say what the subject is, the exact camera angle, which way it points,
  background colour hex, lighting, "no text, no logo", aspect and resolution. Never Gemini/Nano Banana.

## 8. Rebuilding a reference: process
1. Contact sheet at 10 fps + scene/audio analysis; write the beat map with times.
2. **Side-by-side comparison strips** (reference | mine) at the same timestamps; measure positions as
   fractions of width/height (title box, object centre and angle, text lines) and the timing of each move.
   Fix by numbers, then re-compare. Do this before the first delivery, not after the user complains.
3. Ask early for what blocks a faithful result: licensed fonts (name exact weights) and image prompts
   for photoreal objects. Keep working with placeholders meanwhile.
4. If the user asks for the reference's own music/SFX, extract it (`ffmpeg -vn -c:a pcm_s16le`) and keep
   the timeline 1:1 with the reference; mention the licence question once.
