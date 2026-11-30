# "Best advice" reel — reference analysis and the rules applied

Raw: podcast, 1:55:16, 1920×1080 VP9, 23.976 fps. Clip: Q&A at **1:49:37** (6577 s).
Output: `output/advice-reel.mp4`, 1080×1920, 14.64 s (v4), H.264 + AAC, −14.5 LUFS, −1.4 dBTP.

## What the 7 references are
Six of the seven references cut **this exact moment** from the same podcast (host: "What's the best piece of advice
you've ever received?" → guest: "Don't chase p\*ssy."), each by a different editor. That makes them a direct
comparison of text treatments over identical footage. (`shadowmotiv` was sent twice; the files are identical.)

| # | Reference | Format | Text system |
|---|-----------|--------|-------------|
| 03 | avelon_in | 16:9 | Mixed stack, top-right: thin serif italic kicker ("what's the") → huge geometric caps (BEST) → bold lowercase (piece) → serif italic (of) → caps with video/texture fill (ADVICE). Answer in pink caps. Logo end card. |
| 04 | hustlingvision | 9:16 letterbox | Tiny white lowercase subtitles, centred. No hierarchy at all. Logo end card. The weakest one: no hook graphics. |
| 05 | jackhneel (55 s) | 9:16 full bleed | Different video, same school: one or two words at a time, white bold sans in the centre, numbers in green with a counter, emoji/logo stickers, UI B-roll. |
| 06 | jackhneel | 16:9 | Plain small lowercase subtitles, one whip-pan blur transition between speakers. |
| 07 | orynix_flow | 16:9 | Condensed CAPS (Barlow-Condensed style) with a small serif-italic kicker; words slide up into place. **Hard cut to a black card** for "YOU'VE / EVER / RECEIVED", where the coming words wait in grey and turn white as they are spoken. Answer as small mixed caps + "pus\*y" in serif. |
| 08 | shadowmotiv | 16:9 | **Best hook.** Huge heavy sans stacked in the negative space beside the head; each new line overlaps the line above with a soft drop shadow; "advice" switches to a large serif italic. Answer: condensed caps "DON'T / CHASE / P\*SSY" stacked the same way. Logo end card. |
| 09 | thequietsociety | 16:9 letterbox | Small bold sans words placed left/right of the speaker; the emotional word ("advice", "p\*ssy.") switches to a large serif italic. |

## Design rules (common to the strong references)
1. **Two fonts, two jobs.** A heavy (condensed) grotesk in CAPS carries the meaning words; a serif italic, lowercase,
   does two things: small = connective words (what's the, of, in my); large = the emotional or punch word
   (advice, p\*ssy). Never a third font.
2. **Hierarchy by size, not colour.** Small kicker → huge keyword → medium → huge keyword. 3–4 rows max per lockup.
3. **Tight, overlapping stack.** Negative leading: each lower line sits on top of the line above it, with a soft
   shadow under it, so the stack reads as one block with depth (ref 08).
4. **White text.** Colour is at most one accent per video (pink/green in 03/05). Grey only as a "not yet said" state (07).
5. **Placement in negative space**, never over the face: beside the head in 16:9; on the dark chest in 9:16.
6. **Censor in text, not in audio** (p\*ssy with an asterisk; the audio plays as spoken in every reference).

## Animation rules
| Type | How it enters | Why |
|------|---------------|-----|
| Caps keyword | Appears **on the spoken syllable** (1–2 frames early), short rise + tiny scale-down + blur-to-sharp, ≈5 frames, expo ease-out. No bounce. | The eye lands on the word as the ear hears it; that sync is what makes it feel "edited" rather than subtitled. |
| Serif italic word | Softer and slower: fade + blur-to-sharp, ≈7 frames, small rise. | It is the *feeling* word; the calmer entry makes it read as voice/tone, contrasting the hard caps. |
| Stack build | Word by word, line by line, each line under the last; the block grows. | Builds suspense through the question: the viewer reads ahead and waits for the answer. |
| Black card (07) | Hard cut to black; all words of the phrase shown grey, each turns white when spoken. | A pattern interrupt in the first 2 s (the strongest retention moment), and it frames the question like a title. |
| Exit | Hard cut with the picture on a camera change; inside a shot, a 4-frame fade/blur up. | Text belongs to the shot; nothing lingers over a reaction shot. |
| Reaction shot | **No text** on the host's laugh. | Gives the punchline room to land; the face is the content. |
| Camera | Slow digital push on talking shots; a quick punch-in on the punch word. | Keeps a static podcast frame alive; the punch-in marks the joke. |

## What I built (and why each choice)
Timeline v4 (output seconds). Beat period after the 8% speed-up P = 0.387 s; drop = 3.40 s on "DON'T".
Every cut after the drop sits on the beat grid (error ≤ 20 ms, i.e. under half a frame).
| t | Picture | Text |
|---|---------|------|
| 0.00–1.29 | Host asks (cut "I guess" so it starts on the question) | `what's the` (serif) / **BEST** / **PIECE** *of* / *advice* — built word by word |
| 1.29–2.63 | **Black card**, audio continues; the host's 0.44 s pause is removed under the card | **YOU'VE / EVER / RECEIVED?** arrive one by one: faded (34% grey, blur→sharp), then white when spoken |
| 2.63–4.55 | Guest: 2-beat silent pause (riser builds), drop on "DON'T"; punch-in on beat 2 | **DON'T / CHASE** / *p\*ssy.* overlapping stack (ref 08) |
| 4.55–6.13 | Host laughs — cut on beat 3 (J-cut: picture 0.15 s ahead of the laugh) | none |
| 6.13–8.05 | Guest names the source (cut on beat 7) → raw cut to the Gay Talese photo lands on beat 10 | *famous American writer,* / **GAY TALESE** (the one yellow accent) |
| 8.05–13.10 | Guest, tighter framing (cut on beat 12); punch-ins on beat 18 (STICKS) and beat 23 — the final "p\*ssy" is placed exactly on beat 23 | *the best advice* / **HE GAVE ME** → *which still* / **STICKS** / *in my* **MIND.** → **DON'T / CHASE** / *p\*ssy.* |
| 13.10–14.64 | **Host laughing** (1:53:10, a different laugh from the first) — cut on beat 25, held 4 beats | none: the reaction is the payoff, then it loops into the question |

- Hook: the first frame already has text, and the question is the hook (as in every reference). The answer lands at 3.9 s.
- Story: question → punchline → laugh → who said it → "still sticks in my mind" → the punchline again → the host
  cracking up, which loops cleanly back into the host asking the question when Instagram replays it.
- Fonts (2): **Barlow Condensed ExtraBold** (caps) + **Newsreader 60pt Italic** (serif), both from the supplied folder.
- Colour: white; yellow `#FFD60A` only on the name. Safe zone: all text between y 960 and 1460, x 80–1000.
- Music (v2): the user's song "4 Raws" (EsDeeKid), instrumental only. Song map: 0–12.5 s quiet intro, vocal tag
  12.9–13.35 s, beat drops at 13.40 s (143.5 BPM), 13.4–26 s full beat with no vocals, then vocals to 2:12.
  Used the Demucs htdemucs `no_vocals` stem from song 10.04 s so the **drop lands on "DON'T"**: quiet build under
  the question and the guest's silent beat, then the beat hits on the punchline. v3 (user request): music +3 dB
  (intro −7.5 dB, beat −14 dB) and 8% faster (≈155 BPM, pitch kept), sidechain-ducked under the voice
  (dialogue ≈ −13 LUFS momentary, beat alone ≈ −17).
- SFX (v4, all Mixkit): arrow whoosh + low boom into the black card, small sweep out of it; a cinematic riser across
  the card and the guest's silent beat plus a reverse swell, both cut dead at their peak = the drop on "DON'T";
  camera flash on the photo.
- Picture (v4): Real-ESRGAN `realesr-general-x4v3` (bf16 on CPU, `sr.py`) on a 660 px strip around each crop,
  stored at ×2 and blended 70/30 with Lanczos so skin stays natural; light unsharp on top. Removes the softness of the
  1.8–2.3× vertical blow-up.
- Colour grade (v2, `grade()` in composite.py): filmic S-curve (60%), lifted blacks (≈ 2–4%), highlight shoulder
  above 85%, split-tone teal shadows / warm highlights via per-channel curves, saturation −16%. Applied to footage
  only (never the text), plus the vignette / bottom gradient / fine grain.

## Rebuild
```
python3 edl.py                                   # frame-accurate EDL + word times -> edl.json
for i in 0 1 2 3; do node render.js <gfx> 23.976023976 351 - $i 4 & done; wait
SR_WEIGHTS=realesr-general-x4v3.pth SR_CACHE=<dir> python3 composite.py <raw.mp4> <gfx> <video_noaudio.mp4>
ffmpeg -i <video_noaudio.mp4> -c:v libx264 -preset slow -crf 18 -maxrate 16M -bufsize 32M -pix_fmt yuv420p <video_ig.mp4>
python3 -m demucs --two-stems=vocals -n htdemucs -o sep song.wav     # -> sep/htdemucs/song/no_vocals.wav
python3 mix.py <raw.mp4> <video_ig.mp4> <out.mp4> ~/.claude/skills/ghost-editor/library <no_vocals.wav>
```
Fonts go in `fonts/` (see FONTS.txt; not committed).
