# The render engine (same copy in every one of the 8 skills)

A spec (JSON) says what happens on which spoken word. The engine draws every frame on a canvas in Chromium, so the same spec always gives the same video.
Needs: node 18+, Playwright with Chromium, ffmpeg, python3 with numpy, scipy, pillow, opencv-python-headless, faster-whisper.

## The seven commands (run from the skill folder, or use absolute paths)
```bash
python3 engine/transcribe.py raw.mp4 words.json --lang en --hint "Names, jargon"     # word times; check names and numbers yourself
python3 engine/cut.py raw.mp4 words.json cut.mp4 [--pad .03 --gap .25 --drop 3-9]    # drops pauses + false starts; writes cut.words.json
python3 engine/reframe.py cut.mp4 speaker.mp4 [--face-y .36]                         # 16:9 -> 9:16, nose centred, face in the upper half
python3 engine/palette.py speaker.mp4 palette.json [--brand "#2F6BFF"] --swatch p.png # accent from the footage or the brand
python3 engine/plan.py cut.words.json plan.html [--suggest plan.json]                # a box per line for the human plan, "Copy plan" button
node engine/render.js edit.spec.json out.mp4 --workers 2                             # also: --stills 1.2,3.4  --from 4 --to 7  --guides  --audio mix.wav
python3 engine/sfx.py sheet out.cues.json cues.md ; python3 engine/sfx.py mix voice.wav out.cues.json mix.wav --music song.mp3 --spec edit.spec.json
python3 engine/qc.py out.mp4 --spec edit.spec.json --sheet sheet.jpg
```
Use the output name of `cut.py` that differs from the input words file: it writes `<out>.words.json`.
Always render `--stills` first (seconds) and look at them. Render the MP4 only when the stills are right. Join the approved mix:
`ffmpeg -i out.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart final.mp4`

## Spec
```json
{"lang":"en", "fps":30, "words":"cut.words.json", "scenesFile":["reels.js"],
 "theme":{"palette":{"vibrant":"#2F6BFF","rich":"#123A9E","special":"#8FB4FF","light":"#F4F6FA","dark":"#0E1013"}},
 "footage":{"speaker":"speaker.mp4","work":{"file":"broll.mp4","local":true}},
 "scenes":[
  {"type":"aroll","w":0,"open":true,"name":{"name":"Full Name","role":"What they do"},"pages":[{"w":0,"text":"Most people|*edit backwards"}]},
  {"type":"broll","w":9,"in":"pan","src":"work","pages":[{"w":9,"text":"They start with|_effects"}]}]}
```
- `w` on a scene = the word that starts it; the cut lands 0.06 s before that word. Last scene ends with the last word. (Or give `t0`/`t1` in seconds.)
- `w` on a page = its first spoken word; every caption word then appears 0.05 s before it is heard. The page must contain exactly the spoken words, in order.
- `"@12"` or `"@12+0.2"` anywhere in a scene = the moment word 12 is spoken.
- `in`: `pan` (2 blurred frames out, hard cut, 7 frames decelerating in), `panR`, `up`, `zoom`, `blur`, `fade`, or nothing = hard cut.
- Footage: plain string = speaker clip in sync with the timeline. `local:true` = B-roll that starts at the scene's `srcIn`. Images work too. `.webm` with alpha works for cut-outs.

## Caption shorthand
Lines are split by `|`. First character of a line: `*` special (accent), `_` serif italic, `#` bold, `^` pill, `~` thin, `=` normal.
Then optional `[l]`/`[r]`/`[c]` and `{84}` size in px. Inside a line, `_word`, `*word`, `#word` make ONE word special: `"=Which one _wins?"`.
Page options: `y`, `x`, `maxW` (720 default), `anim`: `blur` (default), `write` (letters fade in along the reading direction), `glitch` (for one mechanical word), `none`; `end`.
Good default: filler line 48–56 px, special line 84–120 px.

## Base scenes in every skill
- `aroll`: `open` (starts at 117 % and settles to 100 %), `zoomFrom`, `drift`, `name:{name,role,side:'right',kind:'block'|'line',y}`, `ui:{type,...}`, `shade` (where the darkening starts, 0–1), `dark`, `textY`.
- `broll`: `src`, `srcIn`, `focus:[x,y]`, `selector:{x,y,w,h,t}`, `arrow:{from,via,to,t}`, `desat`, `tint`, `texture`, `dim`.
- Grounds for graphic scenes: `ground` = `paper`, `dark`, `blue`, `kdark`, `kwhite`, `cast` (paper with a soft window shadow), `tint`.

## Icons
`"icon":"name"` uses `engine/icons/name.svg` (Lucide, ISC licence). Included: LICENSE-lucide.txt arrow-down arrow-left arrow-up-right award badge-check bar-chart-3 battery bed bell bike book-open book bot brain building-2 building cake calendar camera car chart-line chart-pie check circle-check circle-x clapperboard clock cloud coffee coins compass credit-card crown database dollar-sign droplet dumbbell eye file-text film flag flame flask-conical folder gauge gift glasses globe graduation-cap hammer hand-coins hand handshake headphones heart house image key keyboard laptop layers leaf lightbulb link list lock mail map-pin map medal megaphone message-circle mic monitor moon mountain music notebook package palette pause pen pencil phone piggy-bank pill plane play plus power puzzle receipt recycle repeat rocket ruler salad save scale scissors search send server settings shield shopping-bag shopping-cart shuffle sliders-horizontal smartphone smile snowflake sparkles sprout star stethoscope store sun swords tag target thumbs-down thumbs-up timer trash-2 tree-pine trending-up triangle-alert trophy truck tv type umbrella user users utensils video volume-2 wallet wand-sparkles watch wifi wind wrench x zap-off zap 
Any other Lucide icon: `npm pack lucide-static`, copy the svg into `engine/icons/`. Real logos: use the brand's own file as footage/asset, with permission.

## New scene in 5 lines
`J.scenes.myscene = (x, s, lt, d, t) => { J.ground(x, 'cast'); /* draw with lt = seconds since the scene began */ J.pages(x, s, lt, {on:'light'}); }` and
`J.on('myscene', s => [[.2, 'what happens', 'pop']])` for the cue sheet. Put it in your own file and add that file to `scenesFile`.
Move with `J.prog(lt, start, duration)` (ease-out) or `J.prog(..., J.inOut)`. No bounce, no overshoot. Never use random numbers without the seeded helper: frames must be repeatable.
