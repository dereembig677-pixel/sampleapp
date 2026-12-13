MAHLIN clothing reel - render project (1080x1920, 30 fps, 39 s)
1. work.mov: ffmpeg -i raw.mp4 -vf "transpose=2,scale=1080:1920,fps=30" (the raw is stored sideways, 4K HEVC 60 fps)
2. track.py work.mov <models> <out>   face track (YuNet) for every frame + MODNet mattes for the behind-the-speaker shots
3. align.py voice.wav words.json      CTC word times (the T table at the top of gfx.html comes from these)
4. prep.py track_raw.json track.json  smoothed head track in output coordinates; camera/punch-ins live in edl.py
5. node render.js <gfx dir> <i> <n>   graphics layers back/front/glass from gfx.html (Playwright)
6. composite.py ... per chunk, then concat + mix.py audio, loudnorm -14 LUFS
