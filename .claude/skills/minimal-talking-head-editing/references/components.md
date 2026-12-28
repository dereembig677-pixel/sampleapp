# Components

Every example below is copied from a spec that was really rendered (see `DEMO-RESULTS.md`). `w` and `"@12"` refer to word numbers of that demo: replace them. `t0`/`t1` are seconds.
Common to all graphic scenes: `ground`, `pages`, `textY`, `in`. Base scenes `aroll` and `broll`: see `ENGINE.md`.


## minimal.js

`"scenesFile":["minimal.js"]`

### `textcard`
text only; s.box = highlight box behind one page

Options: `quote`, `box`

```json
{"type": "textcard", "w": 25, "ground": "paper", "in": "pan", "textY": 780, "pages": [{"w": 25, "text": "{60}Most people"}], "box": {"text": "quit", "t": "@27", "y": 940, "size": 170}}
```

### `lineword`
a line runs across the frame and is interrupted by the word; dot travels on it. zig: progression line under step labels

Options: `size` (96), `serif`, `word`, `at` (.5)

```json
{"type": "lineword", "w": 0, "word": "Progress", "at": 0.02, "textY": 1150, "pages": [{"w": 1, "text": "{54}is not a|_{84}straight line."}]}
```

### `staircase`
staircase: each word climbs, camera follows the dot. s.steps=[{label,t}]

Options: `steps`

```json
{"type": "staircase", "w": 6, "in": "up", "steps": [{"label": "up", "t": "@8"}, {"label": "and up", "t": "@10"}, {"label": "and up again", "t": "@12", "big": 1}]}
```

### `illustration`
centre illustration drawn with strokes: brain | hourglass | spiral | eye | head

Options: `asset`, `x` (540), `y` (900), `h` (760), `mono`, `scale` (1), `spin`, `art` ('head'](), `at` (0), `draw` (.9), `inner`, `innerAt` (.8), `halfcircle`

```json
{"type": "illustration", "w": 30, "in": "pan", "art": "head", "inner": "sparkles", "innerAt": "@34-0.1", "at": 0, "draw": 0.8, "y": 800, "scale": 1.15, "textY": 1290, "pages": [{"w": 30, "text": "{54}So keep the habit|_{120}small."}]}
```

### `glowgraph`
glowing thin-line graph; the camera follows the ball. s.shape 'fall'|'rise'|'ucurve'|'peak'|'flat' or s.points [[0..1,0..1]]

Options: `shape` ('rise']), `points`, `at` (.3), `draw` (Math.max(1), `follow`, `marks` ([]), `xLabel`, `yLabel`

```json
{"type": "glowgraph", "in": "pan", "shape": "ucurve", "at": 0.1, "draw": 1.4, "marks": [{"u": 0.5, "text": "the dip", "t": 0.9}], "pages": [{"text": "It gets worse|#{90}then better", "at": 0.2}], "xLabel": "Weeks"}
```

### `objecttext`
object + text: small object, text beside/below, cast shadow

Options: `at` (0), `y` (760), `asset`, `icon`

```json
{"type": "objecttext", "in": "pan", "icon": "clock", "pages": [{"text": "You have|_{120}less time", "at": 0.2}]}
```
