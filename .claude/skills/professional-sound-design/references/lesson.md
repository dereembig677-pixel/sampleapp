# Lesson breakdown: 07-AI-Sound-Design

Source: Joseph's course file `07-AI-Sound-Design.mp4` (1920x1080, 17:17), studied from start to end: full transcript plus frame sheets, key moments frame by frame.
Watch it: https://drive.google.com/file/d/1gMIq-mMJollWt8LmUOVm7QqQRg8INJjT/view (the owner's Drive; may stop working). Times are minutes:seconds in that file.
**Evidence**: a time stamp = heard or seen there. "measured" = read frame by frame. "estimate", "assumption" or "claim" = not verified. Everything without a mark in SKILL.md about commands and parameters is this skill's own implementation, tested as written in `../DEMO-RESULTS.md`.
The course video itself is not copied here. The visual style of the *lesson video* is not the goal; only what it teaches.

Available in 1920×1080. The written guide was read from the screen.

| Time | What happens | What to learn |
|---|---|---|
| 0:00–5:24 | Library checklist and written guide | Few, well-named, varied sounds |
| 5:24–9:52 | Demo 1: 25 whooshes, 13 textures; files with 3 variations; user corrections | Protocol and restraint |
| 10:33–13:46 | Illustrated style: ambience per scene, UI pops, mechanical text; 16 whooshes, 14 risers/hits | World sound first |
| 14:00–15:54 | Documentary style: whoosh only on realistic camera moves, clicks/gears for writing, highlighter, crumpled paper | Restraint |

## Whooshes
airy = big and rare · hollow = standard · futuristic = standard · deep = default · long generic = half a riser · organic wind = slow moves · short = rare · synthetic/spacey/water = scene changes

## Textures
text pop → pop · UI → UI click · change inside → sci-fi click · letters → gears · typing → keyboard · one object → scan or click · several → one each · reveal → sci-fi impact · new animation → energy · clip to clip → camera click on the frame · huge reveal → choir · conclusion → success · anticipation → very low alarm

## His corrections in demo 1 (the best lesson in the file)
Remove a click that had no reason · move a whoosh so the peak sits on the transition · sci-fi reveal at -5 dB · hit with reverb and fade-out · bass hit on a camera angle change. The agent then removed 7 clicks, replaced 5 entry whooshes and added 3 angle hits.

Times he reports: 70, 45 and 40 minutes; he says an experienced editor is still faster by hand.

**Contradiction in the course**: lesson 7's guide says "no music under animations, SFX only"; the finished edits of lessons 4 and 8 keep music under them (lesson 8 at -20 dB). Both are offered as settings.

## Mistakes
- Whoosh starts on the cut instead of peaking there.
- Levels judged with normalised files; set them against the voice.
- Riser with nothing at its end.
- Music chosen before the pace of the edit is known.
- Unlicensed trending song in a client file. Add it inside the app instead.

## Annotated example (our own render)

![demo sheet](../examples/sound.sheet.jpg)

Same picture in both files: `before-voice-only.mp4` and `sound.demo.mp4`. `sound.cuesheet.md` lists every cue; `stems/` holds voice, effects and music separately.
Check with headphones: the bar appearing (2.4 s), the curve (5.4 s), the chapter fills (≈12.7 s and 14.2 s), and the quiet pivot at 4.6 s, where nothing but the voice plays.
