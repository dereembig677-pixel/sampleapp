---
name: premium-podcast-editing
description: Turns long podcasts and interviews into premium vertical clips - finds the best question-to-conclusion moments, cuts and tracks speakers, then builds question card, name cards, two-font captions, footage-based palette, graphs and textured B-roll. Use for podcast clips, interviews, «کلیپ پادکست», two-speaker footage, clipping for clients, or 16:9 to 9:16 of a conversation.
---

# Premium podcast editing

## 1. Choose the clip
`python3 engine/transcribe.py episode.mp4 ep.json` then `python3 tools/clipfinder.py ep.json clips.json --min 25 --max 75`
The script only shortlists. For each candidate answer in one line: what is the **question**, the **valuable answer or story**, the **new angle**, the **conclusion**? If one is missing, move the edges or drop it. Show the user the best 3 with times unless they already chose.
Keep the meaning: never join sentences so that a guest says something they did not say.

## 2. Cut and frame
- `cut.py` with `--gap .35` (conversation needs breath). Remove "um", restarts, cross-talk.
- One speaker per shot: cut the source per speaker, then `reframe.py`. Nose on the vertical centre line, face in the upper half, slow tracking. Two people in one wide shot: crop each side (`--static --x .3` / `.7`).
- Save as separate footage keys: `speaker` (host), `guest`.

## 3. Look
- Palette from the footage (`palette.py`): one bright and one dark vivid tone, a dull white, a dull black. All graphics use only these.
- Two fonts: thin/regular sans for filler, one display or serif italic for the special word. Choose by market: finance → sober sans; wellness/culture → serif.
- Textures, low strength: rough cloth, halftone, light paper.

## 4. Scene plan
| Moment | Scene |
|---|---|
| hook question | `question` card (guest below, question above, icons, one wavy line) or host `aroll` with `open` + name, left |
| guest appears | `aroll`, name card on the right, `kind:"line"` |
| new speaker | hard cut, 8 % zoom settling in ~8 frames. No whoosh needed |
| answer in parts | `twoobj`, `circles`, `stills` |
| rises / falls | `bars` (rising in accent, falling turns grey) |
| emotion, memory, a place | textured `broll` with `selector` |
| turning point, conclusion | plain face, strongest phrase |

Face for transitions and rest, B-roll for feeling, animation for value. Alternate them.

## 5. Finish
Stills → MP4 → `sfx.py sheet` → mix → `qc.py`. Build from `examples/podcast.spec.json`; parameters in `references/components.md`.
Leave revisions to the end in one timestamped list ("0:05 tone the texture down").

## QC
- [ ] The first 2 s contain the question or the strongest claim
- [ ] Works without having seen the episode; ends on a conclusion
- [ ] Right name on the right person, spelled as the user confirmed; each name once
- [ ] Nose centred, no jumpy tracking, nobody half out of frame
- [ ] Two fonts, one palette, texture hardly noticed
- [ ] Both voices equally loud
- [ ] Rights: the user owns or may use the episode, photos and logos

`references/lesson.md` · `references/ADAPT.md` · `references/TROUBLESHOOTING.md` · `references/ENGINE.md`
