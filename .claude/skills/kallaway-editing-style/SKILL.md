---
name: kallaway-editing-style
description: Fast, information-dense vertical style in the manner of Kallaway - charcoal or off-white ground, one red accent, underlined title on top, one live diagram in the middle, speaker card with 1-2 word captions at the bottom. 17 ready scene types (funnel, crowd, pipeline, graph, profile, prompt, roadmap, calendar, CTA). Use for "Kallaway style", «سبک کالاوی», business/marketing explainers, or when every sentence should become a diagram.
---

# Kallaway editing style

Best for: business, marketing, creator and tech talk with many concrete nouns. Poor for: emotional stories, slow interviews, beautiful sets.
Not a copy of a person: use the user's own face, brand and claims. Never use his footage, name or handle in the result.

## The system [verified, see references/lesson.md]
- **Share**: about 72 % full-screen graphics, 28 % face with text. Something new every 0.5–1 s.
- **Layout**: title top (y ≈ 300–440), diagram centre, speaker card bottom with the head slightly above the edge, 1–2-word caption right above the head. Same place in every scene.
- **Title**: at most 6–7 words. Small line, then the key phrase bigger, with a red underline drawn from the centre. Line 2 starts 0.43 s after line 1.
- **Colour**: near-black or off-white ground, ONE accent (red), green only for money or "good". Switch the ground when the thought changes.
- **Shapes**: circle = person, rounded square = thing, pill = emphasis or button.
- **Motion**: lines draw, items arrive one after another, camera follows the line. No bounce.

## Workflow
1. Cut tight (`cut.py --pad .02 --gap .2`), reframe, palette. For the user's brand pass `--brand`; keep green for money.
2. `python3 tools/retention.py cut.words.json plan.json`. Then give every sentence one scene from the table.
3. Show the plan (`engine/plan.py`) if the user wants to steer.
4. Build with `references/components.md`: every entry has a working JSON example. Start from `examples/kallaway.spec.json`.
5. Stills → fix → MP4 → `sfx.py sheet` → mix → `qc.py`.

| The sentence contains | Scene |
|---|---|
| one product, tool or idea | `kobject`, `korbit` |
| a video, app, screen | `kphone`, several: `kvideos` |
| steps that narrow, a list | `kfunnel` |
| words being written | `kscript`; an AI request: `kprompt` |
| numbers over time | `kgraph` |
| a creator or account | `kprofile` |
| cause → effect → money | `kpipeline` |
| a choice | `kselect` |
| audience, reach, "most people" | `kcrowd`; one person reaching many: `kring` |
| trade between two sides | `kexchange` |
| journey, plan | `kroadmap`; dates: `kcalendar` |
| comparison, balance | `kscale` |
| "but", "here's the thing" | `kword` on the face |
| last line | `kcta` |

## Rules that keep it good
- One diagram per sentence, and it must react to the verb.
- Put a `kword` face shot at each change of thought (about every 4–6 scenes).
- Bars and numbers must match what was said. No invented data; no real logos without the user's files.
- Captions over the head are 1–2 words; the title is the thought. Never both saying the same whole sentence.

## QC
- [ ] Title readable in 1 s; underline on the key phrase only
- [ ] Only one red thing asks for attention at a time
- [ ] Every scene changes at least once per second or is shorter than 1.5 s
- [ ] Ground changes match the argument
- [ ] Speaker card is steady, eyes visible, caption clear of the hair
- [ ] `qc.py` passes; you watched all of it with sound

`references/lesson.md` (evidence, finished-edit breakdown, cue sheet, mistakes) · `references/ADAPT.md` · `references/TROUBLESHOOTING.md` · `references/ENGINE.md`
