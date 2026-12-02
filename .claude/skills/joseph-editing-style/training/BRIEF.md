# Brief: frame-by-frame study of Joseph's reference reels

Root: `/tmp/claude-0/-home-user-sampleapp/30798340-a375-5643-b87f-08ff7774e538/scratchpad/joseph` (call it `$D`).

## Goal
We are training a "Joseph editing style" skill, exactly the way the creator's PDF describes (read
`/home/user/sampleapp/.claude/skills/joseph-editing-style/source-breakdown.pdf` pages 1–6 and 8–10, and the
current rulebook `/home/user/sampleapp/.claude/skills/joseph-editing-style/SKILL.md`). For each of your
videos: a word-by-word transcript plus a frame-by-frame breakdown, studying three things:
1. **Design principles of every scene**: colours (hex), layout/positions, fonts, effects, everything else.
2. **Animation logic**: what animation each element has (pop-up, fade-in, blur reveal, slide, draw-on…),
   measured in frames (30 fps), with scale/blur/overshoot estimates.
3. **Placement and timing relative to the script**: which word triggers each element, and how many
   frames before/after the word it lands.
Then save **every distinct animation as its own lookbook entry** (screenshot + keyframe sheet + written
breakdown).

## Inputs (per video NN = 01..18)
- `$D/src/NN.mp4` (720×1280, 30 fps; multiply px by 1.5 to give values on a 1080×1920 frame — always
  report positions/sizes on the 1080×1920 scale).
- `$D/work/NN.words.json` (word timings) and `$D/work/NN.transcript.txt` — produced in order 01→18,
  about 1.5 min each; if yours is not there yet, do the visual pass first and read it at the end.
- `$D/sheets/NN.study.jpg` — 1 frame per second, timestamped. Start here for the overview.
- `$D/work/NN.events.txt` — peaks of per-frame change (time(score)); big visual events.

## Tools (run from anywhere; never write into `$D/src`)
- `bash $D/tools/keys.sh $D/src/NN.mp4 START END OUT.jpg [COLS=6] [WIDTH=240] [CROP=w:h:x:y]` — every
  frame in the range, tiled, labelled with frame index within the range and absolute frame number.
  Use a CROP to zoom on a caption/UI element so details are readable.
- `bash $D/tools/frame.sh $D/src/NN.mp4 TIME OUT.jpg` — one full-res frame.
- `python3 -I $D/tools/color.py IMG x0 y0 x1 y1` — dominant colours in a box (source px).
- ffmpeg/ffprobe, Python with PIL+numpy. Look at images with the Read tool.
Be thorough: go through each video second by second, then open keyframe sheets for every animation.
Keep scratch images in `$D/out/NN/tmp/`.

## Outputs (write only inside `$D/out/NN/`)
1. `breakdown.md`:
   - `# NN — <short topic>`; one line: duration, set/background, lighting, **accent colour**, music feel if visible.
   - **Script** (the transcript, corrected where obviously wrong).
   - **Timeline table**: `time | words spoken | on screen | animation (frames, easing, blur/scale) | key (1–5)`.
     One row per caption block / graphic / transition. Every second of the video must be covered.
   - **Measured values**: caption y-position and size (1080×1920), fonts (sans vs script, weight),
     line spacing, colours, card corner radius, stroke, glow, blur strength, durations, stagger,
     lead/lag vs the spoken word, A-roll vs full-screen share (% of runtime), zoom/punch-in moves.
   - **What is new vs the current rulebook** (things the rulebook lacks or gets wrong) — be specific.
   - **Weak points** of this edit.
2. `lookbook/` — for every distinct animation: `NN-KK-<slug>.jpg` (the designed state at its best frame,
   full frame, ~540 px wide) and `NN-KK-<slug>.keys.jpg` (keyframe sheet of the whole animation, every
   frame, max ~1600 px wide). KK = 01, 02… in time order. Skip pure repeats of an identical animation in
   the same video (note them as "repeats at …" instead), but keep every new design.
3. `lookbook.md` — one table row per entry:
   `| id | time | key (1–5) | trigger (script words) | design | animation | files |`
4. `summary.md` — 6–10 lines for the reference list: format, look, captions, signature graphics,
   transitions, anything unusual, weak points.
5. `slug.txt` — a 2–5 word kebab-case style description for the filename (e.g. `red-set-three-things`).

Report back in under 250 words: the 5–10 most important rule findings across your videos (with numbers),
and anything that contradicts the current rulebook. Do not edit anything under `/home/user/sampleapp`.
