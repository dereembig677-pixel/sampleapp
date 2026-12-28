---
name: neon-glow-style
description: Rulebook for the "Neon Glow" editing style reverse-engineered from the user's reference video 22 (Persian talking-head business explainer with electric-blue neon type, glass pills, 3D icons, motion-graphic diagrams and punch-in zooms). Use when the user asks for "the neon style", "reference 22 style", "the 365 video style", or wants this look. This style is fully independent - never mix it with the Joseph editing style.
---

# Neon Glow editing style (reference 22)

Source: `video-references/references/22-persian-neon-blue-glow-explainer.mp4` (before/after showcase;
only the AFTER card was analysed, cropped copy `22-….after-crop.mp4`, 400×732 px of a 720×1280 frame).
Full frame-by-frame breakdown, measurements and the chronological timeline: [`breakdown.md`](breakdown.md).

**Independence rule:** this is its own style. Do not import Joseph rules (no rhombus chapters, no
blue-gradient full-screen scenes, no Joseph caption interlock values). Only the user's global safety
rules still apply (safe zone, correct Persian RTL/ZWNJ, exact subtitle sync).

## 1. Philosophy in one paragraph
One locked-off talking-head take is never cut away from. Every sentence gets **one** graphic that
literally visualises it, placed on the speaker's black T-shirt (which acts as a dark screen), and
layered **behind the speaker's hands**. Importance is coded by text tier: plain white subtitle for
connective speech → glass pill for list items → glowing electric-blue neon for the key idea.
Energy comes from digital punch-ins, neon "ignition" bursts and fast fly-ins - not from cuts.

## 2. Reusable rules (do these to reproduce the style)

**Footage**
1. Use a single continuous A-roll. No B-roll, no full-screen graphics, no cutaways.
2. Grade natural and slightly cool; keep the background soft (shallow depth of field). Dark top on the speaker is ideal.
3. Base framing: medium shot, face width ≈ 37 % of frame width. Punch-in level: **×1.25–1.30**
   (one at ×1.15, one snap to ×1.37). Change zoom level every **3–7 s** - 8 punch-ins in 51 s.
4. Zoom-in = animated, 6–18 frames, ease-out (fast start, soft land), on the first stressed word of a new idea.
   Zoom-out = either animated (8–15 frames ease-out) or a hard reset on a beat change.
5. Open on a punch-in that eases out to the wide shot over the first ~12 frames (0.4 s).
6. For the line that closes the argument, use a **snap zoom**: hard cut to ×1.37 with one motion-blurred
   frame, then ease out over ~15 frames.
7. End on a held punch-in on the final line; no outro card, no CTA graphic.

**Layout**
8. All graphics live in the chest box: horizontally centred on the body, vertically from the collarbone
   (≈ 35 % of frame height) to the waist (≈ 78 %). Never over the face. One exception per video: a
   short kicker can sit beside the head (above the shoulder).
9. Graphics sit **between the background and the speaker's hands**. Roto/matte the hands (or the whole person)
   and put them on top, so fingers pass in front of the type.
10. One idea on screen at a time. Clear the previous graphic completely before the next one, except where a dimmed
    "ghost" of the previous keyword is left on purpose (see 16).

**Typography and colour**
11. Palette: white `#FFFFFF` + electric-blue neon (core `#4F80F8`–`#4E9BFE`, halo `#06136D`–`#1D3565`, white-hot
    inner line) + dark glass grey for pills. Accents only inside icons/illustrations (orange boxes, a **green** "selected" state).
12. Tier A - *plain subtitle*: bold Persian sans, small (cap height ≈ 2.2 % of frame height), white, soft dark shadow,
    single line of 2–5 words, placed at the collar. Often **bent along an arc** that follows the neckline/shoulders
    and tilts with the speaker's lean.
13. Tier B - *glass pill*: the same white text on a rounded-capsule pill (dark warm-grey, ~65 % opacity, top-edge
    highlight, thin light rim). Used for list items and for the plain lines in the second half of the video.
14. Tier C - *neon keyword*: heavy display Persian font, 2.5–4× subtitle size, rendered as a glowing neon tube:
    white-hot inner stroke → saturated blue body → wide soft blue bloom (radius ≈ 3–5 % of frame width).
    Stretch letters with **kashida** (راه حـــل, جمـــع, هزینـــه) to make the word wide.
15. Build neon blocks as an **interlock**: small white words placed above/below or tucked into the gaps of the big
    neon word (با / هزینـــه / خیلی / کمتر از / اجاره مغازه). Numbers use an outlined high-contrast serif in neon (365).
16. Keyword hand-off: when the next keyword arrives, the old one can "power down" to an unlit dark-blue tube and
    stay as a blurred ghost behind the new one.

**Text animation**
17. Plain text: RTL **write-on**, word by word or letter by letter (≈ 1–2 frames per letter, 3–5 frames per word),
    with a slight blur on each new piece. When a pill is used, the text writes on first and the pill grows in
    behind it 2–4 frames later.
18. Neon: **ignition** - letters appear unlit (grey/dark blue) or blurred for 2–4 frames, then light up with an
    overshoot: first lit frame ≈ 110–130 % scale and over-bright bloom, settles in 1–2 frames. Kashida words draw
    in right → left over ~8 frames. Add a subtle flicker/pulse (brightness dip and flash) once during the hold.
19. Pill sheen: a white specular streak sweeps across each pill once, 6–9 frames, shortly after it lands.
20. Exits: plain text and neon are mostly **hard-cut off** on the word boundary of the next line. Special exits:
    stacks swipe off-screen left with white motion streaks (~8 frames); arc text disintegrates into glitter
    drifting up-left (~4 frames); a neon line fades into blue haze.

**Motion graphics**
21. Lists = stacked pills with a 3D glossy blue icon overlapping the right end of each pill. Each item flies in from
    the lower-left at ≈ –15° tilt with motion blur (~5 frames), lands low, then glides up (~1 s, slow ease) to dock
    under the previous pill. One item per spoken item.
22. Concepts = small diagrams drawn live: white lines draw on (8–15 frames), labels write on, 3D icons pop at each
    node (scale 0 → 100 % in ~3 frames), the central element ignites in neon. Re-frame the diagram (pan/scale)
    as it grows so it stays centred on the chest.
23. Choices = a row of numbered dark-glass circles (white ring, serif numerals) that pop in with a 2-frame stagger;
    a green "active" fill runs along them; a magnifying glass slides across and lands on the winner; a soft green
    flare drifts over the row; at the end the circles collapse to dots, staggered left → right.
24. Benefits = frosted glass bubbles (rim light, inner blue glow, neon label + 3D icon) flying in one per item from
    alternating screen edges (~6 frames), then bobbing gently (slow float).
25. Product = a phone mock-up sliding in from the screen edge (~5 frames) next to the neon line.

**Transitions**
26. No cut ever leaves the speaker. "Transitions" are: zoom resets, a **1-frame white flash** that wipes the slate
    between topics, and once a **3-frame white light-wipe** (white flood with a blue rim entering from the left)
    to end a major diagram. Use at most 2 flashes per minute.

**Sound**
27. Music bed with a steady four-on-the-floor kick at ≈ 112 BPM under the whole video, low under the voice.
    The visuals follow the **speech**, not the beat. Keep SFX sparse (a soft impact on a neon burst, a short
    transient on a flash). Master loud: ≈ –14 LUFS integrated.

**Rhythm**
28. A new visual event every 0.5–1.5 s; a new graphic layout every 2–5 s; a zoom change every 3–7 s.
    Graphic enters **0–8 frames before** the word it shows (median 2–3 frames early, never more than 2 frames late)
    and leaves on (or just before) the next idea's first word. Punch-ins start on the stressed word or up to 5 frames early.
    Time everything to the voice, not to the music beat.

## 3. Known weak points (fix them when reusing)
- Blue neon on a black shirt loses contrast at phone size: add a darker halo/backplate or raise the white core.
- Arc text and long kashida words are hard to read: keep arcs gentle (≤ 15°) and use them only for short lines.
- Some labels sit low, near the platform caption zone - keep everything inside the user's safe zone.
- No CTA and an abrupt ending.
- The look is blue-only. The user's default preference is white + yellow - ask whether to keep the blue neon or
  switch the neon colour to yellow `#FFD60A` for their videos.
