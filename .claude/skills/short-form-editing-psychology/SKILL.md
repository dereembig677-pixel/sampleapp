---
name: short-form-editing-psychology
description: Retention and storytelling layer for short-form video, from Joseph's psychology lesson. Finds and rebuilds the hook, places pivots, chapters, mini-hooks and rests, and turns a transcript into a line-by-line visual plan with a retention check. Use when a video loses viewers, when asked for a better hook, pacing, storytelling, "make it more engaging", «هوک», «نگه داشتن مخاطب», or as step one before any other editing style.
---

# Short-form editing psychology

Decides WHAT the viewer should feel and see on every line. A style skill decides how it looks. Run this first, then hand the plan to the style.

## Start
1. Ask only what the footage cannot tell you: who is it for, and what should they do at the end? If unanswered, infer both and say so.
2. Get a cut and words file (`references/ENGINE.md`, commands 1–2). Correct names and numbers.
3. `python3 tools/retention.py cut.words.json plan.json` → hook length, pivot, chapters and a first scene idea for each line.
4. Read the transcript yourself and correct the draft. The script finds signal words; it does not understand the story.

## Build the hook (first 5–7 s) [verified 0:51–5:44]
Do all four, in this order:
1. **Name the pull**: desire/promise, pain, or fear. Pick the exact words that carry it.
2. **Emphasise**: those words on screen from frame 0, plus one moving picture that shows them literally (growing number, people flowing into a phone, something breaking).
3. **Position**: one proof or hope line within the hook: result, number, client, study. Only true numbers from the user.
4. **Interrupt**: at the hand-over line ("here's the thing…") drop every graphic and return to the plain face. The voice turns from selling to helping.
Then a **chapter animation** tells the viewer how much is coming. If the hook runs past 7 s, cut words, not pictures.

## Build the body [verified 6:01–9:45]
- Cut the body into chapters. Same chapter graphic every time, next item active.
- Every 2–3 s something new must happen: a word, a cut, an object, an answer to the previous line.
- Choose one visual per line:

| The line is… | Show |
|---|---|
| context, or "the wrong way" | animation of the wrong thing |
| examples, a list | items popping up as they are named |
| a number, more/less | graph or counter that moves on the verb |
| pivot, opinion, emotion | the face, big caption, nothing else |
| conclusion | face + the strongest phrase, or one clean picture |

- **Rest rule**: three graphics in a row → turn the least important one into face + text.
- Cut any line that neither promises, explains nor proves.
- Last sentence should lead back into the first (loop) or to one single action.

## Check, then hand over
```bash
python3 engine/plan.py cut.words.json plan.html --suggest plan.json   # let the user change the plan
python3 tools/retention.py check edit.spec.json cut.words.json          # gaps > 3 s, three graphics in a row, face share
```
If the user has no style, build it here with `scenes/psychology.js` (`references/components.md`): `hookflow`, `attention`, `chapters`, `proof`, `timeline`.
Pairs with: any style skill. Sound: professional-sound-design (one sound per interrupt, silence works too).

## QC before delivery
- [ ] Muted, the first 2 s say what the video is about
- [ ] The first frame already moves and already has words
- [ ] Hook finished by 7 s; proof is true and supplied by the user
- [ ] Pivot is on the plain face
- [ ] Chapter graphic is identical each time
- [ ] No 3 s without something new, no 3 graphics in a row
- [ ] Nothing on the face; one call to action
- [ ] You watched the whole render, not only the stills

Mistakes, evidence and an annotated example: `references/lesson.md`. Problems: `references/TROUBLESHOOTING.md`. Other languages, brands, audiences: `references/ADAPT.md`.
