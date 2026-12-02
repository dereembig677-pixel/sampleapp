---
name: joseph-editing-style
description: Rulebook for the Joseph editing style (سبک ادیت جوزپ) - the "clean, premium, simple" blue short-form reel style (five keys - captions, rhombus chapter listicles, script-triggered UI pop-ups and counters, speaker+text+visual hooks, full-screen animations) and its human-plans / AI-executes production workflow. Use when the user chooses the Joseph style / سبک جوزپ, asks for "premium reel", "the blue style", "the five keys", "like reference 03", or wants a planning document / sound cue sheet for a talking-head reel.
---

# Joseph editing style (سبک ادیت جوزپ) - rulebook

Source: reference `03` in the `video-references` skill (the finished reel
`references/03-blue-premium-reel-five-keys.mp4`, the full tutorial
`references/03-blue-premium-reel-five-keys.tutorial-720p.mp4`, its subtitles `.srt`), and the written
breakdown `source-breakdown.pdf` in this folder. Values marked **[rule]** were shown on screen in the
creator's own rulebook; **[measured]** were measured from the frames in this session; the rest are from
the narration.

**Sources now:** reference 03 (the tutorial + its finished reel) **and Joseph's 18 reference reels**
(references 04–21): per-video breakdowns in `breakdowns/`, every animation in `lookbook/` (index:
`lookbook/INDEX.md`, 446 files), transcripts and study sheets in `training/`. **Section 9 overrides
sections 1–8 wherever they differ** (1–8 came from one reel; 9 from all 18).

**Before every edit the user is asked whether to use this style** (see CLAUDE.md). If yes, apply it.
**User decision (text colour):** in this style, text is **white, with blue for highlighted / script
words** (blue `#317CFD`-ish, matched to the graphics). Not yellow. Graphics use the same blue accent by
default so text and graphics match; only follow the set's light colour if the user asks. Money may still
turn green. Joseph mostly uses plain ease-out with no overshoot, which matches the user's no-bounce rule.

## 0. Core idea
**The human plans the edit, the AI executes it.** The plan says *what* to show on each line; this skill
says *how it looks*. Never decide on your own what goes on screen when a plan exists. When no plan
exists, build the planning document (section 6) and let the user fill it before building.

## 1. Motion [rule]
- Every move is slow-fast-slow, about 1.5 s: `cubic-bezier(0.7, 0, 0.3, 1)` over 45 frames at 30 fps.
  Remotion: `Easing.bezier(0.7, 0, 0.3, 1)`. "Nothing fast, nothing rigid, nothing the viewer can't follow."
- Sequential reveals, one element then the next, never everything at once.
- **Pops are faster than moves** [measured]: a word or icon goes from about 30–90 % scale, opacity 0 and
  ~10 px blur to sharp in about **5–6 frames**; each next item starts **5–7 frames** later.
- Pattern break for a "problem/tension" line: white flash (1–2 frames) → snap to a tight close-up,
  **full black and white**, nose centred, reverb on the voice; back to colour on the next chapter.

## 2. Captions (Key 1)
- Frame split into thirds; speaker's eyes on the upper-third line. Captions centred horizontally,
  first line at **y ≈ 1180** on 1080×1920 [measured], "a good distance under the mouth".
- **Lower 40 % of the A-roll is progressively blurred and darkened** [measured] (hands and mic go soft)
  so the caption sits on a calm zone. It is a soft gradient, not a box.
- One to two lines, few words. Tight line spacing: the second row tucks right under the first [rule].
- Two fonts. Sans (Creato Display) for about 90 % of words; script/serif italic (Apple Garamond Italic)
  only for the one special word per line, consistent through the whole video [rule].
  Licensed/unavailable here → substitutes: a clean geometric grotesque (e.g. Outfit, Urbanist, Inter
  Display) and EB Garamond Italic / Cormorant Garamond Italic. Never commit font files.
- Sizes [rule]: regular ≈ 48 px, bold ≈ 66–73 px. Mix in one block: small regular connecting words
  + bold key phrase ("as a video **editor**", "The problem is **90%** of editors / **give up** after the second").
- Layout order: place the special word(s) first, find the gaps, fill with sans → interlocking two-line block.
- Reveal: word by word in sync with the voice; **pop + fade + blur**. Words not spoken yet may sit as
  faint ghosts (≈20 % opacity, blurred) before they light up [measured].

## 3. Chapter rhombus listicles (Key 2)
- Rhombus (square at 45°), slight blue gradient, thin light stroke just outside the fill, white bold number.
  Fill [measured] ≈ `#1B8EC4` → `#23A1D2`; stroke ≈ 2 px, white at ~60 %. Size ≈ 120 px tall.
- Intro: all chapters shown in a row under the caption (centre y ≈ 1425) [measured], popping 1-2-3
  with a 5-frame stagger and a small overshoot.
- Re-use when each chapter starts: rhombus + chapter title beside/under it ("Become a viral editor").
  A faint outlined "Step 1" ghost word may sit behind the rhombus.

## 4. Script-triggered UI pop-ups (Key 3)
| Trigger in the script | Design | Animation |
|---|---|---|
| Comparison / before–after | Rounded UI left, rounded UI right, clean thin arrow between, short label on each | Left pops (scale bounce), its text writes out, arrow draws, right pops |
| Software, app, payment, event | Notification card: frosted dark glass, rounded, app logo left, title + subline, value right (e.g. Stripe "+$1,500.00" in green, "Succeeded" chip) | Card bounces in under the caption, lines write out one after another; leaves by sliding down + fading |
| Timer, percentage, count | Circular ring: grey track, accent ring with glow, number centred, minimal text to the right | Track draws, then the accent ring draws fast-then-slow; text pops word by word |
| Several items | Frosted square panel, title, one row per item | Panel pops, items appear in sequence |
| Steps / progress | Outline shapes with accent glow, empty inside | Strokes scale-in, then each one fills and glows in turn |
Rounded corners everywhere, frosted glass, thin light strokes, soft accent glow, minimal icons.

## 5. Hooks (Key 4)
- **Speaker** eyes on the upper-third line. **Text**: what makes the viewer want to watch? Emphasise
  exactly that word (script font or bold). **Visual**: show what proves it (money → payment
  notification; "quick" → timer; "style" → pop the style up under/behind the speaker; "beginners" →
  show what a beginner makes).
- Caption must be up by frame ~5.

## 6. Full-screen animations (Key 5) - about half of the edit
- **Background** [measured]: saturated blue, lighter at the top `#609FE3` → `#2976C7` at the bottom,
  soft diagonal light streaks, a very faint grid, occasional big soft arc. Dark variant: navy/black
  `#010109`–`#0B1426` with vertical light-streak "curtain".
- **Full-screen text**: one flat colour, text in the opposite colour, single words at reading pace,
  bold sans centred ≈ 110 px ("above", "make", "clients"), or a short sentence with one script word.
- **Full-screen scene**: one UI fills the scene (Instagram profile, chat box, an edit); secondary
  elements slide in beside it.
- **Quote card**: big quote marks, quote in white sans with one script word, "— Name" attribution,
  cut-out portrait on the right fading out at the bottom.
- **Chart**: blueprint grid panel with corner crosshairs and small mono labels ("SHEET 01 · …"),
  white glowing rounded bars, a red bar for the bad value.
- **Listicle**: vertical timeline/slider; rhombus slides up from the bottom to centre, title writes out,
  then subtitle, then the faded icon.
- **Out-of-screen zoom**: A-roll shrinks into a rounded card, other cards (edits) slide in beside it on
  blue; text above ("Don't want to hire / **average editors**"); pan right along an arrow to the next
  card ("Raw footage" → "Viral *edit*"); blur, then snap back to a closer A-roll angle.
- **Recap**: chips with icon + label ("Viral editor · Your brand · Clients = kings") light up one by
  one, message notifications stack under them.
- Alternate A-roll and full-screen; showcase cards may also hang above the speaker's head in A-roll.

## 7. Production workflow
1. Raw cut: word-level transcript; cut silences and bad takes tight.
2. **Planning document** (HTML): one row per script line - left: the line, its segment, a play button;
   right: an empty notes box "what should I animate or create on this line?" and four recommended
   designs (A recommended, B–D alternatives) with a thumbnail, a one-line description and a tick box.
3. The user fills the notes (this is the crucial human step). Wait for it.
4. Build each scene from the plan, using this rulebook for the look.
5. First draft → user gives timestamped numbered notes → apply all in one pass → merge every new
   preference into this rulebook (and into the standing preferences in `video-references`).
6. Sound: a cue sheet (TIME · ON SCREEN · SOUND EFFECT · LEVEL). Practically every visual event gets
   a sound: pops = dull "swallow" pop (-6 dB), UI = soft UI notification/select (-9/-10 dB),
   money = cash register (-6), snaps/zooms = airy whoosh (-9…-11), slide-ups = soft long wind (-15),
   flash = camera shutter (-8). Instrumental music 17–22 dB under the voice, **drop lands on chapter 1**.
   Their mix target was -18.3 LUFS / -1.4 dBTP; for this user deliver at -14 LUFS, true peak ≤ -1 dB.

## 8. Pre-delivery checks for this style
Two fonts only · one accent colour · one easing curve · every visual triggered by a script line ·
no two things popping at once · captions never over the face · rounded corners on every card ·
full-screen ≈ 50 % of runtime · B&W pattern break only on a problem line · SFX on every pop/land/snap.

## 9. Findings from the 18 reference reels (override 1–8 where they differ)
Values marked ~ were read from 1 fps sheets (videos 04, 06, 10–18) and are approximate.

**Colour**
- **The accent colour follows the set lighting.** Red set → red rhombi, borders and glows (01); neon green
  `#2CF40C` (02); purple `#914CD1` / `#D498FB` (03, 18); blue `#2898C8`–`#317CFD` (most). Money and prices
  turn green `#2DD36F` with a glow. The overlay colour spills onto the A-roll (e.g. purple on the hoodie).
- Full-screen backgrounds: cream `#FEFEFA` with a faint 100 px grid (most common), blue ray-gradient
  ~`#2E6FD8`→`#3C86F0`, white card walls, and cream with an orange asterisk for Claude-UI scenes.

**Captions (two tiers)**
- **Designed interlock blocks only on hook and key lines:** bold ≈95–110 px, small connectors 40–48 px,
  and a big script word ≈110–140 px that may overlap the bold. Script fonts vary: formal copperplate,
  swash italic, bold-italic serif.
- **Everywhere else: plain 1–3-word captions**, semibold ≈60–90 px, centred, hard-cut, almost no animation.
- Caption centre **y ≈ 1000–1120** (not 1180). The hook block is sometimes at the top of the frame (07).
- Word reveal: **fade + blur in 3–4 f, no scale.** Key words wait as a ~50 % ghost, then light up.
  Script words may reveal with a left-to-right per-letter blur wipe paced to the speech.
- When a card takes the caption zone, the caption moves above it (small, ~44 px) or is hidden.
- The lower-40 % blur band is **not** universal (absent in 01): use it only over busy A-roll.
- Giant rotoscoped word behind the speaker's head ("Free", "Don't post it"), 5 f blur-in (06, 07).

**Motion**
- Grows are a plain ease-out of 10–20 f from 5–10 % scale, **no overshoot**. Fades 6–11 f.
  Graphics land on their word (−3…+1 f). Pops in the 03 reel are the exception.
- **Cards grow out of the mic or the hand** (12–15 f), not in place.
- Counters ease out over 30–38 f ($1,200→$299; $174,525→$282,000), then go green with a glow.
  An in-place number swap of ~6 f also appears.
- Opening: a 1.15→1.0 zoom-out settle in 6 f on frame 0. Jump cuts between 2–3 framings every 5–10 s.

**Graphic catalogue (pick by script trigger)**
- Chapters: rhombus row 1-2-3, a chapter rhombus + per-character title (left of centre), a circle tracker
  pill (outlined circles fill white), STEP 1/2/3 rhombi on the A-roll, a 4-tile numbered stage tracker
  (15 f wipe), or script "First / Second / Third" in place of rhombi.
- Proof: Stripe/payment cards, X/community posts with a glow border, a profile card, a DM chat with a
  typed bubble, an avatar chip to introduce a person, a Reels phone mockup with notification toasts.
- Money and time: price card with the old price struck through → new price in green + confetti; income
  counter with proof cards sliding under it; a 60 s countdown ring running through the video (red then
  white); a calendar pop; a blurred locked card that unblurs.
- Explaining: an icon chip per spoken word; an icon-rhombus trio; a 3-segment bar filling 60/30/10 on each
  number; colour swatches with a cursor; a slider with cursor drag; a % shrink with dashed outline +
  confetti; bar rows; a branch diagram that draws its lines; a rebuilt Claude UI (prompt typed with a
  cursor, file chips, PDF drop, tilted card stack with a counter); a product carousel with arrows and a
  clicking cursor; an app-icon dock that collapses and swaps.
- Emphasis: a hand-drawn red ellipse or scribble around "never" / "forever" / dates (~8 f draw-on);
  single-word full-screen flashes; chrome 3D title text with a flare; a white long-shadow counter.
- CTA: a dark comment box with the keyword typed in and a send button.

**Transitions**
- White circle iris (3 f), then a 10 f de-blur in; whip-pan card swap with motion blur (10 f); rack-focus
  cut-ins; a split screen where the A-roll slides down and a white card grows from the seam; rhombus
  roll-wipe exit; cards slide out right; two-card groups split left/right; B&W desaturation (8 f) for
  the self-doubt / problem line (no flash needed).

**Mix of scenes**
- Full-screen share varies by topic: **0 % (01, 03) to ~30 % (05)**, not a fixed 50 %. Talking-head
  promos stay mostly A-roll with cards; listicles and explainers use more full-screens.

**Recurring weak points to avoid**
- Static plain captions on most of the runtime next to designed blocks (reads as unfinished).
- Proof cards or screen recordings held too long or unreadable (6–8 s).
- Graphics firing 1 s+ before their word.
- Three different card languages in one video.
- No caption on the final CTA.
- Ghost words on dark clothing turning muddy.
