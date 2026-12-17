# Tabriz house tour — reference-23 style

Source: `lv_0_20261217061353.mp4` from the user's Drive (2160×3840, 60 fps, 23.6 s; not committed).
Working copy: 1080×1920, 30 fps. Original colour and light, original voice only (loudnorm −14 LUFS), no music, no SFX.

## Why reference 23
It is a calm, premium template: a big counting number with rings, white capsules with orange badges, orange tags
with icons and glowing headlines. These map naturally onto real-estate facts (area, rooms, features, deed, location).
The gold cove lighting and the night façade match its warm amber accent. Reference 22 (stickers) suits an energetic
talking head, and reference 02 (pill subtitles) suits a long monologue.

## Speech (Tabriz Turkish → Persian on screen); the user will correct the translation

| time (s) | Whisper (az) | on screen (Persian) |
|---|---|---|
| 0.0–4.0 | Təbrizdə apartman puluynan 250 metr dubleks … | tag «تبریز» · pill «با پولِ آپارتمان» · «۲۵۰ متر دوبلکس» |
| 4.0–8.3 | Buranın 100 metr pəziraisi var, qabil-e hər növ çidman və hər səliqə | «۱۰۰ متر پذیـــرایی» · pill «قابلِ هر نوع چیدمان / و هر سلیقه‌ای» |
| 8.6–11.0 | Bir də bir gözəl kabinet, xoreşpəz xanası var | pills «کابینتِ شیک», «آشپزخانه» |
| 11.4–14.1 | İçində servis-e mojazza-ye mehman var | tag «سرویسِ مجزای مهمان» |
| 14.7–19.5 | Bu gözəl … 100 metr rufu var, viyusu əbədidir, sənəd şeşdanglı var | «۱۰۰ متر روف» · pills «ویوی ابدی», «سندِ شش‌دانگ» |
| 20.2–23.2 | Bərayi e'lam-e qiymət, kəlmə-ye "ruf"u komentə edin | «برای اعلامِ قیمت / کلمه‌ی [روف] / رو کامنت کنید» |

Uncertain words:
- «səhət çatmışam, bilirsən» (0–4 s) is left out;
- «həyətimizin» (14.7 s) is left out;
- «videosu əbərdidir» is read as «ویوی ابدی».

## Build
1. `cat head.part kit.js scenes.js > gfx.html`
2. `mkmatte.py` (person matte for 1.5–4.2 s, the ring arcs behind her)
3. `node rgfx.js START END OUTROOT`
4. `comp.py`, then mux with the loudness-normalised voice
5. `facecheck.py`
