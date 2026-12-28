# Lesson breakdown: 08-Viral-Instagram-Reels

Source: Joseph's course file `08-Viral-Instagram-Reels.mp4` (1920x1080, 17:16), studied from start to end: full transcript plus frame sheets, key moments frame by frame.
Watch it: https://drive.google.com/file/d/1gQ9uslPiSNjrXdGVljqm2l9-Y3zVG62N/view (the owner's Drive; may stop working). Times are minutes:seconds in that file.
**Evidence**: a time stamp = heard or seen there. "measured" = read frame by frame. "estimate", "assumption" or "claim" = not verified. Everything without a mark in SKILL.md about commands and parameters is this skill's own implementation, tested as written in `../DEMO-RESULTS.md`.
The course video itself is not copied here. The visual style of the *lesson video* is not the goal; only what it teaches.

Available in 1920×1080.

| Time | What he says / shows | What to learn |
|---|---|---|
| 1:15–1:53 | Three things to define: captions, animations, on-screen animations; captions in the lower half with a highlighted word | Write a small style document first |
| 2:31–2:43 | Three-object rule; 100+ inspiration pieces | Composition + taste library |
| 3:05–3:07 | On-screen: background darkens and blurs, animation in the lower half | Automatic in `aroll` |
| 4:25–4:57 | Cut with ~20 ms padding; 76 → 50 s; took 24 min | Tight cut decides the pace |
| 5:51–6:29 | Planning page: accent, fonts, four scene types | Plan page |
| 7:00–8:34 | Plan of the finished edit: slider, chapter circles, camera to text, play icon snapping 25 % smaller, one lit segment, swatches, orbiting luxury logos | One idea per line |
| 9:18 | Ask Claude which assets it needs | Step 4 |
| 13:26 | Music at -20 dB | |
| 13:42–14:30 | Finished edit | Below |

Times he reports: cut 24, plan 15, animation 40, sound 25 minutes; about 20 minutes of it his own work.

## Seen in the finished edit
Special word inline in blue serif italic · letters fade left to right · half screen opens from the top, split at 50 % · one circle wipe to full screen (14:19) · captions at the seam above the head · the three circles return for each chapter.
Our build uses pan cuts instead of the circle wipe.

## Mistakes
- Full screen all the time: the viewer loses the person.
- Big icons, big shapes, pure black/white/red: his own three "beginner signs".
- Glow on every word.
- Effects used often. Kept for one moment, they feel special.
- Real brand logos without rights. Use neutral names or the user's files.

## Annotated example (our own render)

![demo sheet](../examples/reels.sheet.jpg)

- **0.0–2.4** hook: circles outlined in red, serif words glow on the same line as the sans.
- **2.4–4.8** the cursor drags the slider exactly while "professional" is said.
- **4.8 / 11.4 / 16.4** chapter circles: same place, one more filled.
- **7.3–9.0** full screen: camera moves from the picture to the words.
- **9.0–11.4** half screen: the tile snaps smaller on "25 percent". The speaker has no free space above the head, so the caption sits under the design (`captionOn:"top"`).
- **13.4–16.4** nine segments load, only one lights.
- **18.3–21.8** a swatch lands on each colour word.
- **21.8–end** all three circles filled, "expensive." is the biggest word of the reel.
