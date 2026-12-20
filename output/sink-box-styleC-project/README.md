# Sink-box reel — Style C edit (refs 22–24 playbook)

Final: `output/sink-box-styleC.mp4`. It is 1080×1920, 30 fps, 30.1 s (904 frames), H.264 CRF 17 + AAC 192k, −14.0 LUFS, true peak −3.4 dBTP. Voice + music only: no sound effects (user request, v2).

**Main style:** C (ref 24, street walk-in, tracked 3D keywords). Why it fits:
- The footage opens on a walk-in.
- It has three natural cuts on sentence boundaries, which carry the three light-leak flashes.
- It has two contrast lines, «به‌جاش» and «ولی اینجا», like the reference's «ولی اینجا».

**Borrowed from A/B:** none, beyond what C already shares with them (the red label bar, plain white captions). Adding A/B devices would make the edit inconsistent.

**Palette:** the reference's own blue / gold / dark red. This is a user-approved exception for this project, not a standing preference.

## Section map (frames @30 fps)
| Section | Frames | What happens |
|---|---|---|
| 1 Hook | 0–265 | HUD block in the lower third, mirroring C's SHIRAZ block and raised into the safe zone. The thin red pill (54 px) opens f2–20; its word-by-word captions start only once it is fully open (f20), so no half-clipped letters. The helper «هیــچ ترفنــدی» fades in f2–5 and out f77–81. The blue 3D «خط‌وخش» builds R→L from f2 to f23 like the reference SHIRAZ block, in non-joining clusters «خط | و | خش», 6 f stagger, 9 f each. A rotating 3D sink box (60°/s) fades in f24–29 beside the word's end. Light sweeps run L→R at f72–95 and f97–103. A stronger dark gradient sits under the block. «ضــدِ» wipes in R→L on «ضدخش» (f146), so the block reads «ضدِ خط‌وخش». The gold «بــه‌جــاش» is tracked to the wall behind the subject (anchor f101; keyframes −2/+1/+3 f), placed upper-left at 150 px so it stays whole, and fades out f126–130 before the pan would crop it. |
| Flash 1 | 264–269 | The cut at 266 sits under a light leak: −2 lift, −1 full, 0 cut, +1 85 %, +2 40 %. The new shot settles 145→118→106→100 % (+13/+23/+33 f) and starts 60 px high. The music drop lands on the cut. |
| 2 Steel | 266–424 | «استیــل» helper + gold «۳۰۴» echoing the SUS304 engraving. The digits drop 40 px in random order (f292–306) inside the plate pre-comp. Push-in 100→108 % (f330–380). Red label bar «سایز ۶۰ تا ۱۲۰» pops at f343 (1 f) and its text wipes R→L over 9 f. |
| Flash 2 | 423–429 | 7 f leak from the top-left. |
| 3 Close-up | 425–578 | Blue «گوشه‌گرد» parts land from above, R→L, on «گوشه‌هاش / گرده». Linear 6.5 % push. A 2.3× magnifier pops on «کفشم ضدخشه» to show the embossed anti-scratch floor (a cut-out made from the plate). |
| Flash 3 | 577–580 | 3 f. |
| 4 Offer | 579–716 | Gold «ولــی» / «اینــجا» tracked behind the subject, word by word on speech (f650/f656), stacked upper-left so the head never covers them. Blue «۰٪» makes a short 150 px drop in 4 f (fade + blur, no ghost trail) under the words, with helper «ســود». The last 1.8 s zoom out by 7.5 % into flash 4. |
| Flash 4 | 715–719 | Leak from the left into the CTA clip, settle 125→108→102→100 %. |
| 5 CTA | 717–903 | The second raw clip (added later by the user; 717–885) + an 18-frame hold on its last frame (886–903) so the CTA can be read. Red label bars «شرایط اقساط» / «لیست قیمت همه‌ی سایزها» pop on their spoken words and wipe R→L; they exit up when «این پایین» starts. A drawn comment box (bubble badge, «کامنت بذار…» placeholder, send arrow, two down chevrons) opens on «این پایین»; the helper «برام بنویــس» fades in on «بنویس»; on «سینک» the word is typed into the box one letter per frame, the send arrow turns blue and a big blue 3D «سینک» pops above the box. Music fades over the last 0.5 s. |

**Flashes on «سینک»:** a soft light pop (3 f, weaker than the cut flashes) lands on each spoken «سینک»: f62 «سینکتو», f122, f863.

**Captions:** CTC-aligned word starts −1 f, using `words.json` (CTA words aligned on the CTA clip and offset by 23.9 s).
- Placement per phrase (`CAP_POS` in overlay.js) so no caption sits on the product being discussed: S2 edge close-up lower-left on the dark area, S2 drawer on the drawer front under the size bar (bar raised to y 1236), S3 bowl close-ups at the top (y 335; «گوشه‌گرد» moved down to base 600), S4 lower-right on the presenter (cx 752, y 1255), S5 at the bottom edge (y 1405). S1 stays in the hook's red pill.
- Each word rises 10 px from 30 % opacity over 3 f. Phrases hard-cut.
- No captions on flash frames. The first clean frame of a new shot is empty.
- Pre-laid-out, so the line never shifts as words appear (fixes C's jitter).
- Size: 36 px in the pill, 50 px plain at y 1300. The reference uses 22–32 px.

**Grade:** shot 1 keeps the clean bright grade. Shots 2–4 (indoor, after the first flash) use a darker, contrastier, warmer grade (crushed blacks, R ×1.045, B ×0.93, saturation ×1.30, 16 % vignette), closer to the reference's indoor look.

## Rebuild
1. `python3 make_timeline.py`: builds `timeline.js` from `words.json`.
2. `python3 run_matte.py u2net_human_seg OUT A B`: makes the mattes. It reads frames from `src/NNNN.png`, the 1080 proxy frames for 95–215 and 575–716.
3. `MATTE=… SEGS='{"s1":[99,215,101],"s4":[579,716,650]}' ROI='{"s1":[0,0.6]}' python3 track.py src1080.mp4 track.json`: does the 2D similarity track on background features, with the subject masked out.
4. `FONT_DIR=… NODE_PATH=<global node_modules> node render.js OV 0 903`: renders the transparent PNG layers (`front` / `plate` / `behind`) and `lens.json`. This needs `npm install` (three 0.170).
5. `CTA=cta.mp4 python3 composite.py RAW.mp4 OV track.json MATTE video.mp4`: does the grade, zooms, matte, layers and flashes. `--frames a,b --jpg DIR` renders previews only.
6. Join the voice (main audio trimmed to 23.9 s + CTA clip audio), then `python3 sound.py voice_full.wav mixkit-445.mp3 mix.wav`, then a −3.0 dB gain to reach −14 LUFS, then mux.
7. `python3 qc_side.py ref24.mp4 edit.mp4 qc/`: makes the side-by-side QC sheets in `qc/`.

## Not verifiable / estimated
These could not be checked against the reference and are best estimates.
- **Fonts:** the reference's fonts are unknown. The user's Yekan Bakh and Morabba were used.
- **Easing:** estimated as cubic ease-out from frame positions.
- **Glow and extrusion:** values were sampled from pixels.
- **SFX:** none, by request. The reference's SFX were not reproduced.
- **Tracking:** the reference probably used a 3D camera tracker. This edit uses a planar 2D similarity track, which is accurate on the wall but has no true parallax.
- **Light-leak:** the reference probably used a stock clip. Here it is a procedural radial leak.
- **Music:** the reference track is unknown. "21" by Arulo was used, aligned to the same pad → build → drop structure.
