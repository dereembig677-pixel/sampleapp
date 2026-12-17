# Dehnaad video 2 — reference-23 style (warm studio)

Source: `IMG_2301.MOV` (Drive folder from the user; not committed). Not included: fonts, footage, logo, collage panels.

Pipeline (paths in the scripts point to the session scratchpad; adjust before reuse):
1. `align.py`: CTC forced alignment of the Persian transcript → `words.json`.
2. `mkmatte.py`: rembg `u2net_human_seg` person mattes for the frames that have graphics behind the speaker (0–8.1 s).
3. Collage panels: `ffmpeg -ss T -i IMG_2301.MOV -frames:v 1 -vf "scale=1080:1920,crop=675:1200:X:300,scale=360:640" pan/cN.jpg` for T = 7.4, 7.8, 8.0, 8.3, 8.6, 8.9, 9.2.
4. `cat head.part scenes.js > gfx.html`, then `node rgfx.js START END OUTROOT` writes the behind / mask / front PNG passes.
5. `comp.py`: warm espresso grade, punch-in crop cuts, bottom gradient, behind pass + matte, glass frost, front pass,
   and an espresso dip over the source's red light leak.
6. `audio.py`: voice plus a quiet pad, no SFX, loudnorm to −14 LUFS. Mux with ffmpeg.
7. `facecheck.py`: QC that no front graphic covers the face.

Scenes (see `scenes.js`):

| time (s) | scene |
|---|---|
| 0.3–5.0 | rings + «دیگه نه» + «نگـــران» + pill «رفتنِ حسابدارت» (exit badge) + B-roll collage behind + «کی؟» vertical + «ادامه» glass |
| 5.3–6.45 | «شرکت / دهـــناد / اینجاست»: Light glow, kashida behind the head |
| 6.4–8.0 | «تا خیالت / راحـــت / باشه»: heavy orange, underline |
| 8.9–11.65 | orange semicircle, ledger icon, curved rotating «تیمِ متخصصِ حسابداری» |
| 11.3–13.3 | pill «اعزام به مجموعه‌ها» + grey line + thin rings |
| 13.4–16.05 | orange tag «نظارتِ مستقیم روی عملکرد» with an eye icon (hard punch-in) |
| 16.75–20.15 | «یک / سرپـــرست / حسابداری از طرفِ دهناد» |
| 20.25–22.7 | «بدونِ پرداختِ / هزینـــه / اضافی» (hard punch-in) |
| 22.7–24.8 | pill «نظارت بر روند حسابداری» + grey line |
| 25.9–29.15 | pills «هم حسابدار» (person badge) + «هم سرپرست حسابداری» (plus badge) |
| 29.15–33.05 | CTA: «برای دریافتِ اطلاعاتِ بیشتر / کلمه / [tag دهناد] / رو کامنت کن» |
