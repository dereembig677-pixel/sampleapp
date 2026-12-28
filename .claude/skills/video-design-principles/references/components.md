# Components

Every example below is copied from a spec that was really rendered (see `DEMO-RESULTS.md`). `w` and `"@12"` refer to word numbers of that demo: replace them. `t0`/`t1` are seconds.
Common to all graphic scenes: `ground`, `pages`, `textY`, `in`. Base scenes `aroll` and `broll`: see `ENGINE.md`.


## design.js

`"scenesFile":["design.js"]`

### `oneobject`
depth elements: top-left and bottom-right, blurred and faded

Options: `at` (0), `obj`, `r` (190)

```json
{"type": "oneobject", "w": 26, "in": "pan", "depth": true, "obj": {"icon": "sparkles"}, "pages": [{"w": 26, "text": "{54}and blur the edges|_{120}for depth."}]}
```

### `objecttop`


Options: `at` (0), `obj`, `r` (210)

```json
{"type": "objecttop", "in": "pan", "obj": {"icon": "mail"}, "pages": [{"text": "Send it|_{120}today", "at": 0.2}]}
```

### `assetedge`


Options: `at` (0), `obj`

```json
{"type": "assetedge", "in": "pan", "obj": {"icon": "mic", "round": 1}, "pages": [{"text": "The voice|_{120}comes first", "at": 0.2}]}
```

### `diagonal`
diagonal: big front object, small desaturated back object

Options: `at` (0), `at2` (.3), `back`, `obj`

```json
{"type": "diagonal", "in": "pan", "obj": {"icon": "target"}, "back": {"icon": "x"}, "pages": [{"text": "One goal,|*{84}not ten", "at": 0.3}]}
```

### `twodiag`
two equal objects on the diagonal + words in the free corners

Options: `ta` (0), `tb` (.5), `pick`, `pickAt` (1.2), `a`, `b`

```json
{"type": "twodiag", "w": 13, "in": "pan", "a": {"icon": "smartphone", "label": "Left", "round": 0}, "b": {"icon": "mail", "label": "Right", "color": "#5B2A1E"}, "ta": 0, "tb": "@14", "textY": 310, "pages": [{"w": 13, "text": "{54}Two objects need|_{110}balance."}]}
```

### `uifocus`
UI focus: the control that matters ends in the centre cell

Options: `at` (.8), `button`

```json
{"type": "uifocus", "in": "pan", "button": "Publish", "at": 0.5, "pages": [{"text": "Press|*{100}publish", "at": 0.1}]}
```

### `contrast`
contrast demo: a field of the same shape, one differs by s.by = color|size|shape

Options: `at` (.6), `by`

```json
{"type": "contrast", "w": 17, "in": "pan", "by": "color", "at": "@21-0.15", "pages": [{"w": 17, "text": "{54}Use contrast|{54}to say"}, {"w": 21, "text": "_{130}look here."}]}
```

### `ratio`
60/30/10 shown as areas

Options: `colors` ([P(), `labels` (['60')

```json
{"type": "ratio", "w": 23, "in": "up", "labels": ["60", "30", "10"]}
```

### `thirds`
placement: 3x3 grid; focal cell then secondary cells light up

Options: `focalAt` (.6), `edgeAt` (99), `icon`

```json
{"type": "thirds", "w": 6, "in": "pan", "icon": "target", "focalAt": "@12-0.1", "pages": [{"w": 6, "text": "{54}Put the main thing|_{104}in the center."}]}
```
