## 1b. The 8 Joseph-course skills: choose and combine automatically
Full index: `joseph-8-index.md` in this folder. The question at the top stays first. Then:
- **"Yes, Joseph style"** → `joseph-editing-style` sets the look (white + blue). Add only the layers below, no second style.
- **"No"**, or the user names another look → choose ONE style from the brief, say it in one line, and load it:
  podcast, interview, two speakers, long recording → `premium-podcast-editing` · list or tips reel, face always visible → `viral-instagram-reel-editing` ·
  business, marketing, funnel, numbers → `kallaway-editing-style` · ideas, psychology, quiet → `minimal-talking-head-editing` · one expert, premium set → `premium-talking-head-editing`.
  None fits, or the user wants their usual look → standing style from `video-references`, as before.
- **Layers for every edit**: `short-form-editing-psychology` before the plan (hook, chapters, rests) · `video-design-principles` for layout and as a check of the render ·
  `professional-sound-design` after the picture is approved. It adds effects only if the user agreed; otherwise use its `--no-sfx` mix.
- **Rules of this file win** over the 8 skills: nothing on the face, no unasked effects, safe zone, no bounce, no Gemini. The user's text colours (white + yellow `#FFD60A`; Joseph style white + blue)
  replace a skill's accent unless the user chose that skill's own look: set them in the spec's `palette` (`special`, `vibrant`).
- **Engine**: these skills render with their own `engine/` (canvas + ffmpeg). Use `toolkit/` here for person mattes (behind-subject text), Persian forced alignment and `facecheck.py`;
  HyperFrames, Remotion or Three.js for a shot the engine cannot draw, imported as a clip; `sound-effects` for real recordings (`--library`).
