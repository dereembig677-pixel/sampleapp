# Business-structure faceless YouTube video — progress (resume from here)

Brief: 16:9 1920x1080 30fps faceless YouTube video, Joseph editing style (iOS look), from the cleaned
narration in `narration/` (part1 + 1.2 s + part2 = `narration.wav`, 349.07 s). Everything from free sources.
Fonts: Morabba (Light..Black) in `fonts/` (gitignored; re-copy from the user's uploads if missing).

## Decisions
- Palette: cream bg #F6F5F0 + faint 100px grid #E7E5DD (light scenes); navy #0A1222→#0F1C33 with light
  curtain (dark/night/problem scenes); accent blue #317CFD (glow #5B9BFF); ink #0E1726; grey #6B7280;
  money green #2DD36F; iOS red #FF453A only for "bad". Cards: iOS frosted glass, radius 28, thin stroke, soft shadow.
- Type: Morabba Heavy/Black for key words, Light/Regular for connectors; highlight word in blue. Persian digits.
- Captions: bottom band (y≈930), 2–4 words, fade+blur 3–4 f; designed big blocks only on hook/key lines.
- Motion: ease-out grows 10–20 f no overshoot, cubic-bezier(0.7,0,0.3,1) for moves; SFX on every visual event;
  music 17–22 dB under voice, drop on the chapter roadmap; master -14 LUFS, TP ≤ -1.
- Chapters: 3 rhombi (roadmap); the 5 business parts use a circle tracker (to not mix systems).
- Storyboard: see the table in the chat (hook night-phone → Bugatti → share → B&W "که چی؟" → podcast 15s →
  questions → spark → 3h vs 15s → comment box "پول" → billion irony → break the loop → T-skills →
  traditional vs digital → rhombus roadmap → part 2: value recap → flow diagram → shop/restaurant/YouTube →
  5 parts (value build, marketing+subscribe, YouTube feed cursor, retention drop, money flow) → "where are you?").
- Known gaps (told the user): chapter 1 content ("why value is the foundation") and chapter 3 are not recorded.

## Done
- [x] narration.wav, script.txt (102 corrected lines, 1:1 with whisper segments in narration-part{1,2}-clean.json;
      part2 offset = 155.106 s)
- [x] B-roll downloaded (CREDITS.txt), not committed (re-download by id)
## Next
- [ ] CTC align script.txt -> words.json (reuse ../garage-short-project/align.py, windows = whisper segments)
- [ ] gfx.html scenes + captions, render.js (1920x1080), composite, sound mix, QC, deliver
