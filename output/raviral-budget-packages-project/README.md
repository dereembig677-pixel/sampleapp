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

## v2: matched to the reference series (refs 22–25, neon glow) and made purposeful
Output: `../raviral-budget-packages-v2.mp4`. `overlay.html` is v2; `overlay_v1.html` is the first, pop-art version.

What changed:
- **Text style.** Pop-art stickers and 3D type are replaced by the reference's neon glow type: a small cream kicker, a big glowing keyword, and kashida stretch (بـــودجه، نـــده).
- **Colour means something.** Gold = included or important. Red = "don't pay for it". Cream = everything else.
- **Line stacks.** Each new line pushes the older lines up and makes them smaller. The step number sits in a gold ring next to each price line.
- **Chapter graphic behind the head**, behind the speaker via the matte: neon ؟ → ۱/۲/۳ in a glowing arc → camera → crew → ✓ → comment.
- **One package bar carries the story.** Its 6 slots are studio, light, sound, 80 locations, camera and videographer:
  - Each slot lights up with a ✓ on its word.
  - Package 2 re-pulses the previous items, then adds the camera; package 3 adds the videographer.
  - «نده!» kills the camera slot, then the videographer slot, with a red ✗.
  - «نیاز» pulses the remaining slots.
- **CTA.** A comment box types «بودجه‌م: ۷۰۰ هزار تومن», and a hand cursor taps send.
- **Transitions.** A pale flash at each chapter, a whip exit for each stack, glitch on red words, and light leaks on «نده» and «نیاز».
- **Paper timing.** While she holds the hand-written price paper, no graphic covers it: the price line arrives as she throws it.
- **Audio.** Loudness normalised to −14 LUFS, like the references. Still no SFX or music.
