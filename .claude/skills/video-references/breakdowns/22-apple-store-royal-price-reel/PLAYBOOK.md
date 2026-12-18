# Persian editing playbook: "price-contrast store reel" (from ref 22)

A reusable recipe distilled from `BREAKDOWN.md` (ref 22, Apple Store Royal). **Part A** holds the style
rules and contains **no prices, product names or wording from the reference**: every piece of content
is a `{PLACEHOLDER}`. The reference's real text lives only in **Appendix Z**, as a reference, not to reuse.

Frame size targets 1080 × 1920 at 30 fps (the reference is 720 × 1280, so ×1.5). The positions below are % of frame,
with px at 1080 × 1920 in brackets. Times are in frames @30.

---

## Part A: style rules (content-free)

### A0. Before you start (house rules that override the reference)

| topic | reference does | this user's standing rule | what to do |
|---|---|---|---|
| Text colour | cyan, red, neon green, white | **white + yellow `#FFD60A`** (Joseph style: white + blue) | Use the role tokens in A3. **Ask which palette** before editing; default to house |
| Fonts | ≥4 looks, including a calligraphic script and a separate Latin face | Peyda (ExtraBold) + Morabba (UltraLight); max 2 families | Peyda for everything heavy, Morabba for the one "contrast voice" line (A4) |
| Digits | Western `500,000,000` | Persian digits | `۵۰۰٬۰۰۰٬۰۰۰` (separator U+066C `٬`) |
| Safe zone | numerals reach x 87 % (940 px) | x 60–900, y 250–1420 | Clamp everything (see A6) |
| Overshoot | none on the digits | no springy or bouncy motion | expo or cubic ease-out only |
| Before an edit | – | CLAUDE.md: ask «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟» | ask first |

### A1. Structure (four sections, any length 20–40 s)

| section | job | shot rule | text system |
|---|---|---|---|
| **S1 Contrast beats** (2–3 beats × ~3 s) | hook: "X, but actually Y" | same set and wide framing for every beat, one take per beat | big numerals (front value) + small line + contrasting numerals behind the body + script line |
| **S2 Problem / offer** (~8 s) | name the pain, make the offer | medium shot, handheld OK | 1 headline on the chest for the opening phrase, then the **chrome capsule** for running subtitles |
| **S3 Explain / guarantee** (~4–5 s) | the concrete promise | opens tight, pulls back | **tracked two-line captions** with one accent word + at most one illustrative graphic behind the speaker |
| **S4 Location + CTA** (~5–6 s) | where + what to do | exterior, camera moving toward the speaker | tracked 3D type on the façade + CTA behind the hands, held to the last frame |

Every section change, and every beat change inside S1, goes through a **flash** (A5.1) on a sentence boundary.

### A2. Layer stack (top → bottom)

```
 9  FLASH (exposure ramp, only around cuts)
 8  CAPSULE (S2) / TRACKED CAPTIONS (S3)          <- in front of the person, never over the face
 7  SCRIPT/CONTRAST LINE (S1)                       <- in front of the torso
 6  PERSON MATTE (speaker + hands + held product)   <- one roto/matte per shot, reused by all layers below
 5  FRONT NUMERALS + their small line (S1)          <- behind the head
 4  BACK NUMERALS + glow (S1)                       <- behind neck/chest
 3  HEADLINE (S2) / ILLUSTRATION (S3) / FACADE TYPE (S4) / CTA (S4)  <- behind the person
 2  CAMERA PUNCH-IN precomp (scales 1 + 3-6 together)
 1  FOOTAGE
```

Rule: **anything that can be read without the matte goes in front; anything decorative or big goes behind.**
A behind-the-person layer must stay **≥ 75 % visible** after it settles (measure it, A7).

### A3. Colour roles (pick one mapping per video)

| role | reference mapping (for identification only) | **house mapping (default)** | Joseph mapping |
|---|---|---|---|
| `FRONT_VALUE` numerals | light cyan face, deep-blue extrusion | white face, `#3A3A3A` extrusion, soft dark shadow | white face, blue extrusion |
| `BACK_VALUE` numerals (contrast) | red face, dark-red extrusion, red glow | `#FFD60A` face, `#B38F00` extrusion, 40 % yellow glow | blue face, navy extrusion, blue glow |
| `ACCENT` word in captions | cyan | `#FFD60A` | blue |
| `HEADLINE` | black (on a white jacket) | white with a dark shadow; black only over a light, flat area | white |
| `FACADE` type | cyan + neon green | white + `#FFD60A`, extrusion + glow | white + blue |
| Capsule | chrome rim, smoky interior, white text | same (it is neutral) | same |

Only one accent colour per frame (the design guide's 60-30-10 rule: the footage is the 60).

### A4. Typography (two families, RTL-safe)

| layer | family / weight | size @1080×1920 | notes |
|---|---|---|---|
| Numerals (front and back) | Peyda ExtraBold/Black | cap height ≈ 115 px (6 % H) | extrusion 5–7 px toward lower-left, 135°; no stroke |
| Small line under the front numerals | Peyda Medium–Bold | ≈ 42 px | spans the numeral width using kashida (A8) |
| Contrast line (replaces the reference's calligraphic script) | **Morabba** (lighter weight) | ≈ 44 px | white + one `BACK_VALUE`-coloured word |
| Headline (S2) | Peyda Black | line 1 ≈ 105 px, line 2 ≈ 52 px | line 2 carries a kashida tail |
| Capsule text | Peyda Bold | ≈ 44 px | right-aligned inside the pill |
| Tracked captions (S3) | Peyda Black | line 1 ≈ 78 px, line 2 ≈ 48 px | hard shadow (A5.6) |
| Façade type | Peyda Black | starts ≈ 90 px, grows with the camera | extrusion + glow, blurred to the background depth of field |
| CTA | Peyda Black (Persian); English line in Peyda's Latin glyphs, **only if the font has them**, otherwise drop the English line | ≈ 84 px / ≈ 40 px | no third family |

### A5. Motion recipes (all frame counts @30 fps)

**A5.1 Flash transition (cut hidden at the peak).**
Exposure relative to cut frame `c` (first frame of the new shot): `c-3: +0 · c-2: +1.0 EV · c-1: +2.0 · c: +2.6 · c+1: +2.0 · c+2: +1.0 · c+3: +0.4 · c+4: 0`.
Keep detail at the peak (mean luma ≈ 80–90 % white, not 100 %); add a faint warm tint (white point ≈ `#FFF4E0`) and highlight bloom.
**Place `c` 4–9 frames after the first word of the new sentence** (the new audio leads, a J-cut). At most one flash every ~3 s; only on sentence or section boundaries.

**A5.2 Camera punch-in on the pivot word.**
Scale the footage+text precomp 100 → 115 % over 17 frames, starting 3–5 frames after the pivot word ("ولی / اما / ولی خب / ولی در عوض" in the new script). Ease in-out (most of the change in the middle 8 frames). Hold until the cut. Use it on beats 1–2 and **skip it on the last beat** (the reference does this too; it keeps the third beat from feeling repetitive).

**A5.3 Front numerals: per-glyph drop-in.**
For each glyph `i` (digits *and* separators): start `t0 + o_i`, where `o_i` is a shuffled order × 1.5 f (non-sequential); from `y = −(6…15) % H` above its slot, scale 40 → 100 %, opacity 0 → 100 over the first 3 f, duration 8 f, **expo-out**, no overshoot. The last glyph lands ≤ 26 f after `t0`. `t0` = the first frame the speaker says the first value.
The small line under it reveals RTL with its kashida stroke growing leftward over 18 f, starting at `t0`.

**A5.4 Back numerals: right-to-left slide.**
Starts within ±3 f of the spoken second value. Glyph order **right → left** (the units place first), 1.5 f apart; each slides in from the left by ~25 % of the block width with directional motion blur, 6 f, expo-out. The block settles in ~17 f. Glow fades in with the last glyph.
The contrast line underneath appears **word by word RTL**, each word on its spoken onset (force-aligned), with the value word in the `BACK_VALUE` colour.

**A5.5 Chrome capsule (S2).**
- Pill: centre x 50 % (540 px; shift left to x 44 % (480 px) if the platform's right-hand buttons matter), y 54 % (1037 px); length = the longest phrase in the section + 2 × 36 px padding, **constant for the whole section**; height ≈ 72 px; corner radius = height / 2.
- Rim: 3–4 px stroke, linear gradient white → `#8A8A8A` → white, brighter at the rounded ends. Interior `#141414` at 70 % opacity + 6 px inner glow. Inner gloss: a soft white ellipse along the top third at 15 %.
- **Phrase change:** clear the text, then sweep a white teardrop specular highlight (bulb leading, tapered tail) across the pill in 5 f, ease-in-out.
- **Words:** right-aligned (the RTL start). Each word appears on its spoken onset: from +1 line height below and 40 % opacity → in place at 100 % over 5 f, cubic-out. Phrase = 2–4 words, ≤ 22 characters.
- The pill sits **above** the matte (it is a subtitle, so it must never be hidden).

**A5.6 Tracked two-line captions (S3).**
Line 1 = the claim, 2–3 words, with **one** `ACCENT` word or phrase. Line 2 = the tail, 1–4 words, smaller, with a kashida bar.
Shadow: hard, offset (+5, +7) px, 85 % black, 2 px blur. **Hard swap** on the first-word onset (no animation); hold until the next phrase. Position: a **position-only track** of the sternum with a fixed offset (caption top ≥ chin + 6 % H), clamped to the safe zone.

**A5.7 Headline on the chest (S2 opener).**
On screen at the cut (under the flash). Exit: line 1 un-types from its **visual end** (the left side for Persian) over 14 f; line 2 retracts along its kashida with horizontal motion blur over 8 f. Start the exit when the first capsule phrase is complete. Behind the arms (matte). **Opacity 100 %, normal blend** (the reference's see-through letters are a weak point).

**A5.8 Illustration behind the speaker (S3, optional, max 1).**
Only for a concrete noun or quantity the speaker says (e.g. a time span → a calendar flip). Enter from below over 4 f on the spoken phrase, then a short loop of action (page flips ≈ 1 page / 4 f for ~1 s), hold, and exit under the next flash. Anchor it to the background (track), place it behind the head and shoulder, and keep it on the opposite side from the caption block.

**A5.9 Façade type (S4).**
Camera-track the shop front (planar or 3D). Write on RTL **per shaped glyph cluster** (A8), 1 cluster / 1 f, starting ~10 f after the spoken location phrase. Line 1 on the fascia, line 2 on the glass below, appearing on its own spoken onset. Extrusion + glow; **match the plate's defocus** as the camera gets closer; behind the person.

**A5.10 CTA.**
Starts **on** the spoken CTA verb (fixing the reference's early start), complete by the end of the phrase, held to the last frame. Per-cluster 3D tumble (rotate X/Y ~70° → 0°, 6 f each, 1 f stagger), building from the **end of the sentence** (the visual left for Persian, the visual right for the English line). Position: centred, y 65–72 % (1250–1390 px). Behind the hands only if they cover < 20 % of glyphs, otherwise in front.

### A6. Placement map and face protection

| zone (% of H) | used for | rule |
|---|---|---|
| 13–40 | front numerals, façade type | may pass **behind the hair or top of the head**; never over eyes or mouth |
| 40–51 | back numerals, headline | behind neck/chest; ≥ 75 % visible |
| 47–56 | capsule, tracked captions, contrast line | **in front**; top edge ≥ chin + 6 % H |
| 62–73 | CTA | at hand level; ≤ 1420 px |

**Face-safe test, every frame:** detect the face box, expand it by 15 % (25 % below, for the chin and mouth), and fail if any **in-front** layer intersects it. If the speaker leans in (as in the S2 move at f342 of the ref), push the caption down by the overlap; never shrink below the sizes in A4.

### A7. Adapting to new dialogue (what changes and what doesn't)

1. **Transcribe → correct → force-align** (house rule: Whisper large-v3 with a domain prompt, correct by context, CTC align). All timings in this playbook key off **word onsets**, so they transfer to any script.
2. **Map sentences to sections** by function, not by the reference's words:
   - S1 needs **two values the speaker actually says** in a "X, but Y" structure. No such pair means **no S1**: open with the S2 headline instead. Never manufacture a comparison.
   - S2 headline = the first 2–4 words of the pain sentence; capsule = everything after it, split by meaning into 2–4-word phrases.
   - S3 = the single most concrete promise; accent the quantity or time word that is actually spoken.
   - S4 = location and CTA only if the speaker says them.
3. **Wording discipline (no invented claims):**
   - On-screen text is verbatim speech or a strict deletion of it: no paraphrase that adds or changes meaning, no new superlatives ("best", "guaranteed", "cheapest") unless spoken.
   - Every number on screen must equal the spoken number **and** the client's written price sheet. If they differ, stop and ask. Prices are time-sensitive: ask whether to add a date line.
   - Do not add logos, brand marks or product names that are not visible in the footage or spoken.
4. **Pivot word** for the punch-in = whatever word turns the sentence (ولی / اما / در عوض / ولی خب…). If the beat has none, don't punch in.
5. **Behind-the-person check:** render the matte, measure the visible % of each behind layer after it settles, and move the layer up or sideways until it is ≥ 75 % visible.
6. **Framing differences:** place layers relative to the **chin and shoulder line**, not fixed %: front numerals' bottom edge ≈ the top of the head + 2 % H; capsule centre ≈ the shoulder line + 12 % H; CTA ≈ the hands. Then clamp to the safe zone.

### A8. Persian RTL shaping rules (do not break the joins)

- Render with a full shaping engine (HarfBuzz-class: a browser/HyperFrames, or an editor's Middle-Eastern text engine). Set the direction RTL and the language fa.
- **Never split a Persian word into per-letter elements before shaping**: that breaks joining forms. For "per-glyph" motion on Persian (A5.9, A5.10), animate **shaped glyph clusters** (shape first, then split the outlines or paths), or reveal with an RTL mask or clip-path. Per-word animation is always safe. Digits and Latin may be split per character.
- No letter-spacing on Persian runs (it breaks connections). Use kashida for stretching instead.
- **Kashida (ـ U+0640):** only between two joining letters, never after ا د ذ ر ز ژ و, and never at a word's end. Use a fixed design length per layer.
- ZWNJ (U+200C) where needed: می‌خوای، دیگه‌شو، آیفون‌ها، کارکرده‌مون.
- Persian ی/ک (U+06CC/U+06A9), not Arabic ي/ك. Persian digits ۰–۹; when a digit sits inside a Persian sentence, check that the bidi order did not flip (use Persian digits, or isolate the number with LRI…PDI).

### A9. Pre-delivery QA (in addition to the design guide's checklist)

- [ ] Palette confirmed with the user (house / Joseph / reference); ≤ 2 font families.
- [ ] Every on-screen number and claim is traceable to a spoken word and to the client's sheet.
- [ ] Face-safe test passes on every frame; behind layers ≥ 75 % visible.
- [ ] Everything inside x 60–900, y 250–1420.
- [ ] Flashes only on sentence boundaries; the new audio leads the cut by 4–9 f.
- [ ] Capsule words and caption swaps land on the force-aligned word onsets (±2 f).
- [ ] Persian shaping is visually checked at 200 % on the frames where per-glyph animations settle.
- [ ] Loudness ≈ −14 LUFS integrated, with no gaps in the bed (the reference measures −14.1 LUFS).

---

## Part B: practical rebuild order

1. **Conform:** 1080 × 1920, 30 fps CFR. Lay the shots in section order. Mark word onsets as timeline markers.
2. **Mattes:** one person matte per shot (speaker + hands + held item). Check the edges on hair and fingers at 200 %.
3. **Tracks:** a sternum point (S3), the background (S3 illustration) and the façade plane (S4).
4. **Cuts + flashes:** cut on the sentence boundaries with the audio leading by 4–9 f, then add A5.1 around each cut.
5. **S1:** a precomp per beat (footage + numerals) → A5.2 punch-in on beats 1–2 → A5.3 / A5.4 → the contrast line.
6. **S2:** headline (A5.7) → capsule (A5.5), phrase by phrase.
7. **S3:** captions (A5.6) → optional illustration (A5.8).
8. **S4:** façade type (A5.9) → CTA (A5.10).
9. **Audio:** voice + a continuous bed, no gaps. Add hits on the flashes only if the user wants them (the reference gives no proof of any SFX).
10. Run A9 + the design guide's checklist. Export H.264 High, 1080 × 1920, 30 fps, AAC 48 kHz.

---

## Appendix Z: the reference's actual content (identification only, DO NOT reuse)

| layer | reference text / values |
|---|---|
| Beat 1 | `500,000,000` · پانصد میلیونه · `800,000,000` · ولی قسطیش میشه **هشتصد** میلیون |
| Beat 2 | `300,000,000` · سیصد میلیونه · `450,000,000` · ولی قسطیش میشه **چهارصد و پنجاه** میلیون |
| Beat 3 | `200,000,000` · دویست میلیونه · `300,000,000` · ولی قسطیش میشه **سیصد** میلیون |
| Headline | اگه تو هم / مثل من |
| Capsule | زورت میاد پول سودی بدی · بیا همین امروز گوشیتو · به بهترین قیمت میخرم · هر مدل آیفونی که بخوای · بهت میدم با یک · ماه مهلت تست |
| S3 captions | یعنی **یک ماه** / برو باهاش کار کن · هر عیب و ایرادی / داشت · بیا **یک دونه دیگشو** / بهت میدم |
| Illustration | tear-off calendar, "MARCH" + a date |
| Façade | آدرس مجموعه · لیست موجودی / آیفون ها |
| CTA | عدد 1 رو کامنت کن · Comment the number 1 |
