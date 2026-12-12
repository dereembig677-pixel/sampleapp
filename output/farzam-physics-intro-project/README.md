# Farzam Abedini - physics channel intro (vertical reel)
Style: reference 22 (Persian, Morabba kinetic title blocks, glow, depth behind the speaker), NOT Joseph.
Pipeline: transcribe.py (Whisper large-v3) -> text.txt (corrected) -> align.py (wav2vec2 Persian CTC) ->
matte.py (rembg u2net_human_seg, 15 fps) -> plan.py (timeline + sprites) -> sprite.js (Playwright text sprites)
-> compose.py (4 workers) -> audio.py (mix, -14 LUFS) -> concat + mux.
Fonts expected in ~/.fonts/morabba/ (Morabba-*.ttf, BebasNeue.ttf). Raw video and fonts are not in git.
