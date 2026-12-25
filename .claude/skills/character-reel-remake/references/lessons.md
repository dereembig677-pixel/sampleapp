# Lessons

Contents: Character likeness · New pose · Persian text · Fonts · Motion and compositing · Practical

## Character likeness

What failed first: a FLUX.2 klein image of the head, conditioned on the sheet. It came close but drifted: wide smile with dimples, heavy eyelids, flat brows, greyish hair, a hint of a nose. More seeds and colour grading did not fix it, and the user noticed.

What worked: **use the head from the user's own sheet.**
1. Crop the view whose angle suits the shot. For this pose: the THREE-QUARTER figure on `sheet.png`, crop x465 y0 w260 h250.
2. Upscale 4× with Real-ESRGAN x4plus: `upscale.py sheet.png out.png 465 0 260 250` (needs torch and `gen/esr.pth`, from the xinntao/Real-ESRGAN release v0.1.0; about 30 s on 4 CPU cores).
3. Mirror it if the figure faces the other way. Hair parting flips too; that was accepted.
4. Cut it out by brightness and saturation against the grey background, ending at the jaw line, so the body keeps its own neck and hood (`cut_head.py`).
5. Scale and place it so jaw width and chin land where the old ones were, erase the old head above the hood line, add a soft contact shadow under the jaw (`build_character.py`; `SC,TX,TY` are the placement).

Targets from the sheet: small thin smirk without dimples; black oval eyes cut flat by a thin lid line; thick textured brows angled inward; dark chocolate hair with flicked tips and a curl on the forehead; warm orange-tan skin; near-black neutral hoodie; oatmeal trousers; plain white shoes; metal drawstring tips. The portrait adds a small white glint in each eye.

Expressions are painted onto the same head: fill the feature by inpainting, then draw a tapered curve. Files: `char` (smirk), `char2` (neutral mouth like the sheet's NEUTRAL), `blink`. Keep the masks clear of the brows and the hair curl. SURPRISED exists on the sheet only from the front.

Judge likeness with the sheet head, portrait and render side by side at the same size. Never judge it from memory or from a small frame.

Known difference: the hands are closed mitts; the sheet shows open C-shaped ones.

## New pose

The sheet only shows standing views, so a seated or moving body has to be made.
- Draw a rough pose sketch and generate the body with `generate_flux.py` (FLUX.2 klein 4B, Apache-2.0, 4 steps, guidance 1.0) using the sketch and sheet crops as references, on a flat bright blue background. Roughly 5 minutes per image on 4 CPU cores. Do not feed it frames of the reference video.
- Key with `key.py`. Its B−R channel plus "only transparent next to real screen" rule keeps dark folds solid.
- Grade each material inside its own hand-drawn polygon (`example_grade_body.py`). Brightness or box masks leaked: orange on the trousers, white patches on the hem, a grey stool seat.
- For skin and trousers, multiply luminance by a fixed colour ratio taken from the sheet. That also removes blue spill.
- Remove any brand mark the generator adds, such as a swoosh on the shoes.
- Then add the real head as above.

## Persian text

- Animate whole words. Letter-by-letter effects break the joins, so the card "decode" effect shuffles whole words in Persian and letters only in Latin.
- Letter-spacing must be 0; even a small negative value damages joined letters.
- Lay words out right to left and mirror the horizontal direction of the entrances.
- Word order can move the accent word. «کار بیشتر» puts the glowing word first, so it enters at frame 127 and «بیشتر» at 131.5, the reverse of "more tasks". The word entering first should be the one read first.
- Half-space (ZWNJ) in می‌کنی، به‌روزرسانی، حقوق‌ها; هٔ in هزینهٔ and تهیهٔ; Persian digits.
- Dots and tails need room. English sizes collide: move the small line up, make the giant word about 10 % smaller, and check the line above any handwritten ک, whose stroke rises far to the right.
- Baselines differ per font. `word()` measures the real baseline in the browser, so `copy.js` values are true baselines for any font.

## Fonts

- Compare candidates with the actual words, not a pangram: `specimen.py` then `html_shot.js`.
- Folder contents: Peyda, Yekan Bakh (many widths), Doran, Morabba, Lahzeh, Kenaar (heavy), Vazirmatn, Gramophone, Hediyeh, SF Arabic.
- Peyda Light/Regular with Black is nearest to the thin/heavy contrast of Inter Display. Yekan Bakh is the runner-up. Hediyeh is the only real handwriting face; use it for one short word.
- These are licensed files: fetch them with `get_fonts.sh`, do not bundle, commit or share them.
- Zip names are UTF-8 without the flag, so decode cp437 → utf8.

## Motion and compositing

- `render(f)` must depend only on `f` (1-indexed, fractions allowed). That allows parallel workers and true motion blur by averaging sub-frames in linear light.
- Keep sub-frames from crossing a cut, or the next shot bleeds in (cut at 62/63).
- A CSS `filter` on a parent switches off `backdrop-filter`; set `none` when idle.
- Blurring a layer darkens its edges at the frame border; overscan the background and keep `overflow:visible`.
- The headline sits behind the head because the character is its own layer.
- Small sine sway, breathing and blinks (frames 33, 50, 203, 226) keep the still image alive.
- Copy the audio with `-c:a copy` and compare MD5. Encode bt709, CRF 14.

## Practical

- Run long renders in the background and never next to image generation; both use every core.
- WebGL cannot read images from `file://`, so `pack_assets.py` inlines them into `scene/cfg.js`. Re-run it after every image change.
- `video-references` is where the user collects reference videos; `persian-text-styles` holds their other Persian looks.
