v2 of the ceramic iPhone Short.
- 3d/phone.html: original three.js ceramic phone (hook, macro, orbit, "which part" exploded highlights, comparison).
  Needs three@0.160.0 (build/three.module.js + examples/jsm/environments/RoomEnvironment.js) in 3d/lib/.
  Render: node 3d/shot.js frames3d 30 <frames> -> composite.py reads ../proj3d/frames3d (adjust F3D).
- gfx.html: text layer (Morabba Light + Morabba Bold; fonts not included, licensed).
  Safe zone used: x 65-900, y 285-1250 (YouTube Shorts + Instagram Reels).
- B-roll: Pinterest, see SOURCES.txt (not included; owners' rights).
- Music: Mixkit "Brainiac" (ghost-editor library), offset so a beat lands on the hook hit at 1.96 s. SFX: ghost-editor library.
Final audio: ffmpeg ... -af "volume=0.6dB,alimiter=limit=0.85:level=disabled" -> -14.1 LUFS, TP -1.1 dB
