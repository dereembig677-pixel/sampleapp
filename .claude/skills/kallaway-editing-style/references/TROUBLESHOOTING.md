# Troubleshooting

| What you see | Cause and fix |
|---|---|
| `unknown scene type` | The scene lives in a file not listed in `scenesFile`. |
| `footage not found` | Paths are relative to the spec file, not to the terminal. |
| `word index out of range` | The words file changed after a re-cut. Renumber `w` values from the new file. |
| Speaker's mouth is out of sync | The clip was cut but the spec uses the raw file, or `srcIn`/`local` was put on the speaker of a real edit. Use the cut file as a plain string. |
| B-roll freezes at the end | Clip shorter than the scene. The renderer warns; choose another in-point or `loop:true`. |
| Caption words appear too early/late | Page text does not match the spoken words one to one, or whisper timing is off. Fix the word's `s` in words.json. |
| Text on the chin (`nothing on the face` fails) | Lower `textY` (1190–1330), or reframe with a smaller `--face-y`. |
| Two texts overlap | UI and caption share a height: keep 60 px between them (caption `textY` 1190, UI `y` 1360). |
| Text hard to read on white | Use `rich` (dark) for text on light grounds, `special` (bright) only on dark. |
| `no frozen picture` fails | A graphic finished and stands still. Add a second event, a 1 % drift, or cut 0.3 s earlier. |
| Persian letters are separated or reversed | `lang` is not `fa`, or per-letter animation was forced. Use the default or `write`. |
| Every effect sounds the same / too busy | Delete cues with `--off`, one impact per scene. |
| Loudness fails | Run `sfx.py mix` again on a clean voice file; do not normalise twice. |
| Render is slow | `--workers` = CPU cores / 2. Use `--stills` and `--from/--to` while designing. |
| Chromium not found | `npm i -g playwright && npx playwright install chromium`, or use the preinstalled one. |
