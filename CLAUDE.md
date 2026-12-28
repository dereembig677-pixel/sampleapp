# Project memory

## Reference videos (standing instruction from the user)
Whenever the user provides a **reference video** (a video given as a style/editing example, as opposed to
raw footage to edit), always save it, without being asked again:

1. Copy it to `~/.claude/skills/video-references/references/` with a numbered, descriptive name:
   `NN-short-style-description.mp4` (next free number), plus a contact sheet `NN-....sheet.jpg`
   (`ffmpeg -vf "fps=2,scale=150:-1,tile=10x6"`).
2. Watch/analyse it and add a section for it in `~/.claude/skills/video-references/SKILL.md`
   (format, layout, typography, subtitles, motion, transitions, sound, weak points).
3. Add any new style preference the user states to the "standing preferences" list in that SKILL.md.
4. Never commit or push unless the user asks, even if a skill says to.
   Tell the user the copy is lost when this session's machine is replaced.

If it is unclear whether an uploaded video is a reference or raw footage, ask.

## Video editing work
The user starts edits with `/edit-video <brief>`. For any video edit, run the `edit-video` skill
(it loads `video-references` first, then the other video skills) even if the user doesn't type the command.

**Before every video edit, ask the user:** «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟» (Joseph editing style or not).
If yes, use the `joseph-editing-style` skill (rulebook + Joseph's reference videos).

## Persian text styles
For any Persian/Arabic on-screen text (subtitles, titles, thumbnails, challenge and fun graphics) use the
`persian-text-styles` skill (glossy 3D presets for YouTube / challenge / fun parts, clean white+yellow for reels).

## Design work
For anything visual (video graphics, subtitles, thumbnails, posters, slides, layouts), use the
`graphic-design-principles` skill (the user's design guide) and run its pre-delivery checklist.

## Sound effects
Use `efectos-de-sonido`, `real-sfx`, `earshot` (on PATH).

## Master video workflow
Any video edit request, in any language, Persian included (edit, montage, reel, short, subtitles): run `edit-video` first and obey its MASTER WORKFLOW block. SFX are on by default.
