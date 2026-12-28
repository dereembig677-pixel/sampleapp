---
name: premium-talking-head-editing
description: Cinematic premium talking-head reel - opens on a slow pull-out, name card, warm palette taken from the set, one special phrase per caption, soft cast shadows, designed three-part diagrams and textured B-roll. Use for experts, coaches, doctors, founders, authority or personal-brand reels, «ادیت پرمیوم», "make it look expensive", when one person speaks to camera.
---

# Premium talking-head editing

Calm, warm, designed. Every graphic looks lit by the same window as the speaker. Target 30–60 s.

## Numbers to build with [measured or shown on screen]
- Share: face + text 57 %, B-roll 24 %, full-screen graphics 18 %.
- Frame 0 at 117 %, settling to 100 % (`"open":true`). Later face shots start at 104–110 %.
- Name in the first second, lower left, once. A guest goes lower right.
- Topic word on screen by 0.5 s, 0.1–0.3 s before it is said. First designed picture at about 2 s, showing the hook's promise literally.
- One caption page = one clause = small filler line + ONE special phrase. Centred on the chest, 44–66 % of the height, never on the chin.
- Word: 7–9 frames, blur 10 → 0, rises 10 px, no overshoot. Words land in places already reserved, so nothing jumps.
- Cut between graphics: 2 blurred frames out, hard cut, 6–7 frames in.

## Workflow
1. Cut (`cut.py --pad .03 --gap .3`), reframe with `--face-y .34`, palette. If the accent comes from skin or a random object, pass `--brand`.
2. Optional but strong: `short-form-editing-psychology` for the hook and rests.
3. Plan with this rhythm: open face → payoff picture → face → diagram → B-roll → face ("but here's the good news") → what to do → end.
4. Build. Start from `examples/premium.spec.json`, parameters in `references/components.md`:

| Line | Scene |
|---|---|
| "three things / parts" | `circles` rising on the diagonal, each named as spoken |
| a limit, "not enough", "the problem is" | `threshold` (pill on a dotted line, marker fails or passes) |
| examples of people, places, moments | `stills` with the jumping selector |
| "you can learn / do this" | `personring` with tags |
| more / less | `bars` |
| experience, work, daily life | `broll`, slightly darkened, blurred edges |
| turn, promise, conclusion | `aroll`, one phrase |

5. Stills → MP4 → sound → `qc.py`. Then one timestamped revision round.

## Sound for this style
Low whoosh tail on the opening, pluck on the name, gears only under a letter glitch, soft clicks and pops at -11 to -16 dB, pan whoosh peak ON the cut. Dropping the music out for one key sentence is stronger than a louder hit. Levels: `references/lesson.md`. Ask first if the user's rule is "no sound effects".

## QC
- [ ] First second: movement, name, topic word
- [ ] One special phrase per page, gold/accent never on filler
- [ ] Every graphic uses only palette colours and the same light direction
- [ ] Captions off the chin in every shot, including close-ups
- [ ] Face returns after at most two graphics
- [ ] B-roll shows what is being said, not just "nice footage"
- [ ] `qc.py` passes, and you watched it on a phone-sized view

`references/lesson.md` · `references/ADAPT.md` · `references/TROUBLESHOOTING.md` · `references/ENGINE.md`
