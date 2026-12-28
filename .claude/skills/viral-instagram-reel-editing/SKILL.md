---
name: viral-instagram-reel-editing
description: Current viral Instagram-reel style with four scene types - captions only, captions + UI, half screen, full screen - mixed sans and glowing serif-italic captions, numbered chapter circles, sliders, meters, swatches and tracked cards. Use for Instagram Reels, TikTok or Shorts listicles and tips by one speaker, «ریلز وایرال», "3 mistakes" videos, or when the user wants an engaging but clean reel.
---

# Viral Instagram reel editing

The face stays on screen most of the time; designs come to the speaker. "Viral" is a style name: never promise views.

## The four scene types [6:20–6:35]
| Type | Use for | Build with |
|---|---|---|
| Captions only | opinion, pivot, ending | `aroll` |
| Captions + UI | hook, chapters, a small proof | `aroll` + `ui`: `steps`, `slider`, `chip` |
| Half screen | explain while the speaker stays | `half` + `top`: `shrink`, `meter`, `swatches`, `versus`, `icon` |
| Full screen | the few moments that deserve it | `centre`, `track`, `ring` |

Never the same type three times in a row. 5–8 designed scenes per minute are enough.

## Captions
- Lower third, small: 50–60 px sans in #F3F3F3, ONE word or phrase in serif italic accent with a soft glow, on the same line: `"=make you look _cheap."`
- Letters fade in along the reading direction (`"anim":"write"`), word by word with the voice.
- Behind them the picture is blurred and darkened (automatic in `aroll`).
- In half screen the caption sits at the seam, above the head. No free space above the head → `"captionOn":"top"` (caption under the design). Never on the forehead.

## Three-object rule
Main object in the centre, supporting objects at the edges, depth elements outside. Never four things of equal weight.

## Workflow
1. **Cut** hard: `cut.py --pad .02 --gap .2`. A third of the length often goes (his example: 76 → 50 s). Listen to each join.
2. **Design direction**: accent (from footage or brand), two fonts, light or dark ground. One line for the user, not a questionnaire.
3. **Plan page**: `tools/retention.py` → `engine/plan.py --suggest`. For a list video use this skeleton:
   hook captions + numbered circles in warning red → promise (slider, before/after) → **1** circles fill, title under → explanation (half or full) → **2** … → **3** … → closing line with all circles filled.
4. **Ask once which assets you need** (logos, screenshots, B-roll) before building.
5. Build scene by scene from `examples/reels.spec.json`; parameters in `references/components.md`. Look at stills after every 3 scenes.
6. MP4 → timestamped revisions → sound (UI clicks, whoosh on each half screen, soft pops; music about -20 dB) → `qc.py`.

## QC
- [ ] Hook words on screen from the first frame
- [ ] Chapter circles always at the same place and size
- [ ] Half screen opens in ≤ 9 frames, face fully visible below
- [ ] UI not wider than the captions, 60 px between them
- [ ] Everything 25 % smaller than your first instinct
- [ ] Text inside x 60–900, y 250–1420
- [ ] Muted, the reel still makes sense
- [ ] `qc.py` passes; watched on a phone-sized view

`references/lesson.md` · `references/ADAPT.md` · `references/TROUBLESHOOTING.md` · `references/ENGINE.md`
