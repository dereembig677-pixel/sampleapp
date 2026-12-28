---
name: minimal-talking-head-editing
description: Minimal, text-led talking-head style (Arthur Brooks type) - lots of empty space, five words or fewer, one serif-italic word, thin lines that run into words, stroke illustrations, paper/dark/blue grounds, glowing line graphs. Use for ideas, philosophy, psychology, quotes, calm education, «سبک مینیمال», "clean and simple", or when a video has too many effects.
---

# Minimal talking-head editing

One idea on screen at a time. If something can be removed and the line still works, remove it.

## Rules
- **Five words or fewer** per line. The main word is big and centred; the others tuck in close to it.
- Two fonts: clean sans for all text, serif italic for ONE special word. Persian: no italic, use weight and colour.
- Grounds: paper, near-black, or one full blue card. One accent colour. Change ground only when the thought changes.
- Lines are the signature: a thin line runs, is interrupted by the word, and continues. The camera follows its dot.
- Illustrations are single-colour strokes, centred, or on one side with a half circle.
- Graphs: dark, thin glowing line, one ball, the camera follows it. No legend, one label.
- Announcing something → stay on the face. Describing it → show it.
- Hold the last state 0.4–0.8 s. Silence and stillness are allowed here; freezing for more than 1.2 s is not.

## Workflow
1. Cut (`cut.py --pad .03 --gap .35`): calm, not breathless. Reframe.
2. Split the script into beats of 2–5 s (`tools/retention.py cut.words.json plan.json`), one idea each. Around 15 beats per minute.
3. Reduce every beat to 1–5 words the viewer must remember. Write them before choosing a picture.
4. Choose the scene:

| Beat | Scene |
|---|---|
| key statement, definition, quote | `textcard` (`quote`, `box`, `ground:"blue"`) |
| flow, time, straight/curved path | `lineword` |
| steps, growth, levels | `staircase` |
| a thing in the mind or body | `illustration` (`brain`, `hourglass`, `spiral`, `eye`, `head`, or your own `asset`) |
| change over time | `glowgraph` (`fall`, `rise`, `ucurve`, `peak`, `flat`, or real `points`) |
| one object + words | `objecttext` |
| memory, history, emotion | `broll` or a public-domain painting with `texture`, `desat`, slow camera |
| turn, personal claim | plain `aroll` |

5. Build from `examples/minimal.spec.json`; parameters in `references/components.md`. Stills → MP4 → sound → `qc.py`.

## Sound
Cinematic, quiet music. Soft click for text, highlighter for boxes and graphs, soft whoosh for ground changes. Fewer sounds than any other style. Voice-only is a good version too.

## QC
- [ ] No frame has more than one idea or two text sizes
- [ ] At least half of each graphic frame is empty
- [ ] Only one serif word per page
- [ ] Lines meet words with an even gap on both sides
- [ ] Graph shape is honest: a concept curve carries no fake numbers
- [ ] Paintings/photos: public domain or licensed, source noted
- [ ] No jump between two graphics: the last position leads into the next

`references/lesson.md` · `references/ADAPT.md` · `references/TROUBLESHOOTING.md` · `references/ENGINE.md`
