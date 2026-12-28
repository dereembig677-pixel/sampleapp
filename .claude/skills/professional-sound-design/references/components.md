# Components

Every example below is copied from a spec that was really rendered (see `DEMO-RESULTS.md`). `w` and `"@12"` refer to word numbers of that demo: replace them. `t0`/`t1` are seconds.
Common to all graphic scenes: `ground`, `pages`, `textY`, `in`. Base scenes `aroll` and `broll`: see `ENGINE.md`.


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
