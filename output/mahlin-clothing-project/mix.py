# usage: mix.py <work.mov> <sfx dir> <out.wav>
# Keeps the original voice + music bed, adds SFX on the graphic events (files from the user's Drive packs),
# each SFX peak-normalised then set by gain (dB). Loudness is normalised afterwards with ffmpeg.
import sys, subprocess, numpy as np
SRC, SFX, OUT = sys.argv[1:4]; SR = 48000
def load(path, ss=0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
base = load(SRC)
# (time s, file, gain dB, [source offset s, max duration s])
CUES = [
    (0.00, "subdrop.wav", -18), (0.12, "shine.mp3", -19), (0.24, "click2.mp3", -21),
    (1.70, "text1.wav", -16), (2.80, "pop.mp3", -14), (2.95, "click4.mp3", -19),
    (4.15, "ui6.mp3", -13), (4.72, "click2.mp3", -24), (5.10, "click2.mp3", -25), (5.50, "click2.mp3", -25),
    (6.30, "text3.wav", -15), (7.50, "text1.wav", -16), (8.02, "click5.mp3", -18),
    (9.05, "hit.mp3", -15), (9.09, "whoosh1.wav", -16, 0, 1.1), (9.40, "click2.mp3", -24),
    (11.27, "text3.wav", -15), (11.90, "click4.mp3", -21),
    (13.30, "click2.mp3", -23), (14.43, "text1.wav", -15), (14.85, "pop.mp3", -16), (15.10, "click4.mp3", -22),
    (16.63, "click2.mp3", -23), (18.04, "tonalwhoosh.wav", -19), (18.29, "text3.wav", -15),
    (19.42, "hit.mp3", -16), (19.46, "ui6.mp3", -18), (19.50, "click5.mp3", -18), (20.49, "pop.mp3", -14),
    (21.70, "hit.mp3", -21), (21.84, "text1.wav", -15), (22.90, "click2.mp3", -23),
    (25.11, "ui6.mp3", -15), (25.83, "click2.mp3", -23), (26.20, "click2.mp3", -24), (26.64, "select.mp3", -16),
    (28.15, "click2.mp3", -23), (29.62, "hit.mp3", -16), (29.66, "tonalwhoosh.wav", -19),
    (30.89, "text1.wav", -15), (31.93, "click5.mp3", -18),
    (33.98, "click2.mp3", -23), (34.75, "text3.wav", -15), (35.10, "pop.mp3", -16),
    (35.43, "riser.wav", -17, 1.5, 1.0),
    (36.433, "hit.mp3", -12), (36.433, "click5.mp3", -16), (36.45, "subdrop.wav", -15), (36.53, "whoosh1.wav", -14, 0, 1.4),
    (36.93, "shine.mp3", -18), (37.28, "click2.mp3", -25), (38.05, "shine.mp3", -20),
]
# count-up ticks under the 100 -> 600 number
for i in range(14): CUES.append((30.2 + i * 0.085, "click4.mp3", -29 + (i % 2) * -2, 0, 0.12))
out = base.copy(); cache = {}
for cue in CUES:
    t, f, gdb = cue[:3]; ss, dur = (cue[3], cue[4]) if len(cue) > 3 else (0, None)
    k = (f, ss, dur)
    if k not in cache:
        a = load(f"{SFX}/{f}", ss, dur); a /= max(1e-6, np.abs(a).max()); a *= 10 ** (-1 / 20)
        fl = int(0.01 * SR); a[-fl:] *= np.linspace(1, 0, fl)[:, None]; cache[k] = a
    a = cache[k] * 10 ** (gdb / 20); i0 = int(t * SR); i1 = min(len(out), i0 + len(a))
    out[i0:i1] += a[:i1 - i0]
# fade the last 0.4 s with the picture
fl = int(0.4 * SR); out[-fl:] *= np.linspace(1, 0, fl)[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", OUT], input=out.astype(np.float32).tobytes())
print("ok", len(CUES), "cues")
