# Rolet hook edit — render project
Source: Drive video VID_20261209_004821_036_bsl.mp4 (8.4 s). SFX from the user's Drive SFX folder (not committed).
Fonts: Morabba (licensed, not committed; put Morabba-SemiBold.ttf / Morabba-Regular.ttf next to overlay.html).
Pipeline: align.py (CTC word times) → track.py (face/cake) → cam.py (zoom moves + anchors) →
rend.js (overlay PNGs via Playwright, overlay.html render(t)) → comp.py (grade.py lighting/grade, camera, whip
transition, grain, overlays) → mix.sh (voice + 12 SFX cues, no music, −14 LUFS).
