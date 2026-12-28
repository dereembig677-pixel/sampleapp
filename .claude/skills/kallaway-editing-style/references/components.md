# Components

Every example below is copied from a spec that was really rendered (see `DEMO-RESULTS.md`). `w` and `"@12"` refer to word numbers of that demo: replace them. `t0`/`t1` are seconds.
Common to all graphic scenes: `ground`, `pages`, `textY`, `in`. Base scenes `aroll` and `broll`: see `ENGINE.md`.


## kallaway.js

`"scenesFile":["kallaway.js"]`

### `kobject`
1 object showcase

Options: `at` (.1), `src2` ('object'), `h` (520), `icon` ('play'), `accent`, `labels` ([])

```json
{"type": "kobject", "icon": "smartphone", "title": {"small": "Your phone", "big": "is the studio", "t": 0, "t2": 0.25}, "labels": [{"text": "Camera", "x": 230, "y": 760}, {"text": "Editor", "x": 850, "y": 760}]}
```

### `kphone`
2 phone / single video, 3 several videos

Options: `at` (0), `screen`

```json
{"type": "kphone", "in": "pan", "screen": "speaker", "title": {"small": "One simple", "big": "format", "t": 0, "t2": 0.25}}
```

### `kvideos`


Options: `n` (3), `screens` ([]), `at` (0), `pick`, `pickAt` (1)

```json
{"type": "kvideos", "in": "pan", "screens": ["speaker", "edit", "speaker"], "pick": 1, "title": {"small": "Pick the one", "big": "that worked", "t": 0, "t2": 0.25}}
```

### `kfunnel`
4 funnel / listicle: rings rising; s.items labels, s.active

Options: `items`, `at` (.3), `active`, `activeAt` (0)

```json
{"type": "kfunnel", "in": "pan", "title": {"small": "ساده‌ترین راه رشد", "big": "قیف فروش درست", "t": 0, "t2": 0.3}, "items": [{"label": "بازدید"}, {"label": "مشتری"}, {"label": "فروش"}]}
```

### `kscript`
5 script animation: lines typed in a doc, one highlighted

Options: `lines`

```json
{"type": "kscript", "in": "pan", "ground": "kwhite", "title": {"small": "Write the", "big": "script", "t": 0, "t2": 0.25}, "lines": [{"text": "Hook", "t": 0.2}, {"text": "Three ideas", "t": 0.6, "hl": 1}, {"text": "One clear ask", "t": 1.1}]}
```

### `kgraph`
6 graph (bars or line)

Options: `values`, `kind`, `at` (.3), `dur` (1.2), `good`

```json
{"type": "kgraph", "in": "pan", "title": {"small": "Views went", "big": "up", "t": 0, "t2": 0.25}, "good": 1, "values": [{"label": "Jan", "v": 10, "text": "10k"}, {"label": "Feb", "v": 22, "text": "22k"}, {"label": "Mar", "v": 61, "text": "61k", "on": 1}]}
```

### `kprofile`
7 profile

Options: `photo`, `name`, `handle` (''), `from` (0), `to` (0), `at` (.4), `unit` ('followers')

```json
{"type": "kprofile", "in": "pan", "photo": "speaker", "name": "Demo Channel", "handle": "@demo", "from": 1200, "to": 48000, "title": {"small": "From zero to", "big": "a real audience", "t": 0, "t2": 0.25}}
```

### `kprompt`
8 AI prompt

Options: `at` (.35), `cps` (26), `text`

```json
{"type": "kprompt", "in": "pan", "text": "Write three hooks about sleep", "cps": 34, "title": {"small": "Just ask", "big": "the AI", "t": 0, "t2": 0.25}}
```

### `kpipeline`
9 pipeline: nodes joined by a line, camera follows down. s.nodes=[{icon|text,label,t,green}]

Options: `nodes`, `split`, `title`

```json
{"type": "kpipeline", "title": {"small": "From one view", "big": "to a sale", "t": 0, "t2": 0.3}, "w": 28, "in": "pan", "ground": "kwhite", "cy": 860, "nodes": [{"icon": "video", "label": "They watch", "t": "@29"}, {"button": "Get it free", "t": "@33"}, {"icon": "mail", "label": "They open", "t": "@37"}, {"icon": "dollar-sign", "green": 1, "label": "Money comes in", "t": "@42"}]}
```

### `kselect`
10 UI selectors: grid of options, cursor chooses

Options: `items`, `pickAt` (1), `pick`

```json
{"type": "kselect", "in": "pan", "items": ["Hooks", "Stories", "Lists", "Demos"], "pick": 1, "title": {"small": "Choose your", "big": "format", "t": 0, "t2": 0.25}}
```

### `kcrowd`
11 user field / crowd

Options: `rows` (6), `greenAt` (99), `at` (0)

```json
{"type": "kcrowd", "w": 45, "in": "pan", "cy": 1050, "at": 0.1, "greenAt": "@50-0.1", "title": {"small": "The hardest part is", "big": "traffic", "accent": 1, "t": 0, "t2": "@50-0.2"}}
```

### `kring`
12 influencer + growing ring of users, then a white circle closes and $ shows

Options: `photo`, `n` (10), `greenAt` (99), `moneyAt` (99), `at` (.5)

```json
{"type": "kring", "w": 10, "src": "me", "photo": "me", "cy": 960, "at": "@13", "greenAt": "@21", "moneyAt": "@23", "title": {"small": "One good video", "big": "the right people", "t": 0, "t2": "@14", "y": 330}, "srcIn": 12}
```

### `kexchange`
exchange: two people swap things along cornered lines

Options: `ta` (.5), `tb` (1.2), `give` ('video'), `get` ('dollar-sign'), `a`, `b`

```json
{"type": "kexchange", "in": "pan", "ground": "kwhite", "a": "Editor", "b": "Client", "ta": 0.2, "tb": 0.9, "title": {"small": "A fair", "big": "trade", "t": 0, "t2": 0.25}}
```

### `korbit`
13 orbit lines (idea in the centre), 14 roadmap, 15 calendar, 16 metaphor, 17 CTA

Options: `icon` ('brain')

```json
{"type": "korbit", "in": "pan", "icon": "brain", "title": {"small": "It stays in", "big": "their head", "t": 0, "t2": 0.25}}
```

### `kroadmap`


Options: `items`, `split`

```json
{"type": "kroadmap", "in": "pan", "items": [{"label": "Plan", "t": 0.1}, {"label": "Film", "t": 0.6}, {"label": "Edit", "t": 1.1}, {"label": "Post", "t": 1.6}], "title": {"small": "Four", "big": "steps", "t": 0, "t2": 0.25}}
```

### `kcalendar`


Options: `month` ('Week plan'), `days` ([]), `at` (.3), `every` (.1)

```json
{"type": "kcalendar", "in": "pan", "month": "March", "days": [2, 4, 6, 9, 11, 13], "title": {"small": "Post", "big": "three times a week", "t": 0, "t2": 0.25}}
```

### `kscale`
metaphor: a scale tipping: s.left/right labels, s.heavy

Options: `heavy`, `at` (.5), `left`, `right`

```json
{"type": "kscale", "in": "pan", "left": "Views", "right": "Trust", "heavy": "right", "title": {"small": "What matters", "big": "more", "t": 0, "t2": 0.25}}
```

### `kcta`


Options: `word`, `at` (.5), `before`, `after`

```json
{"type": "kcta", "w": 51, "split": 1, "fy": 0.12, "at": "@54", "cy": 760, "word": "FUNNEL", "before": "Comment the word", "after": "I'll send it to you", "caps": [{"w": "comment the word", "t": 0}, {"w": "FUNNEL", "t": "@54"}, {"w": "and I'll send it", "t": "@55"}, {"w": "to you", "t": "@59"}], "srcIn": 2}
```

### `kword`
transitional A-roll with one big caps word and a small line under it

Options: `src` ('speaker'), `fx`, `fy`, `word`, `above`, `small`, `at` (0)

```json
{"type": "kword", "w": 24, "word": "THE THING", "above": "Now here's", "at": "@24", "srcIn": 4.2}
```
