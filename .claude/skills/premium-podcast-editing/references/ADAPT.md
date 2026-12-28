# Adapting an edit

**Footage.** 16:9 podcast: `reframe.py`. Face lost (profile, mask, two people): `--static --x 0.3`. Face low in the frame: raise it with `--face-y .33`, or move captions to `textY` 1200–1330. Dark set: use `special` light and warm; bright set: raise `dark` (.86 → .92) and start `shade` earlier (.46). Low resolution (<1080 wide after the crop): no punch-ins above 106 %, keep more full-screen graphics.
**No B-roll.** Use the graphic scenes, or free stock with a checked licence. Never leave an empty placeholder in a delivered file.
**Brand.** `palette.py --brand "#hex"`. One accent, one dark, one light. Two font families at most: replace the files in `engine/fonts` (keep the names) with fonts the user owns; do not commit licensed fonts.
**Persian, Arabic.** `"lang":"fa"`: right-to-left layout, joined letters, Vazirmatn for everything, sliders/steps/meters run right to left. Persian has no real italic: use weight and colour for the special word (`*`), not `_`. Keep the ZWNJ (می‌شه), Persian digits (۱۲۳) and «» quotes in the text itself. Transcribe with a large model, then force-align for exact word times (the `edit-video` skill has the recipe). Never translate the speaker.
**Other long languages (German, Russian).** Filler 46 px, special 72–84 px, `maxW` 780, one clause may need two pages.
**Audience.** Business/finance: fewer colours, smaller type, 2.5–3.5 s per scene. Entertainment or young audience: 1–2 s per scene, bigger words, more sound. Health/academic: calm cuts, real sources on screen, no exaggerated graphs. Older viewers: filler text ≥ 54 px and longer holds.
**Platform.** Keep text inside x 60–900, y 250–1420 (Shorts/Reels buttons and caption area). `--guides` draws this zone and the thirds.
**User's own rules beat this skill** (colours, fonts, "no sound effects", language). When the main `edit-video` skill is loaded, its hard rules win.
