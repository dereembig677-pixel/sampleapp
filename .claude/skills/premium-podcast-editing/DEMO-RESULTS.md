# Demo and test results

**Demo**: host question, guest answer, two-bar graph, promise, B-roll conclusion.
Rendered 1080×1920, 30 fps, with sound; every frame sheet (2 per second) looked at by Claude, then fixed and rendered again.

### Automatic check of the final render (`engine/qc.py`)
- PASS  1080x1920  | 1080x1920
- PASS  30 fps  | 30/1
- PASS  h264 yuv420p  | yuv420p
- PASS  loudness -14 +/-1 LUFS  | -14.3 LUFS
- PASS  true peak <= -1 dB  | -4.6 dB
- PASS  audio length  | a 15.37 v 15.37
- PASS  no black frames
- PASS  no frozen picture > 1.2 s
- PASS  captions in safe zone
- PASS  text >= 26 px
- PASS  no text overlaps
- PASS  edge warnings
- PASS  nothing on the face  | face seen in 20 checks
- PASS  new visual at least every 3.5 s  | longest gap 2.28 s from 12.26 s
- 14/14 ok

### Design check (`tools/design_lint.py`)
- design lint: no problems
- 13 frames checked

### Also tested
- `question`, `twoobj`, `stills` as stills: `examples/show-podcast.jpg`.
- `tools/clipfinder.py` on a real 20-minute transcript (a lecture, not an interview): runs in under a second or two and gives a sensible shortlist.
- `engine/reframe.py` on five 16:9 clips: face found in 96–100 % of the samples, framing looked at.


## Limits
- Demo footage is stock with a synthetic voice, so lips do not match. No client footage was used.
- Demos are 13–25 s long. A full 60 s edit was not rendered.
- Sound was checked by measurement only, not by ear.
- "Better retention" was not measured: that needs published videos and real viewers.
- Speaker cut-outs (head breaking out of a card), 3D objects and real logos are not built in; import them as footage.
- Persian was tested for captions, titles, bars, funnel, steps, slider, meter, list and timeline. Other scenes with left/right labels need a look first. Arabic, Hebrew and Urdu use the same path but were not tested.
- Whisper's small model misspells Persian; its text was corrected by hand in the test.
- Landscape 16:9 output is not supported by the engine (1080×1920 only). The horizontal rules are guidance.
