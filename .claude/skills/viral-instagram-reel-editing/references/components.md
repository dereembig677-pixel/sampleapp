# Components

Every example below is copied from a spec that was really rendered (see `DEMO-RESULTS.md`). `w` and `"@12"` refer to word numbers of that demo: replace them. `t0`/`t1` are seconds.
Common to all graphic scenes: `ground`, `pages`, `textY`, `in`. Base scenes `aroll` and `broll`: see `ENGINE.md`.


## reels.js

`"scenesFile":["reels.js"]`

### `half`
half screen: slides open from the top in 8 frames; speaker keeps the bottom half; caption at the seam above the head

Options: `close`, `src` ('speaker'), `fx`, `fy` (.3), `zoom` (1), `captionOn`, `top`, `head`

```json
{"type": "half", "captionOn": "top", "w": 56, "fy": 0.1, "close": 1, "top": {"type": "swatches", "items": [{"color": "#000000", "label": "Harsh black", "t": "@57"}, {"color": "#FFFFFF", "label": "Harsh white", "t": "@59"}, {"color": "#EE1010", "label": "Bright red", "t": "@61"}]}, "pages": [{"w": 56, "text": "={50}harsh _blacks,", "anim": "write"}, {"w": 58, "text": "={50}harsh _whites,", "anim": "write"}, {"w": 60, "text": "={50}and _bright _reds", "anim": "write"}, {"w": 63, "text": "={50}always look _cheap.", "anim": "write"}], "srcIn": 7.7}
```

### `track`
full screen A: asset card, camera tracks to text top-left then bottom-right

Options: `ta` (.3), `tb` (2), `asset`, `overlay`

```json
{"type": "track", "in": "pan", "asset": "edit", "ta": 0.1, "tb": 1.5, "pages": [{"text": "The biggest|_{100}beginner sign", "at": 0.2, "anim": "write"}, {"text": "huge icons and|_{100}huge shapes", "at": 1.6, "anim": "write"}]}
```

### `centre`
full screen B: centre object, two supporting cards on the diagonal (three-object rule)

Options: `at` (.1), `y` (880), `asset`, `icon` ('eye'), `cards` ([]), `foot`

```json
{"type": "centre", "in": "pan", "icon": "eye", "cards": [{"label": "Timeline", "t": 0.4}, {"label": "Sound FX", "kind": "wave", "t": 0.7}], "pages": [{"text": "Save effects for|_{100}one moment", "at": 0.1, "anim": "write"}], "foot": [{"text": "=the one that _matters", "at": 0.9, "anim": "write"}]}
```

### `ring`
full screen C: names orbit slowly round a statement, then leave; a final line writes out

Options: `items`, `outAt`, `every` (.16)

```json
{"type": "ring", "in": "pan", "items": ["Aurora", "North", "Vale", "Lumen", "Atlas", "Fern", "Opal"], "every": 0.1, "pages": [{"text": "Quiet brands use|_{84}dull colors", "at": 0.3, "anim": "write", "end": 2.0}, {"text": "{60}It simply looks|_{110}high end.", "at": 2.2, "anim": "write"}], "outAt": 1.9}
```

- UI for `aroll`: `steps`
- UI for `aroll`: `slider`
- UI for `aroll`: `chip`
- half-screen top: `shrink`
- half-screen top: `meter`
- half-screen top: `swatches`
- half-screen top: `versus`
- half-screen top: `icon`

```json
"ui": {"type": "steps", "warn": 1, "at": "@1", "every": 0.18, "y": 1350}
"ui": {"type": "slider", "left": "Beginner", "right": "Professional", "at": "@12", "dur": 1.0, "y": 1360}
"top": {"type": "shrink", "at": "@34-0.1", "tag": "-25%"}
"top": {"type": "meter", "at": "@48-0.05"}
"top": {"type": "swatches", "items": [{"color": "#000000", "label": "Harsh black", "t": "@57"}, {"color": "#FFFFFF", "label": "Harsh white", "t": "@59"}, {"color": "#EE1010", "label": "Bright red", "t": "@61"}]}
"top": {"type": "versus", "a": {"icon": "moon", "label": "Before", "t": 0.2}, "b": {"icon": "sparkles", "label": "After", "t": 0.7}}
"top": {"type": "icon", "icon": "clock", "at": 0.1}
"ui": {"type": "chip", "text": "Save this for later", "icon": "star", "at": 0.3, "y": 1340}
```

## psychology.js

`"scenesFile":["psychology.js"]`

### `attention`
attention curve. s.dropAt = when interest falls, s.hooks = [{t,label}] each lifts the line back

Options: `hooks` ([]), `yLabel` ('Attention'), `xLabel` ('Time')

```json
{"type": "attention", "w": 19, "in": "pan", "ground": "kwhite", "textY": 470, "pages": [{"w": 19, "text": "{52}Attention drops|*{80}after every idea.", "end": "@24"}, {"w": 24, "text": "{52}So plant|*{84}a small hook,"}, {"w": 29, "text": "{52}every|*{84}few seconds."}], "at": 0.05, "draw": 1.4, "hooks": [{"t": "@27", "label": "question"}, {"t": "@29", "label": "example"}, {"t": "@31", "label": "reveal"}]}
```

### `chapters`
chapters: s.items=[{title}], s.active index, s.from previous index, s.at fill time

Options: `items`, `in0` (0), `active`, `at` (.5)

```json
{"type": "chapters", "in": "pan", "items": [{"title": "قلاب قوی"}, {"title": "فصل‌های روشن"}, {"title": "یک درخواست"}], "active": 1, "at": 0.4, "pages": []}
```

### `hookflow`
the hook element, literal: s.icon streams of people flowing into a screen (promise), s.kind 'flow'

Options: `at` (0), `n` (16), `every` (.09)

```json
{"type": "hookflow", "w": 34, "at": 0, "pages": [{"w": 34, "text": "{52}show|*{92}the promise,"}, {"w": 37, "text": "{52}don't just|*{104}say it."}]}
```

### `proof`
proof: a number that counts and lands on the word

Options: `name` ('Your channel'), `sub` ('Followers'), `at` (.3), `dur` (1.1), `from` (0), `to`

```json
{"type": "proof", "in": "pan", "from": 0, "to": 12400, "name": "Demo Channel", "pages": [{"text": "It worked|*{100}for us", "at": 0}]}
```

### `timeline`
compare: weak vs strong first seconds as two timeline bars: s.rows=[{label, parts:[[len,'context'|'value',text]], t}]

Options: `rows`

```json
{"type": "timeline", "w": 9, "pages": [{"w": 9, "text": "{50}and it's not because|*{84}of your topic."}], "textY": 520, "rows": [{"label": "Most videos", "t": 0.15, "parts": [[5, "context", "slow start"], [4, "value", "value"]]}, {"label": "Videos people finish", "t": 0.75, "parts": [[1.4, "value", "hook"], [7.6, "value", "value"]]}]}
```
