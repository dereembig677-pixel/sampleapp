# Lesson breakdown: 02-Kallaway-Editing-Style

Source: Joseph's course file `02-Kallaway-Editing-Style.mp4` (426x240, 21:13), studied from start to end: full transcript plus frame sheets, key moments frame by frame.
Watch it: https://drive.google.com/file/d/1Fyo30SpWa6kn8bjjaObdIyDRGZiIE2O_/view (the owner's Drive; may stop working). Times are minutes:seconds in that file.
**Evidence**: a time stamp = heard or seen there. "measured" = read frame by frame. "estimate", "assumption" or "claim" = not verified. Everything without a mark in SKILL.md about commands and parameters is this skill's own implementation, tested as written in `../DEMO-RESULTS.md`.
The course video itself is not copied here. The visual style of the *lesson video* is not the goal; only what it teaches.

**This file was only available in 426×240.** Layout, order, timing and colours by eye are reliable; exact font sizes, corner radii, textures and thin lines are estimates (marked ~).

| Time | What he says / shows | What to learn |
|---|---|---|
| 2:10 | A new element or scene every 0.5–1 s; 28 % face, 72 % full screen | Density is the style |
| 2:36 | Same layout in every animation: text top, animation centre, speaker bottom | The eye never searches |
| 3:05 | Small line, important phrase below, red underline | Title pattern |
| 3:45 | Circles for profiles, rounded squares everywhere, pills for emphasis | Shape = meaning |
| 4:18–7:32 | Scene types: object 4:18, phone/video 4:30, several videos 4:45, list/funnel 5:01, script, graph 5:24, profile 5:38, AI prompt 5:46, pipeline 6:14, UI selector 6:27, user field, 3D brain 6:51, circular lines 7:01, roadmap 7:11, calendar 7:19, metaphor 7:32, CTA | The menu in SKILL.md |
| 15:01–15:28 | Planning page with every line; about 15 minutes | Human plans |
| 16:01–16:43 | Title + underline; transitional line on the face; then white theme | Switch of ground = switch of thought |
| 19:35 | Finished edit | Breakdown below |

## Finished edit, step by step (19:35 onward)
Title and funnel: line 1 writes on over 0.85 s, line 2 starts 0.43 s later, underline 0.4 s from the centre, funnel rings rise 10–12 frames each → influencer with a growing ring of users → white circle closes, users turn green, $ tile → face → white theme with two people exchanging → line running video → button → mail → money, camera follows → crowd for "traffic" → face → funnel again.

## His cue sheet
0.08 UI tick · 1.22 thin swish · 1.80 dull click · 3.12 UI confirm · 4.66 sci-fi whoosh · 5.96 cash register · 11.44 line swish · 15.22 dull pop · 17.22 mail notification

## What we rebuilt differently
The 3D brain is a flat icon with orbit lines (`korbit`). The head breaking out of the card needs a cut-out of the speaker: supply a transparent `.webm`; without it the card is a clean crop.

## Mistakes
- Two accents. Red loses its meaning.
- Titles longer than 7 words, or a title that repeats the caption.
- Diagrams that only decorate ("AI" → a robot). Show the relation in the sentence.
- Same density in a calm video: it feels like shouting.
- Diagram enters complete. Build it piece by piece with the words.

## Annotated example (our own render)

![demo sheet](../examples/kallaway.sheet.jpg)

- **0.0–2.6** title writes on, key phrase underlined; rings of the funnel rise on their words; caption of 1–2 words above the head.
- **2.6–6.3** one person, growing ring of users; on "right people" they turn green and the money tile closes over the centre.
- **6.3–7.3** `kword`: rest on the face, one big word.
- **7.3–11.8** white ground because the thought changes; line runs from node to node and the camera follows it; money is the only green.
- **11.8–13.8** crowd for "traffic".
- **13.8–end** CTA card, speaker card back in its place.
