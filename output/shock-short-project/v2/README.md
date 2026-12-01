# v2 — uncut, full graphic version (after feedback)

**Feedback on v1:** «خیلی بد شده پرش تصویری زیاد داره و خیلی سادست — کات نزن، زیرنویس گرافیکی با تکست استایل».
**v2 answer:** no cuts at all, much richer typography and motion design.

**Final video:** `../../shock-short-v2.mp4` is the high-quality upload file (12 Mbps, ~276 MB). It is delivered directly and
isn't in git because GitHub limits files to 100 MB. A compressed copy under 100 MB is in git as
`../../shock-short-v2-preview.mp4`. Both are 1080×1920, H.264/AAC, 59.94 fps, 2:59.4 (inside the 3-minute Shorts limit),
−14 LUFS, and have no sound effects.

## Timeline
- Clip 1 complete (0–52.7 s) → 0.4 s **yellow line-wipe** (clip 1's last 0.4 s is silent) → clip 2 complete.
- No jump cuts, no punch-in zooms. GoPro footage is already stabilised in-camera; vidstab was tested and gave
  almost no gain (jitter 0.09 → 0.08) for a 6–18 % crop, so it is not used.

## Graphics (gfx2.html)
- **Graphic subtitles:** Yekan Bakh ExtraBlack words rise in on their exact spoken time (CTC-aligned on the demucs
  vocal stem). The word being spoken sits on a yellow block, and key terms stay yellow. Phrases have 1–4 words,
  split by meaning. Subtitles are face-aware: they move up or down if a face is in the way.
- **Chapter cards:** ۰۱ توسعه · ۰۲ کمک‌فنرهای خارجی · ۰۳ حساب و کتاب · ۰۴ کمک‌فنر سفیرو · ۰۵ شارژ و تست.
- **Beats:**
  - title card over the cold open;
  - location tag «کارگاه سفیرو · نیمه‌شب»;
  - **۱:۰۵ بامداد** clock (read off the phone in the shot);
  - **timeline** «۱ ماه» (struck) → «از اول سال»;
  - **tracked callout** on the shock: این کمک‌فنر → مونوتیوب → افترمارکت → ایرانی‌سازی;
  - kashida «ایــــرانیه»;
  - **rivals list** that builds item by item;
  - car-type chips;
  - **price counters** rolling to ۴٬۰۰۰ / ۵٬۰۰۰ / ۳٬۰۰۰ دلار, then a strike-through and «بدون گارانتی»;
  - «این / رو بگیرید»;
  - «سفیرو · CEFIRO»;
  - **iron → gold** («آهن ← زر», then «فولاد ← زر») **behind the mechanic's head** (person matte);
  - **tracked ring on the knob with 8 ticks** and «۸ حالت»;
  - kashida «نیتــــروژن»;
  - spec card;
  - «حالت ۸» dial chip;
  - kinetic «تق تق تق… جان!»;
  - **soft ↔ stiff slider**;
  - «سفیرو» **behind both people** in the selfie;
  - like/subscribe pills;
  - brand outro.
- **Face-aware layout:** mediapipe face boxes for every 4th frame. Each element picks the band with the least face
  overlap, and an automatic check measures text-on-face coverage for the whole export.

## Audio
demucs (htdemucs) vocals + 20 % of the separated room tone, so it stays natural but far less noisy. Crossfade at the
junction, light EQ/de-ess/compression. One music bed, **"Atoms in Peace"** by Alejandro Magaña (A. M.), Mixkit #107,
3:47, starting at 0:26, ducked under speech. Mixkit Stock Music Free License covers YouTube use, needs no attribution,
and the track must not be registered with Content ID (`../music/mixkit-license-page.*`).

## Transcript notes
- Unintelligible stretches get no subtitles: clip 1, 0–10.6 s (overlapping voices); short bits marked `-=` in
  `transcript.json`; the gas-filling banter at clip 2, 63–92 s, apart from the clear lines.
- **پارسا** (the mechanic's name) and **«زر کردن»** ("turning into gold") are my best reading of the audio. Please check them.
- The cameraman's name heard at the end is not shown.

## Rebuild
`bash rebuild_v2.sh <rushes dir> <fonts dir>` (see the script header for dependencies).
