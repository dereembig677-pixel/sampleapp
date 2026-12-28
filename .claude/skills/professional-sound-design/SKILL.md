---
name: professional-sound-design
description: Complete sound pass for edited short-form video - cue sheet, whooshes, textures, risers and hits, ducked music, stems, -14 LUFS master - following Joseph's four-pass method with his levels. Use for "sound design", SFX, whoosh, music under a voice, «صداگذاری», when an edit feels flat or too noisy, or as the last step after the picture is approved.
---

# Professional sound design

Sound makes movement believable. Start only when the picture is locked. If the user's rule is "no sound effects", ask before adding any; voice + music alone is `--no-sfx`.
You cannot hear. Measure, follow the levels, and give the user 5 timestamps to check with headphones. Never say it "sounds good".

## Protocol [verified, 5:24–9:52]
1. Watch the video frame by frame: list every cut, movement, text entry, object, reveal.
2. Ask at most 2–3 questions: loudest moment? music mood? any sound they hate?
3. Make the **cue sheet** before any audio: `python3 engine/sfx.py sheet out.cues.json cues.md` (for engine renders). For another video, write the JSON by hand: `[{"t":2.03,"what":"pan to graph","sound":"whoosh","kind":"movement","peak":true}]`.
4. Four passes, in this order: **whooshes → textures → risers and hits → music**.
5. Mix, listen by numbers, let the user mark corrections by timestamp, change only those.

```bash
python3 engine/sfx.py mix voice.wav out.cues.json mix.wav --library my_sounds/ --music song.mp3 --spec edit.spec.json --stems stems/
#   --off 3,7 removes cues   --risers 5.0,21.4   --music-under duck|aroll|all   --no-sfx   --sfx-db -3
```
**Sounds**: real recordings beat synthesis. Put licensed files in a folder named like the cue sounds (`whoosh.wav`, `whoosh-1.wav`, `ui_click.wav`, `pop.wav`…); they replace the built-in synthetic ones and are aligned on their loudest frame. The user's `sound-effects` skill holds a CC0 library. Free starter list: 5 whooshes, 3 mechanical clicks, 3 sci-fi, 3 UI, 2 risers, 2 hits.

## What gets which sound
| Event | Sound | Level (peak dB) |
|---|---|---|
| cut with movement | whoosh, **peak exactly on the cut / fastest frame** | -12, never above -10 |
| huge or rare move | airy, long whoosh | -12 to -19 |
| text pops | pop, soft click | -11 to -16 |
| letter by letter | gears; typing: keyboard | -13 |
| UI element, button | UI click, confirm | -12 to -14 |
| change inside an animation | sci-fi click | -7 to -12 |
| several objects | one sound per object, not one for all | |
| line, highlighter | swish / marker | -16 to -18 |
| money / mail / photo | cash / notification / shutter | -9 to -13 |
| new segment (≈5 s after the hook) | riser + hit; suck-back | -5 to -8 |
| conclusion, success | bell or low hit | |
| music | last, about 19 dB under the voice | |

## Rules
- One impact per scene. A sound for every movement is noise: he removed 7 clicks and 5 whooshes in his own revision.
- Match size: small icon, small sound; full-screen move, full sound.
- Real-world sound first (paper, camera, keyboard), effects second.
- Never the same whoosh twice in a row; vary pitch and file.
- If it clips, lower the hit. Never the voice.
- Music: his guide says none under full-screen graphics; two of his finished edits run it through quietly. Default here: `duck` (present, lower under graphics). Strict version: `--music-under aroll`.

## Style presets
Fast explainer: many small UI sounds, few risers. Premium: low whoosh tail, pluck, music drop on one sentence. Illustrated/Iman type: ambience per scene + UI pops + hollow impacts. Documentary/Vox type: whoosh only for real camera moves, paper, highlighter, gears for writing. Minimal: soft clicks and music.

## QC
- [ ] -14 LUFS ±1, true peak ≤ -1 dBTP (`engine/qc.py final.mp4`)
- [ ] Every whoosh peak within 1 frame of its cut
- [ ] Every word is clear on a phone speaker (all effects ≥ 6 LU under the voice around them)
- [ ] No cue without a visible reason; no two impacts within 1 s
- [ ] Music starts and ends on purpose, no click at the edges
- [ ] Licence of each sound and song noted
- [ ] Stems saved for revisions

`examples/`: the same video before and after, with cue sheet and stems. `references/lesson.md` · `references/ENGINE.md` · `references/TROUBLESHOOTING.md`
