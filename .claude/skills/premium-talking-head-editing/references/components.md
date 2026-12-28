# Components

Every example below is copied from a spec that was really rendered (see `DEMO-RESULTS.md`). `w` and `"@12"` refer to word numbers of that demo: replace them. `t0`/`t1` are seconds.
Common to all graphic scenes: `ground`, `pages`, `textY`, `in`. Base scenes `aroll` and `broll`: see `ENGINE.md`.


## premium.js

`"scenesFile":["premium.js"]`

### `circles`
three (or N) items rising on a diagonal, named as they are spoken

Options: `items`, `slots`

```json
{"type": "circles", "w": 5, "in": "pan", "items": [{"icon": "moon", "label": "Sleep", "t": "@10-0.15"}, {"icon": "dumbbell", "label": "Movement", "t": "@11-0.2"}, {"icon": "sparkles", "label": "Daylight", "t": "@13-0.35"}], "pages": [{"w": 5, "text": "{54}It rests on|*{104}three things."}]}
```

### `threshold`
threshold: pill sits on a dotted line, line has short tails; a marker tries and fails / passes

Options: `at` (.1), `label`, `pillAt` (.3), `balls` ([{ x)

```json
{"type": "threshold", "w": 14, "lead": -0.1, "in": "pan", "at": 0.1, "label": "Threshold", "pillAt": "@19-0.1", "balls": [{"x": 300, "to": 1030, "t": "@19"}, {"x": 790, "to": 1010, "t": "@19+0.2"}], "pages": [{"w": 14, "text": "{54}The real|*{104}problem is"}]}
```

### `personring`
person in a circle with small tags around: "what you can do" list

Options: `src` ('speaker'), `fx`, `fy` (.2), `tags`

```json
{"type": "personring", "w": 35, "in": "pan", "src": "speaker", "fy": 0.05, "tags": [{"text": "Sleep earlier", "t": "@40", "a": -125}, {"text": "Walk 10 minutes", "t": "@42", "a": 128}, {"text": "One task", "t": "@47", "a": 52}], "pages": [{"w": 35, "text": "{54}You can learn to|*{120}focus."}], "srcIn": 2}
```

### `stills`
three stills, one selector box jumps to the one being said

Options: `items`

```json
{"type": "stills", "in": "pan", "items": [{"src": "speaker", "label": "Talk", "t": 0.3}, {"src": "work", "label": "Build", "fx": 0.8, "t": 0.9}, {"src": "read", "label": "Read", "fx": 0.5, "t": 1.5}], "pages": [{"text": "Three ways|*{92}to learn", "at": 0.1}]}
```


## podcast.js

`"scenesFile":["podcast.js"]`

### `question`
question card: text upper half, guest (cut-out or framed) lower half, logos/icons + one wavy line

Options: `lineAt` (.15), `src` ('speaker'), `cutout`, `fx`, `fy` (.2), `chips` ([])

```json
{"type": "question", "src": "guest", "srcIn": 4, "fy": 0.1, "chips": [{"icon": "smartphone", "x": 210, "y": 760}, {"icon": "clock", "x": 880, "y": 800}], "pages": [{"text": "How do you|_{110}stay focused?", "at": 0.1}]}
```

### `bars`
two-bar / N-bar graph: rising bar in accent, falling bar shrinks and greys

Options: `bars`

```json
{"type": "bars", "in": "pan", "bars": [{"label": "استرس", "from": 30, "to": 95, "t": 0.4, "up": "۹۵٪"}, {"label": "تمرکز", "from": 90, "to": 28, "t": 0.4, "up": "۲۸٪"}], "pages": [{"text": "تمرکز|*{104}کم می‌شه", "at": 0.1}]}
```

### `twoobj`
two objects on the diagonal, text between

Options: `pos` ([[300), `objs`

```json
{"type": "twoobj", "in": "pan", "objs": [{"icon": "smartphone", "label": "Phone", "t": 0.1}, {"icon": "moon", "label": "Sleep", "t": 0.8}], "pages": [{"text": "You cannot|*{96}keep both", "at": 0.3}]}
```
