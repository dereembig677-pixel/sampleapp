# Project memory

## Reference videos (standing instruction from the user)
Whenever the user provides a **reference video** (a video given as a style/editing example, as opposed to
raw footage to edit), always save it, without being asked again:

1. Copy it to `.claude/skills/video-references/references/` with a numbered, descriptive name:
   `NN-short-style-description.mp4` (next free number), plus a contact sheet `NN-....sheet.jpg`
   (`ffmpeg -vf "fps=2,scale=150:-1,tile=10x6"`).
2. Watch/analyse it and add a section for it in `.claude/skills/video-references/SKILL.md`
   (format, layout, typography, subtitles, motion, transitions, sound, weak points).
3. Add any new style preference the user states to the "standing preferences" list in that SKILL.md.
4. Copy the skill to `~/.claude/skills/video-references/` so it is active in the current session.
5. Commit and push. Keep each file under 100 MB (GitHub limit); re-encode if needed.

If it is unclear whether an uploaded video is a reference or raw footage, ask.

## Video editing work
The user starts edits with `/edit-video <brief>`. For any video edit, run the `edit-video` skill
(it loads `video-references` first, then the other video skills) even if the user doesn't type the command.

**Before every video edit, ask the user:** «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟» (Joseph editing style or not).
If yes, use the `joseph-editing-style` skill (rulebook + Joseph's reference videos).

## Design work
For anything visual (video graphics, subtitles, thumbnails, posters, slides, layouts), use the
`graphic-design-principles` skill (the user's design guide) and run its pre-delivery checklist.

## Learned on "Who Owns You?" (Dec 2026) — apply to future motion-graphic edits
**User's taste (feedback history v3→v6)**
- "Images one after another + zoom + a few texts" = slideshow = rejected. Treat scenes as one continuous canvas moved
  by a camera rig (whips, roll, polaroid match-cut, push-through, paper tear) and give every image real depth.
- Transitions must look professional: smooth directional / zoom blur, real torn-paper edge — never ghost copies.
- Text on top of busy images with paper/ribbon backgrounds = "crowded". Prefer text written ON objects in the image
  (blank paper, book page), clean serif for quotes, and only ~3 text roles. Never let a word land on a face/head.
- One shared texture + grade on every image so the piece has a theme. Make people alive (head turn, breathing).
- Add story-explaining objects/prints (rotoscoped) and foley for every on-screen action. Hook card on frame 0; loop.
- "Recreate in this template" with a reference video = copy the reference's layout exactly (measure it), keep my edit.
**Sourcing (Pinterest can't be fetched here — login/JS wall)**
- Free objects: Met Museum Open Access API (CC0) — `collectionapi.metmuseum.org/public/collection/v1.1/search?q=..`
  then `/v1/objects/{id}` (`isPublicDomain`, `primaryImage`). Rotoscope with rembg `isnet-general-use`.
- Historical images: Wikimedia Commons — API rate-limits (429); use a descriptive User-Agent, slow down, and fetch
  thumbnails `upload.wikimedia.org/wikipedia/commons/thumb/<a>/<ab>/<File>/960px-<File>` (originals get 429).
- Freesound needs an API key; pixabay/bigsoundbank return 403. Missing foley -> synthesise it (numpy, see foley.py).
- Hugging Face works: Depth Anything V2 (`depth-anything/Depth-Anything-V2-Base-hf`) for depth maps (torch installed).
**Pipeline (output/who-owns-you-project/)**
- Deterministic canvas engine `index.html` + `render.js` (Playwright, 4 workers, ~25 min for 70 s @30fps) + `qc.js`
  (text safe zone x60–900 / y220–1420, subject overlap) + `mix.py` (SFX timeline, voice-ducked bed) + ffmpeg encode
  (`noise=alls=4`, crf 21, maxrate 9M keeps 70 s ≈ 47 MB). Chromium needs `--allow-file-access-from-files`.
- WebGL works in headless Chromium: depth-parallax plate (per-pixel displacement inverted with fixed-point steps).
- Loudness: two-pass loudnorm to -14 LUFS then `alimiter=...:level=false` (default level=true re-raises gain).
- Comparison template builder: `output/who-owns-you-compare/build.py <raw> <edit> <out>` (ref 23).
- Open questions never confirmed by the user on this project: "play you" vs "own you" (0:19), "Comment READ",
  spelling of "Jack Gordon".
