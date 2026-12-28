---
name: pako-character
description: The user's finished, rigged 3D character Pako (Pako Frames) - body and face rig, hand gestures, Persian lip-sync, renderer. Use for ANY video, scene, image or animation with Pako, and for any change to his look (hair, clothes, face, colours). Never remodel him from scratch.
---
# Pako
Kit: `/home/user/pako-character` (if missing, ask the user for `Pako_Character_Kit.zip` and unpack it there). Read its `README.md` first.

## New scene
1. Copy `shots/new_shot.py`. Write the line; pick the clearest take with `shots/cast_voice.py`, or use the user's recording via `from_recording`.
2. Block the shot: expression first, then gestures on the stressed words, small counter-move before each accent, head leads chest, blinks on head turns.
3. `preview` the whole shot, view a contact sheet; check hands stay in frame (vertical frame is about 1.05 m wide at 4.2 m, fov 25) and arms do not move before their gesture starts.
4. One full-quality still, then render in the background. Speed on 4 CPU cores: about 20-35 s per 1080x1920 frame, slower while anything else runs.
5. Mix with `shots/test_shot/mix.py` as the pattern (voice -15 LUFS, soft foley), QC the MP4, deliver MP4 and ZIP.

Rules: keep face, hair, outfit, colours and proportions as in `ref/character_sheet.png`; `Look.studio()` (light of the sheet) is the default; new sets = subclass `Look`, override `world()`; no light source may show its unlit back in frame.

## What the user wants from his hair
Thick, chunky locks like the sheet everywhere, **including the nape and lower sides**; lowest back locks curved (bow outward, sweep in to a pointed tip), not hanging straight; no strand on temple or cheek that is separate from the hair mass. When one area is corrected, check the same fault in all four views at once instead of waiting for the next request.

## Changing the model
Work inside `build/`. Copy the file you edit and `asset/pako.npz` first.
1. `hair.py` holds traced centre-lines: `FRONT`, `SIDE` (mirrored to both sides), `BACK`. Points are root to tip on a 5x enlargement of the sheet (y = 653 - 0.2b); then half width, lift above the head, and an option/flick value. Broad locks are 14-18.5 half width, fine tips 9-10.
2. Look: `python3 try.py geo tex`, then `python3 closeup.py ../cache/neck.jpg` (zoom on the nape; other areas by box and view), then `try.py v1 v2 v3 v5`. After a shape-only change `geo` is enough.
3. `python3 -c "import hair; print(hair.loose())"` must print `[]`.
4. `python3 build.py`, then from the kit folder `shots/checks.py looks OUT.jpg` and `poses OUT.jpg` (hair against brows, hood and shoulders).
5. `python3 shots/compare_versions.py OLD.npz OUT.jpg 0 30 60` shows whether the change is visible in a finished shot. Re-render if it is.
6. `python3 -m pako.gltf`, `python3 viewer/build_viewer.py`, refresh the pictures in `ref/`, rebuild the ZIP.

Traps
- The renderer skips frames that already exist: use a new, empty frames folder after any model change, or old and new hair get mixed in one video.
- Settle all hair changes and show the user the comparison picture before the hour-long render.
- An error in `hair.py` leaves the old pictures in place. Check that `try.py` printed its `parts` line before judging an image.
- Curved nape locks: control points bow outward, then in; taper from 42 % of the length (`tp=.42`). Curving opens gaps: move neighbours until tips overlap, and give the outer locks a higher lift so they cover the straight corner locks.
- Side locks that end at the back corner show as ragged strips from behind; let their ends dive under the back locks (the `np.minimum(..., np.interp(...))` clamp in the SIDE loop).

Known differences from the sheet: hair slightly fuller at the lower back corners, side flicks a little sharper; with raised brows the front curl covers the outer end of one brow.

Building a different character: skill `character-from-sheet`.
