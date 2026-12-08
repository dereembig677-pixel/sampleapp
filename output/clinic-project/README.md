# Clinic reel (Azerbaijani Turkish -> Persian subtitles)

Output: `../clinic-reel-fa-v2.mp4` (v1: `../clinic-reel-fa.mp4`) (1080x1920, 30 fps, 50.1 s, H.264 + AAC, -14 LUFS / -1.5 dBTP).
Style: Joseph structure + Arabic-Reels text ideas; white text + one caramel accent taken from the
footage (cream walls, mocha uniform). Fonts: Morabba Regular / SemiBold (user-supplied, not committed).

Pipeline (raw files, fonts and sounds downloaded from the user's Drive into a scratch folder):
1. `python3 build_data.py` -> `timeline.json` (cuts, framings, subtitle timing, graphic cues).
   Subtitle timing = the user's Persian lines placed on Whisper large-v3 word times of the Azerbaijani speech.
2. `node render_gfx.js timeline.json <fontdir> gfx 0 1468 1` -> transparent PNG overlays
   (`graphics.html`, deterministic `render(t)`; `back/` = word behind the head).
3. `python3 composite.py timeline.json <rawdir> gfx video.mp4` -> grade, zoom framings,
   rembg (u2net_human_seg) rotoscope matte, overlays.
4. `python3 mix_audio.py timeline.json <rawdir> <snddir> mix.wav` -> voice cleanup, ducked music, SFX, loudnorm.
5. `ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out.mp4`

Sound (from the user's Drive "0-asits/sound"): music "Made for you - STRLGHT" (Epidemic Sound, from 36.72 s
so the drop lands on the first word); SFX from the SFX_UI folder (ui-pop-up, Text Animation, sharp hit,
sci-fi click, sub drop, ui-sounds-pack).

## v2 (user notes)
- Subtitles retimed with CTC character alignment (wav2vec2-large-xlsr-53-persian greedy decode of the Azeri
  speech, Persian script); Whisper word times were up to 0.4 s off.
- Hook title card removed; tracked red pimple swelling between the fingers (0-2 s); cartoon anger marks + steam
  pinned to the head of the girl in brown at the tap; white circle on the finger tap (fades as the finger leaves).
- Rolling "۱۰۰٪" odometer counter with ticks + landing hit; full-screen caramel explainer (root stays,
  pimple comes back) with slide in/out; giant behind-head words bigger and higher; impact on «دست نزنید».
- Stronger warm grade + highlight glow; continuous smoothstep camera (`cam` keyframes) instead of jump cuts;
  0.8 s end hold. Extra SFX synthesised: boing.wav (anger), tick.wav (from click4), whooshes (from Riser 2).

## v3 (user notes) -> `../clinic-reel-fa-v3.mp4`
- «دخترم نترکونش!» reveals word by word on her actual word times (1.44 s / 2.52 s).
- Steps card moved behind the speaker (rotoscoped back layer), bigger; front shot reframed lower (zoom anchored
  at the top edge) so the card never covers her face. "۱۰۰٪" is now a giant rolling counter behind/above her head,
  no push-in on the face.
- Background music removed (voice + SFX only). All text/motion inside the Instagram Reels safe zone
  (x 60-960, y 250-1580).

## v4 (user notes) -> `../clinic-reel-fa-v4.mp4`
- Background music back ("Made for you", ducked under the voice; drop on her first word at 1.44 s).
- Steps card (17-21 s) and the counter moved back to the front layer: behind the speaker her raised hands
  cut through the card, which read as the card fading. The lower framing keeps both clear of her face.

## Raw cut + before/after template
- `../clinic-reel-raw-cut.mp4`: same cuts and 0.8 s end hold as v4, no subtitles / graphics / zoom / grade,
  original sound only.
- `../clinic-reel-before-after.mp4`: layout after the user's reference (small "قبل" card = raw cut, big "بعد"
  card = v4, in sync; CTA «ادیت» رو کامنت کنید / تا ادیت ویدیوتون رو سفارش بدید), mocha + caramel colours,
  audio from v4. Background/masks: `node render_before_after.js before_after.html <fontdir> <outdir>`, then
  ffmpeg alphamerge + overlay (before at 105,610 315x560; after at 420,300 540x960).
