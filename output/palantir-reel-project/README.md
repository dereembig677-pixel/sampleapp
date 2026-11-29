# Palantir reel (38.3 s, 1080x1920)
Pipeline: scan.py (full transcript) -> edl.py (pieces + pause trim) -> build_voice.py -> align.py (CTC word times)
-> gfx/index.html rendered by render_gfx.js (Playwright, deterministic render(t)) -> compose.py (crop/punch-in/B-roll/card + overlay)
-> mix.py (voice + SFX + ducked bed) -> loudnorm -14 LUFS / -1.5 dBTP -> mux.
Paths assume a work dir at /home/user/work with src30.mp4, a48.wav, broll/, sfxdl/, fonts2/.
