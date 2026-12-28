---
name: video-design-principles
description: Joseph's 17 design rules as working layouts and an automatic design check for video - typography, 3x3 placement, balance, contrast, 60/30/10 colour, vertical and horizontal layouts, on-screen animations, moodboards. Use when a frame looks amateur, crowded or unbalanced, for layout, font or colour decisions in any edit, «اصول طراحی», or as design QC on a finished render.
---

# Design principles for video editors

Use it in two ways: **design** a scene (below), or **judge** a render (`tools/design_lint.py`). The user's `graphic-design-principles` skill covers print-style theory; this one covers moving frames.

## Decide a frame in this order
1. **One sentence**: what must be understood here? One main thing only.
2. **Count the objects** in the script line [4:47]:
   - one → centre cell, accent colour → `oneobject`, or on top with words below → `objecttop`, or cropped big at the edge → `assetedge`
   - two → balance them. Equal → `twodiag`. One matters more → big front + small grey back → `diagonal`
   - many → same shape, one differs by colour, size or shape → `contrast`
   - a screen/button → camera ends with the control in the centre → `uifocus`
3. **Place** on the 3×3 grid [0:47]: focus in the middle, supporting things on the outer cells. `thirds` shows it.
4. **Type** [0:00]: sans for 80 %, one serif/script/display for the special word. Two families, two or three sizes.
5. **Colour** [2:25]: 60 % ground, 30 % second tone, 10 % accent. Main colour from the brand or the footage.
6. **Depth** [9:47]: blurred, faded shapes top-left and bottom-right, faint grid or halftone. Nothing sharp except the main thing.
7. **Remove** one thing. Then check.

## Fixed layouts
**Vertical, full screen**: main object in the focal cell, blurred elements at the edges, speaker upper third, captions lower third; or half and half.
**Vertical, over the speaker** [10:45]: captions centred at the lower third, UI under them, UI not wider than the captions; darken and blur what is behind.
**Horizontal, full screen** [10:15]: thirds; main UI finishes in the centre box; light ground with dark text reads as higher quality.
**Horizontal, over the speaker** [11:24]: blur and darken one side, equal margins, icon about half the text height, gap = 2 × line spacing, animation as wide as the text. Smaller looks more expensive.

## Find an idea instead of guessing [7:01–8:27]
Collect 10–20 references for the topic → for each write: assets, effects, how it moves → plan every line with one reference next to it → rebuild the logic with your own assets. Never copy a finished design.

## Check a render
```bash
python3 tools/design_lint.py out.mp4 edit.spec.json     # contrast, sizes per frame, balance, colour shares
node engine/render.js edit.spec.json g.mp4 --stills 1.5,4 --guides   # thirds + safe zone drawn on top
```
The colour line should show one tone near 60 % and the accent near 10 % or less. A warning is a question, not an order: a deliberately off-centre frame is fine if text balances it.

## QC
- [ ] Squint test: one thing stands out, and it is the right one
- [ ] ≤ 2 families, ≤ 3 sizes, special style on ≤ 1 phrase
- [ ] Text contrast ≥ 4.5 (large text ≥ 3)
- [ ] Equal outer margins; related things closer together than unrelated ones
- [ ] Accent only on what matters
- [ ] Same corner radius, shadow direction and spacing in all scenes

`references/lesson.md` (all 17 tips) · `references/components.md` · `references/ADAPT.md` · `references/TROUBLESHOOTING.md` · `references/ENGINE.md`
