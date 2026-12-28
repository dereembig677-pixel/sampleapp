# Demo and test results

**Demo**: a 25 s "three mistakes" reel with all four scene types.
Rendered 1080×1920, 30 fps, with sound; every frame sheet (2 per second) looked at by Claude, then fixed and rendered again.

### Automatic check of the final render (`engine/qc.py`)
- PASS  1080x1920  | 1080x1920
- PASS  30 fps  | 30/1
- PASS  h264 yuv420p  | yuv420p
- PASS  loudness -14 +/-1 LUFS  | -14.2 LUFS
- PASS  true peak <= -1 dB  | -4.5 dB
- PASS  audio length  | a 25.10 v 25.10
- PASS  no black frames
- PASS  no frozen picture > 1.2 s
- PASS  captions in safe zone
- PASS  text >= 26 px
- PASS  no text overlaps
- PASS  edge warnings
- PASS  nothing on the face  | face seen in 39 checks
- PASS  new visual at least every 3.5 s  | longest gap 1.87 s from 13.8 s
- 14/14 ok

### Design check (`tools/design_lint.py`)
- 0.6s low contrast 4.5 (needs 4.5): '2'
- 3.2s low contrast 4.1 (needs 4.5): 'Professional'
- 3.8s low contrast 4.0 (needs 4.5): 'Professional'
- 4.6s low contrast 4.3 (needs 4.5): 'Beginner'
- 4.6s low contrast 4.0 (needs 4.5): 'Professional'
- 10.6s low contrast 1.2 (needs 3): '25 percent smaller.'
- 15.6s low contrast 1.7 (needs 3): 'the more special'
- 19.8s low contrast 4.5 (needs 4.5): 'Harsh white'
- 24 frames checked

### Also tested
- Other half-screen tops, `centre`, `ring`, second camera move of `track`: `examples/show-reels.jpg`.
- **Persian**, word-timed to a Persian voice: 14/14 checks, joined letters, half-space, digits and right-to-left UI looked at (`examples/show-persian.jpg`). Fixed on the way: slider, chapter circles, list and timeline were running left to right.
- Fixed on the way: half-screen captions sat on the forehead → `captionOn:"top"`.


## Limits
- Demo footage is stock with a synthetic voice, so lips do not match. No client footage was used.
- Demos are 13–25 s long. A full 60 s edit was not rendered.
- Sound was checked by measurement only, not by ear.
- "Better retention" was not measured: that needs published videos and real viewers.
- Speaker cut-outs (head breaking out of a card), 3D objects and real logos are not built in; import them as footage.
- Persian was tested for captions, titles, bars, funnel, steps, slider, meter, list and timeline. Other scenes with left/right labels need a look first. Arabic, Hebrew and Urdu use the same path but were not tested.
- Whisper's small model misspells Persian; its text was corrected by hand in the test.
- Landscape 16:9 output is not supported by the engine (1080×1920 only). The horizontal rules are guidance.
