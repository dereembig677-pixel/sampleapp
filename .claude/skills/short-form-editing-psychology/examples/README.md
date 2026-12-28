# Example

`psychology.spec.json` + `psychology.words.json` + `psychology.voice.m4a` = the full project of the demo `psychology.demo.mp4`; `psychology.sheet.jpg` shows it twice per second.
Footage in the demo: Mixkit stock clips (Stock Video Free License) and a synthetic voice (Piper, public-domain voice). The people are stock-footage actors; they never said these words.
The raw clips are not included (the licence does not allow handing them on as files). Put your own `speaker.mp4` next to the spec, or run `tests/run_tests.sh`, which makes stand-ins.
Render: `node ../engine/render.js psychology.spec.json out.mp4`
