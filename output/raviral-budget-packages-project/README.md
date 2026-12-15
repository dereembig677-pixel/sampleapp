# Raviral budget packages reel

Output: `../raviral-budget-packages.mp4` (1080×1920, 30 fps, 29.2 s, H.264 crf17, original audio untouched).
The style is the same maximalist system as `raviral-three-customers-v3`.

## Fonts
Two families only: Morabba (Black / ExtraBold / Bold) and Peyda (Bold / Black).
Fonts are licensed, so they are not committed. Put them in `fonts/` next to `overlay.html`.

## Palette
Taken from the footage (k-means on the set):
- ink: wine-black #1E0709
- red: headband red #E8343F
- amber: brass lamp #F4B860
- cream: paper #F9F1E4
- blush: #F2C4B5

## Pipeline
1. `align.py`: Persian CTC word alignment (wav2vec2-xlsr-53-persian) on the corrected script.
2. `seg.py`: rembg person mattes, so the back layer sits behind the speaker.
3. `faces.npy`: smoothed face track per frame (Haar), used as the zoom anchor.
4. `rend.js` + `overlay.html`: front and back graphic layers.
5. `composite.py`: smooth zoom keyframes, radial zoom-blur at the 4 cuts, and the layers. No colour grade.

## Rules
- No SFX or music.
- No colour grade or light changes.
- Text and graphics never on a face. Text blocks sit below the chin; big numerals and echo words go behind the speaker.
