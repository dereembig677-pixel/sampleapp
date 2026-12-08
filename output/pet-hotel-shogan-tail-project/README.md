# Pet Hotel Shogan - tail-signals reel (subtitled)

- Source: 720x1280 24 fps, 10.0 s (Persian voice-over). Output: 1080x1920, 11.6 s (adds a 1.6 s logo outro).
- Transcript (corrected): فکر کردی دم‌تکون دادنم الکیه؟ / نه، من با دمم بهت علامت می‌دم. /
  اگه شل و آزاد باشه یعنی آرومم / و اگه سفت و رو به بالا باشه یعنی احساس خطر می‌کنم و به اطرافم اعتماد ندارم.
- Word times: Whisper large-v3 + CTC forced alignment (wav2vec2-large-xlsr-53-persian) -> words.json.
- Graphics: overlay.html (canvas render(t)), rendered by rend.js (Playwright) to transparent PNGs,
  composited by compose.py (OpenCV). Needs Morabba-Black.ttf as morabba.ttf next to overlay.html (licensed, not committed).
- SFX (from the user's Google Drive, "UI SFX ( CUTFLOW )"): Select 2_SFX (0.10, 4.60, 6.38 s), Whoosh 1 (2.74),
  Clinking Chimes Notification (5.52), mixkit zoom-out (6.88), Low End Error Warning (8.09),
  Refined Tonal Whoosh (9.95), Shine Sound Effect (10.37). Mixed, loudness -14 LUFS, peak -1.5 dB.
