---
name: pixel-square-hook
description: Pixel-square comet trails for the hook of a Reel or Short - chains of small square blocks that run fast from point A to point B, each turning pale the moment it lands, like dominoes. Use when the user asks for square pixels, pixel squares, pixel blocks, a pixel trail, or «پیکسل مربعی» in a hook, title or transition, or when an edit needs a light accent around hook text. Renders a transparent overlay in the edit's palette plus synced ticks.
---

# Pixel-square hook

The user approved version 2 of this effect ("exactly what I had in mind", then "much better").
The motif comes from reference 01 in `video-references`.

## What the user means
"Square pixel" in a hook means this effect, not the 1:1 pixel aspect ratio. If the message has no hook,
Reel or animation context, ask which one.

## The look
- A **comet, not a build-then-clear**: the head runs A to B, the tail goes pale right behind it. The first
  version built the whole chain, held it 0.12 s, then faded it; the user wanted it smoother and faster.
- No hold. No scale, bounce or rotation: only opacity changes, on a fixed grid.
- **Colour comes from the edit's palette**, one bright accent. Never default to red.
- A few paler squares beside the path give the head body.
- Never over the face or text: pass both as `--avoid`, or place the layer behind the person with a matte.

| Setting | Value | Even faster (untested with the user) |
|---|---|---|
| A to B (`--travel`) | 0.42 s | 0.30 s |
| Appear (`--pop`) | 0.035 s | same |
| Fade (`--fade`) | 0.36 s | 0.25 s |
| Cell, frame rate | 60 px at 1080 wide, 60 fps | same |
| Trails per hook | 5, overlapping | same |

## Make it
```bash
earshot make "a tiny soft digital tick" -o tick.wav
python3 ~/.claude/skills/pixel-square-hook/scripts/pixel_hook.py --out squares.mov --color "#2976E3" \
  --dur 2 --avoid 60,760,1020,1180 --tick tick.wav          # avoid = text or face box, px; repeatable
ffmpeg -i clip.mp4 -i squares.mov -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p[v]" \
  -map "[v]" -map 0:a? -c:v libx264 -crf 16 -c:a copy out.mp4
```
- Another pattern: change `--seed`. White (the default) can be tinted in Premiere or After Effects.
- Match `--fps` to the edit; at 30 fps the run is visibly less smooth.
- Behind the person: background, then squares, then the matted person (`edit-video/toolkit`).
- Sound: mix `squares.wav` low under the voice, with a soft whoosh and thump on the big word. Skip it if the
  user says no SFX.

## Check before delivering
1. Tile every 3rd frame of the first 1.5 s: is the head the strongest square, and the tail paler step by step?
2. No square touches the face or text in any frame, and all stay in the safe zone.
3. The last trail has faded before the next beat (the script warns if `--dur` is too short).
4. Tell the user you cannot hear the sound, so they should judge it.
