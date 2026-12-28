# Demo and test results

**Demo**: hook, pivot, attention curve with mini-hooks, chapters, closing line.
Rendered 1080×1920, 30 fps, with sound; every frame sheet (2 per second) looked at by Claude, then fixed and rendered again.

### Automatic check of the final render (`engine/qc.py`)
- PASS  1080x1920  | 1080x1920
- PASS  30 fps  | 30/1
- PASS  h264 yuv420p  | yuv420p
- PASS  loudness -14 +/-1 LUFS  | -14.3 LUFS
- PASS  true peak <= -1 dB  | -4.5 dB
- PASS  audio length  | a 15.97 v 15.97
- PASS  no black frames
- PASS  no frozen picture > 1.2 s
- PASS  captions in safe zone
- PASS  text >= 26 px
- PASS  no text overlaps
- PASS  edge warnings
- PASS  nothing on the face  | face seen in 9 checks
- PASS  new visual at least every 3.5 s  | longest gap 1.63 s from 6.22 s
- 14/14 ok

### Design check (`tools/design_lint.py`)
- design lint: no problems
- 14 frames checked

### Also tested
- `tools/retention.py`: plan for six demo transcripts; hook, pivot and all chapters found in this one. In the reels demo it reported "no pivot", correctly.
- `engine/plan.py`: page opened in Chromium, "Copy plan" returned the filled plan.
- Persian: `timeline` and `chapters` rendered right to left.


## Limits
- Demo footage is stock with a synthetic voice, so lips do not match. No client footage was used.
- Demos are 13–25 s long. A full 60 s edit was not rendered.
- Sound was checked by measurement only, not by ear.
- "Better retention" was not measured: that needs published videos and real viewers.
- Speaker cut-outs (head breaking out of a card), 3D objects and real logos are not built in; import them as footage.
- Persian was tested for captions, titles, bars, funnel, steps, slider, meter, list and timeline. Other scenes with left/right labels need a look first. Arabic, Hebrew and Urdu use the same path but were not tested.
- Whisper's small model misspells Persian; its text was corrected by hand in the test.
- Landscape 16:9 output is not supported by the engine (1080×1920 only). The horizontal rules are guidance.
