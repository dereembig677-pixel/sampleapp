Accounting roles reel (Persian) - edited in the style of reference 22 (glass + glow + typewriter + highlight bar + curved panel), not Joseph style.
Palette: white + yellow #FFD60A (standing preference). No music; SFX from the user's Drive SFX folder (UI SFX / SFX_UI).
Fonts are licensed and not committed: put the Peyda and Morabba files in output/fonts/ (Peyda-Black.ttf, Peyda-Bold.ttf, Morabba-Light.otf, Morabba-Regular.otf, Morabba-UltraLight.otf).
Pipeline (from output/work/, with base.mov = raw scaled to 1080x1920 30 fps):
  align.py audio16.wav words.json      CTC alignment of the corrected transcript (wav2vec2 Persian)
  matte.py                             person matte for the outline words behind the head
  node render.js gfx 30 0 1665 i 4     graphics -> gfx/{front,back,mask}  (mask = frosted-glass blur)
  composite.py . gfx seg.mp4 a b       grade + glass blur + matte + overlays
  mix.py                               voice + 31 SFX cues, -14 LUFS
