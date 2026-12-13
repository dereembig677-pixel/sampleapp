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
    # 0-10 s: the hook carries a little more sound design
    (0.00, "subdrop.wav", -22), (0.15, "shine.mp3", -22),           # ring starts being sewn
    (1.83, "text1.wav", -19),                                       # "producer"
    (3.00, "pop.mp3", -20),                                         # question pill
    (4.08, "whoosh1.wav", -21, 0, 0.9),                             # hang tag swings in
    (6.28, "text3.wav", -20),                                       # "shrunk"
    (7.49, "text1.wav", -21),                                       # "no problem"
    (9.08, "whoosh1.wav", -20, 0, 1.0),                             # glass patch rises
    # after 10 s: only the story beats, quieter
    (11.29, "text3.wav", -22),                                      # pre-shrunk
    (17.95, "tonalwhoosh.wav", -24),                                # stitched "natural" behind him
    (29.67, "tonalwhoosh.wav", -24),                                # the number
    (35.43, "riser.wav", -23, 1.5, 1.0), (36.433, "subdrop.wav", -20), (36.47, "whoosh1.wav", -19, 0, 1.3),  # into the brand
    (36.95, "shine.mp3", -23),                                      # wordmark
]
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
