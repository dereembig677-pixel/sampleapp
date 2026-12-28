# Demo and test results

**Demo**: funnel, growing ring, big-word rest, line pipeline, crowd, CTA.
Rendered 1080×1920, 30 fps, with sound; every frame sheet (2 per second) looked at by Claude, then fixed and rendered again.

### Automatic check of the final render (`engine/qc.py`)
- PASS  1080x1920  | 1080x1920
- PASS  30 fps  | 30/1
- PASS  h264 yuv420p  | yuv420p
- PASS  loudness -14 +/-1 LUFS  | -14.1 LUFS
- PASS  true peak <= -1 dB  | -4.4 dB
- PASS  audio length  | a 16.23 v 16.23
- PASS  no black frames
- PASS  no frozen picture > 1.2 s
- PASS  captions in safe zone
- PASS  text >= 26 px
- PASS  no text overlaps
- WARN  edge warnings  | THE THING (right of x=900) @7
- PASS  nothing on the face  | face seen in 16 checks
- PASS  new visual at least every 3.5 s  | longest gap 1.92 s from 14.31 s
- 14/14 ok

### Design check (`tools/design_lint.py`)
- 13.6s low contrast 2.8 (needs 3): 'traffic'
- 12 frames checked

### Also tested
The other 14 scene types rendered as stills and looked at: `examples/show-kallaway.jpg`. Fixed on the way: exchange labels hidden by the moving cards, wrong phone icon.


## Limits
- Demo footage is stock with a synthetic voice, so lips do not match. No client footage was used.
- Demos are 13–25 s long. A full 60 s edit was not rendered.
- Sound was checked by measurement only, not by ear.
- "Better retention" was not measured: that needs published videos and real viewers.
- Speaker cut-outs (head breaking out of a card), 3D objects and real logos are not built in; import them as footage.
- Persian was tested for captions, titles, bars, funnel, steps, slider, meter, list and timeline. Other scenes with left/right labels need a look first. Arabic, Hebrew and Urdu use the same path but were not tested.
- Whisper's small model misspells Persian; its text was corrected by hand in the test.
- Landscape 16:9 output is not supported by the engine (1080×1920 only). The horizontal rules are guidance.
