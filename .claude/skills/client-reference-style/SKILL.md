---
name: client-reference-style
description: Edit Persian clinic and medical talking-head Reels in a warm, restrained style - amber titles, thin dark caption rail, evidence insets, count graphics, light leaks and quiet purposeful sound. Use for clinic, doctor or medical Reels, or when the user says «ادیت دکتر» or names client-reference-style.
---

# Clinic Reels style

Reusable rules, scripts, synthetic sounds and free fonts. It holds no client footage, photos, logo, names or licensed fonts.
Numbers below are for 720x1280 at 29.97 fps. For 1080x1920 multiply lengths by 1.5; for another frame rate keep the seconds.

## With `edit-video`
Its workflow and hard rules win over this file: ask the Joseph question first, nothing on the face, safe zone, -14 LUFS, true peak
-1 dB or lower, no commit or push. Independent style: never mix it with Joseph, Shiraz or another reference. Its colours and thin
caption rail replace the usual ones. Ask before adding sound effects.

## Private client pack
Licensed fonts, logo and approved photos come from the user, never from this skill.
- Unpack a supplied pack to `~/clinic-private/` (`fonts/`, `refs/`). The scripts then use Paykan ExtraBlack / Paykan Regular / Maneli
  from `~/clinic-private/fonts/`. Without it they use the free Lalezar / Vazirmatn / Playpen Sans Arabic: say so to the user.
- Never commit, push, publish or upload anything from the pack. Never reuse a reference's people, photos, dialogue, logo or music.

## Story
Watch and transcribe the raw clip first. Keep medical claims, names and terms exactly as spoken; ask about unclear words; add no claims.
Order: risk or mistake (0-7 s), condition, real question, promise ("two tests"), then for each point: definition, visual evidence,
what it means, consequence. End with name, follow request, logo on black. About 20 shots in 82 s; speech decides the cuts.

## Picture
- Slow push-in 1 to about 1.09-1.15 per wide shot. Close angles stay still. Most changes are direct cuts.
- Amber light leak: 7 frames, at most about one per 15 s, on section changes. Film gate: 5 frames, at most twice.
- Warm natural skin, dark cool background, protected highlights. One short black-and-white moment for a warning.
- Evidence photo: rounded card (radius 29) below the caption rail, scales in .34 to 1 over 9 frames and reverses out.
- Gold dashed pointer draws over 10 frames towards the detail, held, 4 frame fade. Count digits get a moving light fan.

## Text
- Titles: display face, orange `#EB8D48` for the key word, the rest white, soft dark extrusion down-right.
- Pill: brown `#7C3E19` behind white text, springs up from +40 px (table in `style.json`). Script face for one or two words only.
- Titles reveal right to left in chunks over about 6 frames, each settling +8, +2, 0 px at 32, 73, 100 % opacity.
- Captions: one short phrase (about 1.2 s) in a 528x37 dark rail, replaced directly. No karaoke, no bounce, no sound.
- Keep RTL order, ZWNJ, Persian ی and ک and Persian digits. Fit each box to the text's natural proportions; never stretch.
- The coordinates in `style.json` suit a wide shot. Move rail (`dy`), titles and cards for every clip so they stay off the face.

## Sound (`sound/`, all synthetic, peak -3 dBFS)
Set each effect's peak: shutter -12 (about 38 ms before a leak), impact -20, gleam -17, plip -21 and snap -13 on photo cards,
spark -13 at the pointer tip, ratchet -21 before the film gate, brush/rise/sting -18, key -24 on titles. Nothing on captions.
Music: licensed only, quiet, ducked about 3 dB under speech.

## Scripts
Keep jobs outside the skill folder. Fonts in a job are `display`, `body`, `script` or a path.
```bash
python3 scripts/editor.py job.json raw.mp4 proof.mp4     # start from example.json; replace every text and time
python3 scripts/mix.py proof.mp4 cues.json mixed.mp4     # [[seconds,"shutter",-12], ...]
```
Layer kinds: push, mono, band, text, caption, image, matte, arrow, burn, leader, two. Each has `in` and `out` (exclusive) frames.
`editor.py` makes a 720x1280 proof. Deliver 1080x1920 with layers rebuilt at that size (`edit-video` toolkit), not an enlarged proof.
`screen/`: leak, film gate, count and pointer as black-background clips for screen blending.
Before delivery check full-size frames for face overlap, Persian joins, spelling, flashes, loudness and voice clarity.
