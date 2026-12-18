# Client video: subtitles, scenes and 3 static visual ideas per scene

**Source:** `lv_0_20261218132849.mp4` (Google Drive folder `1BiY4JhfFq9IMLQA_t5_G01Iad8KsS-2c`).
It is 2160 × 3840 HEVC at 60 fps, 22.99 s long, with AAC 44.1 kHz stereo audio at −12.0 LUFS.
**Style:** reference 22 (Apple Store Royal). See `.claude/skills/video-references/breakdowns/22-apple-store-royal-price-reel/`.
**Fonts:** Peyda (Black/Bold) + Morabba (Black/Bold). Two families only, licensed and not included here.
**Deliverables in this folder:** `subtitles.fa.srt`, `palette-60-25-15.png`, and 15 stills `S1-A.png` … `S5-C.png`
(1080 × 1920 each; static frames only, no storyboard and no motion).

---

## 1. Subtitles

The text was transcribed with Whisper large-v3 and corrected by context. Every word was then **force-aligned** (CTC, wav2vec2-Persian), so the cue times follow the actual word onsets.
Cues are split by meaning (2–4 words where possible) and hidden during pauses. The full file is `subtitles.fa.srt` (22 cues).

**Speaker:** the seller (the one with the clip-on mic) speaks throughout. The customer doesn't speak.

**Corrections to the raw transcription:**

| raw ASR | corrected | why |
|---|---|---|
| یا یه به دیگه‌ای | یا یه **عیب** دیگه‌ای | context ("عیب و ایرادی" is said later) |
| می‌آم اینجا رو | **میان** اینجا رو | grammar of the sentence |
| یه دوازه پره | یه **دوازده پرو** | iPhone model name; the forced alignment fits |
| یکمان | **یک ماه** | context: "مهلت تست" |
| اگر یه با ایرادی | اگه **هر عیب و** ایرادی | a second decoding pass with a vocabulary prompt |
| اقصاد | **اقساط** | spelling |
| واسه همون | **واسه‌مون** | grammar |
| تسبیح | **تسبیح**, kept | heard the same way under 3 decoding settings. The customer is holding prayer beads (visible at 0.2 s and 12.8–15 s), so this is the comment keyword. **Please confirm.** |

---

## 2. Scenes

| scene | time | footage | role (the ref-22 structure) | subtitles |
|---|---|---|---|---|
| **S1 Hook** | 0.00–3.30 | handheld on the customer → two-shot at the counter | the fear or problem line | اگه باتریش خراب بود · یا یه عیب دیگه‌ای داشت · میان اینجا رو · به آتیش می‌کشن |
| **S2 Offer** | 3.30–9.40 | whip-pan → insert of the phones → seller medium shot | the offer (one month to test) | حالا واسه یه دوازده پرو · که دیگه نمی‌خواد · اینجا رو به آتیش بکشی · یک ماه مهلت تست · بهت میدم · برو باهاش کار کن |
| **S3 Guarantee** | 9.40–12.28 | seller medium shot | the promise | اگه هر عیب و ایرادی داشت · بیا یه دونه بهترش · بهت میدم |
| **S4 Installments + stock** | 12.28–17.50 | hard cut → wide two-shot | the terms | شرایط اقساط که · حتی بدون پیش‌پرداخت هم داریم · آیفون هم که · هر مدل بخواید موجود داریم |
| **S5 CTA** | 17.50–22.99 | whip-pan → over the customer's shoulder | comment keyword | این پایین واسه‌مون بنویسید · تسبیح · تا لیست قیمت و موجودی · و شرایط اقساط‌مون · براتون ارسال بشه |

Scene boundaries fall on sentence ends, and they line up with the footage's own cuts and whip-pans (hard cut at 12.28 s; whip-pans at 3.3–4.4 s and 17.5–17.8 s). In the ref-22 style each boundary gets the exposure-flash transition.

The video has no "X, but Y" price comparison, so ref 22's three price beats are **not** used. Following the playbook, no numbers or prices were invented. The only number on screen is the spoken "۱۲".

---

## 3. Colour palette (taken from the footage, 60 / 25 / 15)

| share | colour | hex | sampled from | used for |
|---|---|---|---|---|
| **60 %** | navy | `#2C2D40` | the seller's sweater | capsule fill, extrusions, text outlines, shadows, comment bar |
| **25 %** | sand | `#D8B684` | the wooden counter top | all text and headline fills, the chrome rim of the capsule |
| **15 %** | red | `#C8160A` | the JBL sign | **only** the key word (red chip), the battery and send icons, the extrusion on «آتیش» / «بدون» |

Measured contrast: sand on navy is **7.0 : 1** (passes). Red on navy is **2.3 : 1** (fails), so red never carries text on navy: it is always a chip behind sand text, or an extrusion.
The 60/25/15 split applies to the graphics' own area; the footage itself is the base layer.

---

## 4. Three static ideas per scene

The layer logic is the same as the reference: **big type behind the people** (person matte), and **subtitles and labels in front**. No text in front of a face. Everything sits inside the 1080 × 1920 safe zone (x 60–900, y 250–1420).

### S1 Hook (0.00–3.30)

| still | frame | idea |
|---|---|---|
| `S1-A.png` | 2.9 s | **The key word behind the people:** a huge «آتیش» in sand with a red extrusion on the wall between the two heads, partly behind the customer's head (the ref-22 big blue number). Underneath, the chrome capsule with the full line «میان اینجا رو به آتیش می‌کشن». |
| `S1-B.png` | 0.2 s | **Callout on the product:** a navy label «باتریش خراب بود؟» with a red low-battery icon, connected by a thin sand leader line to the phone in the customer's hand. The capsule «اگه باتریش خراب بود» sits low in the frame. No face in shot. |
| `S1-C.png` | 2.2 s | **Two-line caption with a red chip** (the ref-22 scene-3 caption style): «یا یه **عیب** دیگه‌ای» with «عیب» in a red chip, and a second line «داشــــت» with a kashida bar. It sits between the two people, below both faces. |

### S2 Offer (3.30–9.40)

| still | frame | idea |
|---|---|---|
| `S2-A.png` | 6.0 s | **Model name as big numerals** (the ref-22 blue numbers): «۱۲ پرو» with «۱۲» sand and «پرو» red, on the store sign, with the bottom edge behind the seller's head. The small line «حالا واسه یه» sits above it and the capsule «اینجا رو به آتیش بکشی» at chest level. |
| `S2-B.png` | 7.0 s | **Calendar illustration** (the ref-22 calendar): a navy-and-sand tear-off calendar with a red header «مهلت تست» and «یک ماه» on the page, on the wall to the seller's right. The caption reads «**یک ماه** مهلت تست» (red chip) with «بهت میـــدم» below it. |
| `S2-C.png` | 3.7 s | **Type laid on the counter in perspective** (the ref-22 façade type): «دوازده پرو» lying flat on the wooden counter among the boxes, behind the seller's hand. The small line «حالا واسه یه» sits above, and the capsule «که دیگه نمی‌خواد اینجا رو به آتیش بکشی» at the bottom. It doesn't point to any particular phone, so nothing about a specific device is claimed. |

### S3 Guarantee (9.40–12.28)

| still | frame | idea |
|---|---|---|
| `S3-A.png` | 9.6 s | **Two-line caption tied to the chest:** «اگه هر **عیب و ایرادی**» (red chip) with «داشــت» on the second line, on the seller's chest below the face. |
| `S3-B.png` | 10.6 s | **Red word behind the head** (the ref-22 red numbers): a large red «بهترش» on the APPLE sign behind the seller's head, with the small line «بیا یه دونه» above. «بهت میـــدم» sits in front at chest height. |
| `S3-C.png` | 11.6 s | **Replacement icons:** an outlined phone with a «!» badge → an arrow → a filled phone, with a red chip «یه دونه بهترش» underneath (reading RTL: the faulty phone on the right, the better one on the left). The capsule «یه دونه بهترش بهت میدم» is at chest level. These are only symbols, with no model or brand. |

### S4 Installments + stock (12.28–17.50)

| still | frame | idea |
|---|---|---|
| `S4-A.png` | 15.0 s | **Stacked headline over the wall:** «شرایط اقســاط» (small) / «بدون» (large, sand with a red extrusion) / «پیش‌پرداخت», left of the seller, clear of both faces. |
| `S4-B.png` | 13.2 s | **Capsule with a tab:** the red chip «شرایط اقساط» sits like a tab on top of the chrome capsule «حتی بدون پیش‌پرداخت هم داریم», between the two people in the wide shot. |
| `S4-C.png` | 17.0 s | **"Every model" headline plus a stock chip:** the small line «آیفون هم که» and the big «هر مدل بخواید» on the sign above the seller, plus a red chip «موجود داریم» on the chest, just above the phones on the counter. No model names are listed. |

### S5 CTA (17.50–22.99)

| still | frame | idea |
|---|---|---|
| `S5-A.png` | 19.2 s | **Keyword in a red box** (the ref-22 "1" box): «این پایین واسه‌مون» (small) and «بنویسید» + the red chip «تسبیح», at the bottom over the customer's back, with the customer looking into the camera. |
| `S5-B.png` | 18.8 s | **Type on the store sign in perspective** (ref-22 storefront type): «لیست قیمت و موجودی» across the JBL/APPLE sign with a slight perspective turn, and the red chip «و شرایط اقساط‌مون» under it, above both heads. |
| `S5-C.png` | 22.4 s | **Generic comment bar** (deliberately not any platform's interface): a navy rounded bar with «تسبیح» typed in and a red send button. The headline «این پایین بنویسید» sits above it, and the two-line small text «تا لیست قیمت و موجودی / و شرایط اقساط‌مون براتون ارسال بشه» below. |

---

## 5. Rules respected

- On-screen text is the spoken words, verbatim or shortened by deletion. No prices, percentages, models or claims were added.
- No in-front text covers a face. Type that sits behind the head stays at least about 75 % readable.
- Persian is shaped by a full shaping engine: no letter-spacing, kashida only after dual-joining letters, ZWNJ in «دیگه‌ای / پیش‌پرداخت / واسه‌مون / اقساط‌مون», Persian digits.
- Two font families, three colours (tints of sand are used only for the chrome highlight).

## Open questions

1. Confirm the comment keyword «تسبیح».
2. Confirm the model «دوازده پرو» (iPhone 12 Pro).
3. Your saved preferences say white + yellow text; this set uses the footage palette, as you asked for this video.
