How the stills were made (fonts and client footage are NOT in the repo):
1. align.py  <audio.wav> transcript.txt aligned.json   - CTC forced alignment (wav2vec2-large-xlsr-53-persian)
2. ideas.py  - writes one internal HTML composition per still (frame + behind-text + person matte + front-text).
   Expects: hi/<t>.jpg frames (1080x1920) and mat/<t>.png person cutouts (rembg u2net_human_seg),
   fonts Peyda-Black/Bold + Morabba-Black/Bold in the fonts folder. Paths at the top of the script point to a scratch dir.
3. shot.js <html dir> <png dir> - Playwright/Chromium screenshot at 1080x1920 (Chromium used only for Persian shaping).
Fonts are licensed - never commit them.
