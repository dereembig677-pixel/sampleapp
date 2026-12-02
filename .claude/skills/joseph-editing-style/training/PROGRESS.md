# Joseph style training - progress and how to resume

The user asked: save everything, and if a limit is hit, **continue from here, never restart**.

## Source
- 18 Joseph reference reels from Google Drive folder `1wuTJA_jUkYy-2XIkezK4P7-_czkvxP_5`
  (file ids in `drive-file-ids.txt`, order = our numbers 01..18).
- Saved in the repo as `.claude/skills/video-references/references/NN-joseph-ref-XX.mp4`
  (NN = 04..21 = XX + 3) with `.sheet.jpg`. Rename to `NN-joseph-<slug>.mp4` once `out/XX/slug.txt` exists.

## Method (from the creator's PDF, steps 3-4)
Per video: word-by-word transcript + frame-by-frame breakdown of design, animation logic, and placement /
timing vs the script; every animation saved as its own lookbook entry. Full brief: `BRIEF.md`.

## State (sync.sh copies the scratch work here and commits; the commit message shows the counts)
- `work/XX.words.json`, `work/XX.transcript.txt` - Whisper medium.en word timings (`tools/transcribe.py`).
- `work/XX.events.txt` - per-frame change peaks. `sheets/XX.study.jpg` - 1 fps timestamped sheets.
- `out/XX/` - per-video results: `breakdown.md`, `lookbook.md`, `lookbook/*.jpg`, `summary.md`, `slug.txt`.
  A video is DONE when `out/XX/summary.md` exists.

## To resume in a new session
1. Recreate the scratch layout the brief and tools expect:
   `D=<scratchpad>/joseph; mkdir -p $D/src $D/work $D/out $D/sheets`;
   copy `references/NN-joseph-*.mp4` back to `$D/src/XX.mp4`, `work/*` → `$D/work/`,
   `sheets/*` → `$D/sheets/`, `out/*` → `$D/out/`, `tools`, `BRIEF.md` → `$D/`; fix the `$D` path in
   `BRIEF.md`, `sync.sh` if the scratchpad path changed.
2. Missing transcripts: `python3 -I $D/tools/transcribe.py $D/src $D/work` (skips finished ones).
3. Missing breakdowns: run LEAN.md + BRIEF.md (cheap model, e.g. Sonnet) only for videos without `out/XX/summary.md`.
4. When all 18 are done: merge findings into `../SKILL.md` (rulebook), build `../lookbook/` + index,
   add short sections to `video-references/SKILL.md`, rename the reference files, commit, push.
