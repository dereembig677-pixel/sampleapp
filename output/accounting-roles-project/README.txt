Accounting roles reel (Persian) - edited in the style of reference 22 (glass + glow + typewriter + highlight bar + curved panel), not Joseph style.
Palette: white + yellow #FFD60A (standing preference). No music; SFX from the user's Drive SFX folder (UI SFX / SFX_UI).
Fonts are licensed and not committed: put the Peyda and Morabba files in output/fonts/ (Peyda-Black.ttf, Peyda-Bold.ttf, Morabba-Light.otf, Morabba-Regular.otf, Morabba-UltraLight.otf).
Pipeline (from output/work/, with base.mov = raw scaled to 1080x1920 30 fps):
  align.py audio16.wav words.json      CTC alignment of the corrected transcript (wav2vec2 Persian)
  matte.py                             person matte for the outline words behind the head
  node render.js gfx 30 0 1665 i 4     graphics -> gfx/{front,back,mask}  (mask = frosted-glass blur)
  composite.py . gfx seg.mp4 a b       grade + glass blur + matte + overlays
  mix.py                               voice + 31 SFX cues, -14 LUFS

v2 (accounting-roles-reel-v2.mp4) - re-edited in the style of reference 23 at the user's request (ref 22 style dropped):
  gfx2.html (render with: GFX=gfx2.html node render2.js gfx2 30 0 1665 i 4), composite2.py (adds 2-frame cool negative
  flash on cuts 4.93 / 35.6 / 45.3 and hides the raw's baked-in dissolve at 35.5 s), mix2.py (42 SFX cues, no music).
  Extra matte frames for the neon / thin titles behind the head: work/matte2.py.

v3 (accounting-roles-reel-v3.mp4) - user corrections: nothing over the speaker's head. Graphics re-placed from per-shot
head boxes (work/heads.json, from the matte) and verified with headcheck.py (0 hits). Also removed the raw's orange light
leak (4.9 s) and cyan glow jump cut (18.4 s), replaced by the 2-frame negative flash.

v4 (accounting-roles-reel-v4.mp4, 58.5 s) - user corrections:
  slight zoom (zoom.py: 1.10x punch-ins on sentence breaks + 2.5 % slow push, anchored on the head), summary slide
  (3 s, inserted at 51.03 s; slide.py), B-roll as small icon badges (gfx3.html drawIcon/iconBadge), yellow -> orange
  #F2803C sampled from the footage (white primary), voice denoised (highpass 70 Hz + arnndn bd.rnnn mix 0.85; model from
  github.com/richardpl/arnndn-models, not committed). Render: render3.js (slide frames 3000+ -> files 9000+),
  composite3.py, mix3.py, headcheck3.py (0 hits).
