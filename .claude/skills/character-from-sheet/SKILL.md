---
name: character-from-sheet
description: Build a reusable, rigged 3D character from a character sheet or reference drawing in code, without Blender, and match it closely (shape, chunky stylized hair, texture, colour, light). Use for a new character, mascot or avatar from a picture, or when a 3D model must look more like its reference. For Pako himself use pako-character.
---
# Character from a sheet
Working example of everything below: the Pako kit (`/home/user/pako-character`: `build/` model, `pako/` rig, lip-sync, renderer, export). Reuse its code; do not start empty. Learned on one blocky, stylized character, so treat numbers as starting points.

## 1. Measure, do not guess
- Model in the pixel units of the sheet (1 unit = 1 px, scale at the end). Find the centre line of each view and the floor line once and write them down.
- Crop and enlarge the sheet 5x with a grid and trace outlines and hair centre-lines from it. Measure widths on the sheet too: locks guessed by eye came out too thin.
- From the first shape on, build one picture with sheet and model side by side, same box, same scale, for front, 3/4, side and back. Judge only from that picture.

## 2. Hair as thick, sculpted locks
- Head-shaped envelope + dark cap underneath + swept locks: flattened tube along a traced curve, combed ridges, thick in the middle, pointed tip.
- Few broad locks beat many thin ones. Small filler locks only under them, never visible as a row of thin points.
- Order of work: outline flicks, big front curls, sides, back, nape. **The nape and lower sides need the same thickness and curve as the front**; they are easy to forget because the front view hides them.
- Curved, not hanging: bow the lock outward, sweep the tip inward, start the taper early (about 40 % of the length). Layer tiers so upper tips overlap lower roots; that also hides gaps.
- Every lock root must sit in other hair. Test it with a distance check (`hair.loose()`); a lone strand on the face is the first thing people notice.
- Locks traced in one view look ragged edge-on in the next: turn or tuck their ends at the corners of the head.

## 3. Texture, colour and light
- Give each lock its own texture tile so strands run along the lock.
- Preview with light like the sheet's (soft key, light grey background). A correct model under different light looks wrong.
- Compare colours by numbers: 5th, 50th and 95th percentile of matching patches (hair, skin, cloth, shoes, background) in sheet and render. If the render looks flat, the 5th and 95th usually show missing contrast.
- Fine cloth patterns shimmer at video size; check at final resolution.

## 4. Rig and reuse
- Bones, face shapes, hand shapes, mouth shapes for the language, export to GLB, a browser viewer, a scene template, a README and a skill. The user should never need a rebuild.
- Test pictures of all expressions, mouth shapes, poses and hands after every model change: hair can cover brows, cuffs can open, linings can poke through.

## 5. Order that saves hours
1. Fast preview (seconds) until shape and hair are right in all views.
2. Send the side-by-side picture and name the remaining differences honestly.
3. A few full-quality stills in the real scene, colour numbers checked.
4. Only then the long render, alone on the processor, into an empty folder.
If the model changes while rendering, compare old and new model on a few small stills (`shots/compare_versions.py`). If it shows at all, restart; never mix two versions in one video.
- Do not name helper scripts like Python modules (`re.py`, `json.py`); they break imports.
- Deliver MP4 and editable ZIP, and say that the workspace is temporary.
