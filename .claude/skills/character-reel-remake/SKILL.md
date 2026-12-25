---
name: character-reel-remake
description: Recreate a reference reel from scratch in code, starring the user's own 3D toy/Roblox-style character (tan blocky face, brown curly hair, black hoodie, cream trousers), with the reference's sound effects, in Persian or English. Holds the finished "تو داری رشد می‌کنی / You are Growing" reel as an editable template, the character's cut-out assets, and the lessons from the user's corrections. Use whenever the user mentions their character, "my character", "کاراکترم", the growing / رشد می‌کنی reel, wants new text, another language, another expression or pose for it, asks to "make exactly this video" from a reference with a character of theirs, or complains that a character does not look like the reference sheet. Also use it for choosing Persian fonts from their Drive folder.
---

# Character reel remake

One finished, working example plus the method behind it. Two kinds of job:

- **A. Change the existing reel** (words, language, expression, colours): use the template, minutes of work.
- **B. A new reference video, same character**: reuse the character and the render pipeline, write a new scene.

Read `references/lessons.md` before touching the character or Persian text: it lists what the user corrected and what went wrong.
Read `references/scene-guide.md` when editing `scene.js` or writing a new scene.

## What the user asked for (keep to it)

1. **"Recreate it, don't just delete the person and add me."** Every visual is rebuilt. No pixel of the reference video goes into the output or into an image generator; only its audio track is reused, stream-copied.
2. **"Exactly this."** Same shots, timing, camera moves, text entrances and glitches, checked frame against frame.
3. **The character must match their sheet.** An AI redraw of the face was rejected as not resembling it. Use the real head from their artwork.
4. **Persian uses fonts from their Drive folder** (one zip, `فونت.zip`). `get_fonts.sh` reads the zip's Drive file id from the environment variable `PERSIAN_FONTS_DRIVE_ID`; if it is unset, ask the user for the link. This skill lives in a public repository and the fonts are licensed, so never write the id, the link or a font file into it. Chosen here: Peyda (Light/Regular against Black) and Hediyeh for the handwritten accent.

## A. Change the existing reel

```bash
K=<this skill's folder>
bash $K/scripts/new_project.sh /path/to/project fa      # or en; third argument: another reference mp4 for the audio
cd /path/to/project
node shot.js F 6,30,95,140,175,206,235 && python3 sheet.py F F.jpg 7 280     # quick look at chosen frames
bash render.sh                                          # all frames, 4 browser workers
venv/bin/python -W ignore composite.py                  # motion blur, glitch frames, dither
bash mux.sh out.mp4 && bash verify.sh out.mp4           # H.264 + original audio, then the checks
```
Render and composite take a few minutes together, so run them in the background.

| To change | Edit |
|---|---|
| Any word, size, baseline, card label | `scene/copy.js` |
| Fonts per weight | `scene/lang.css` |
| Expression, eyes, mouth, head position | `build_character.py`, then `pack_assets.py` |
| Timing, camera, shapes, colours | `scene/scene.js` |

To make a new language, copy a folder in `assets/lang/`. Keep the word count per line, because each word enters on its own sound.

Persian copy in the template: «تو داری **رشد می‌کنی**» · «ولی سودت نه» · «مشتری بیشتر یعنی **کار** بیشتر» · «هزینهٔ عملیاتی **بیشتر**». It is written as natural speech rather than translated word for word; do the same for new lines.

## B. A new reference, same character

1. **Study it.** Dump every frame, build contact sheets, list cuts, and note for each element the first and last frame of its move. Read positions off full-size frames.
2. **Start a project** with `new_project.sh dir fa new_reference.mp4`, then replace the shots in `scene.js` using its helpers. `render.sh`, `composite.py`, `verify.sh` and `qa.py` contain this reel's frame count (243), blur ranges, cut and glitch frames: update them.
3. **Character.** The seated three-quarter cut-out fits any similar shot. For another pose see "New pose" in `references/lessons.md`.
4. **Compare as you go**: `qa.py` puts the reference above the render for the same frames. Fix the largest difference first.

## Before delivering

- `verify.sh` reports 1080×1920, 30 fps, the reference's frame count, and "audio identical to the reference".
- Look at `check_ref.jpg` and `check_sheet.jpg`, then three full-size frames: spelling, reading order, half-spaces, nothing touching the headline, face identical to `character/sheet.png`.
- Save the video in the user's working folder, send it, and list the Persian wording so they can correct it.
- Say plainly what still differs from the reference or the sheet.
