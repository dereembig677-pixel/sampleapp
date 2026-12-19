# Sink-box reel — Style C edit (refs 22–24 playbook)

Final: `output/sink-box-styleC.mp4`. It is 1080×1920, 30 fps, 23.9 s, H.264 CRF 15 + AAC 192k, −14.0 LUFS, true peak −3.4 dBTP.

**Main style:** C (ref 24, street walk-in, tracked 3D keywords). Why it fits:
- The footage opens on a walk-in.
- It has three natural cuts on sentence boundaries, which carry the three light-leak flashes.
- It has two contrast lines, «به‌جاش» and «ولی اینجا», like the reference's «ولی اینجا».

**Borrowed from A/B:** none, beyond what C already shares with them (the red label bar, plain white captions). Adding A/B devices would make the edit inconsistent.

**Palette:** the reference's own blue / gold / dark red. This is a user-approved exception for this project, not a standing preference.

## Section map (frames @30 fps)
| Section | Frames | What happens |
|---|---|---|
| 1 Hook | 0–265 | HUD block in the lower third, mirroring C's SHIRAZ block and raised into the safe zone. The red pill opens f2–20, with word-by-word captions inside. The helper «هیــچ ترفنــدی» appears at f2 and f26 and fades out at f78–82. The blue 3D «خط‌وخش» pops R→L from f44 on its spoken word, in non-joining clusters «خط | و | خش», 3.5 f stagger. A rotating 3D sink box (60°/s) sits behind the word's end. Light sweeps run at f75–98 and f159–166. «ضــدِ» wipes in R→L on «ضدخش» (f146), so the block reads «ضدِ خط‌وخش». The gold «بــه‌جــاش» is tracked to the wall behind the subject (anchor f101; keyframes −2/+1/+3 f) and exits with the camera pan. |
| Flash 1 | 264–269 | The cut at 266 sits under a light leak: −2 lift, −1 full, 0 cut, +1 85 %, +2 40 %. The new shot settles 145→118→106→100 % (+13/+23/+33 f) and starts 60 px high. Music drop, riser, two sub hits (−0.52/−0.23 s) and an impact. |
| 2 Steel | 266–424 | «استیــل» helper + gold «۳۰۴» echoing the SUS304 engraving. The digits drop 40 px in random order (f292–306) inside the plate pre-comp. Push-in 100→108 % (f330–380). Red label bar «سایز ۶۰ تا ۱۲۰» pops at f343 (1 f) and its text wipes R→L over 9 f. |
| Flash 2 | 423–429 | 7 f leak from the top-left, whoosh 2 f before. |
| 3 Close-up | 425–578 | Blue «گوشه‌گرد» parts land from above, R→L, on «گوشه‌هاش / گرده». Linear 6.5 % push. A 2.3× magnifier pops on «کفشم ضدخشه» to show the embossed anti-scratch floor (a cut-out made from the plate). |
| Flash 3 | 577–580 | 3 f. |
| 4 Offer | 579–716 | Gold «ولــی» / «اینــجا» tracked behind the subject, word by word on speech (f650/f656). Blue «۰٪» drops from above the frame in 4 f with motion blur, with helper «ســود». The last 1.8 s zoom out by 7.5 %, and the music fades over 0.35 s. |

**Captions:** CTC-aligned word starts −1 f, using `words.json`.
- Each word rises 10 px from 30 % opacity over 3 f. Phrases hard-cut.
- No captions on flash frames. The first clean frame of a new shot is empty.
- Pre-laid-out, so the line never shifts as words appear (fixes C's jitter).
- Size: 46 px in the pill, 58 px plain. The reference uses 22–32 px.

## Rebuild
1. `python3 make_timeline.py`: builds `timeline.js` from `words.json`.
2. `python3 run_matte.py u2net_human_seg OUT A B`: makes the mattes. It reads frames from `src/NNNN.png`, the 1080 proxy frames for 95–215 and 575–716.
3. `MATTE=… SEGS='{"s1":[99,215,101],"s4":[579,716,650]}' ROI='{"s1":[0,0.6]}' python3 track.py src1080.mp4 track.json`: does the 2D similarity track on background features, with the subject masked out.
4. `FONT_DIR=… NODE_PATH=<global node_modules> node render.js OV 0 716`: renders the transparent PNG layers (`front` / `plate` / `behind`) and `lens.json`. This needs `npm install` (three 0.170).
5. `python3 composite.py RAW.mp4 OV track.json MATTE video.mp4`: does the grade, zooms, matte, layers and flashes. `--frames a,b --jpg DIR` renders previews only.
6. `python3 sound.py voice48.wav mixkit-445.mp3 mix.wav`, then a −3.04 dB gain to reach −14 LUFS, then mux.
7. `python3 qc_side.py ref24.mp4 edit.mp4 qc/`: makes the side-by-side QC sheets in `qc/`.

## Not verifiable / estimated
These could not be checked against the reference and are best estimates.
- **Fonts:** the reference's fonts are unknown. The user's Yekan Bakh and Morabba were used.
- **Easing:** estimated as cubic ease-out from frame positions.
- **Glow and extrusion:** values were sampled from pixels.
- **SFX:** types are inferred from spectral peaks only. All SFX here are synthesised.
- **Tracking:** the reference probably used a 3D camera tracker. This edit uses a planar 2D similarity track, which is accurate on the wall but has no true parallax.
- **Light-leak:** the reference probably used a stock clip. Here it is a procedural radial leak.
- **Music:** the reference track is unknown. "21" by Arulo was used, aligned to the same pad → build → drop structure.
