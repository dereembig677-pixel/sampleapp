"""Purposeful sound design mix. python3 ed/mix3.py <ver>
VO clean + music bed ducked & EQ'd out of the voice range + sparse Mixkit SFX on story moments -> -14 LUFS."""
import json, subprocess, sys, numpy as np
sys.path.insert(0, "ed"); from versions import VERSIONS
VER = sys.argv[1]; OUT = f"ed/{VER}"; SR = 48000; CFG = VERSIONS[VER]
X = "dl/sfx/"
# SFX library: file, alignment point inside the file (s) = its peak/onset, measured
LIB = {"woosh": (X + "1489.wav", 0.72), "woosh_fast": (X + "1490.wav", 0.73), "impact": (X + "1143.mp3", 0.63),
       "heart": (X + "498.wav", 0.06), "riser": (X + "645.wav", 1.94), "shutter": (X + "1438.wav", 0.04),
       "click": (X + "1113.wav", 0.01), "jet_by": (X + "1576.wav", 2.59), "glitch": (X + "2951.wav", 0.0),
       "airport": (X + "1567.wav", 0.0), "cabin": (X + "1574.wav", 0.0), "wind": (X + "2427.wav", 0.0),
       "crowd": (X + "364.wav", 0.0), "applause": (X + "485.wav", 0.0), "cheer": (X + "502.wav", 0.0)}
# cues: (kind, time, peak_dbfs) one-shots aligned to time; ("bed", kind, start, end, rms_dbfs, src_offset)
CUES = {
 "a_copied": [("impact", 1.04, -10), ("woosh", 4.80, -15), ("bed", "cabin", 4.70, 5.96, -34, 8),
              ("bed", "wind", 5.90, 6.96, -34, 6), ("impact", 10.82, -14),
              ("riser", 23.18, -17), ("impact", 23.18, -11)],
 "b_story":  [("heart", 0.68, -10), ("shutter", 9.64, -14), ("impact", 12.76, -14), ("click", 17.70, -15),
              ("jet_by", 19.40, -16), ("bed", "airport", 18.90, 20.10, -34, 3), ("bed", "cabin", 20.05, 21.80, -33, 9),
              ("bed", "applause", 25.60, 99, -29, 0.5)],
 "c_ai":     [("glitch", 0.00, -15), ("bed", "crowd", 6.30, 8.62, -35, 10), ("woosh", 12.64, -16),
              ("impact", 24.74, -14), ("bed", "cheer", 26.55, 99, -31, 5)],
 "d_trend":  [("impact", 2.54, -12), ("bed", "airport", 8.55, 10.68, -34, 3), ("bed", "cabin", 13.70, 16.30, -32, 9),
              ("bed", "wind", 16.25, 18.98, -33, 6), ("bed", "cabin", 18.95, 21.04, -34, 15), ("riser", 21.38, -18),
              ("heart", 24.68, -11)],
}
vo = json.load(open(f"{OUT}/vo.json")); END = vo["dur"]; n = int(END * SR)
def rd(args):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error"] + args + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def fit(y): return np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n]
db = lambda x: 10 ** (x / 20)

# VO: rumble cut, light denoise, de-ess, gentle compression, normalise to -16 LUFS
v = fit(rd(["-i", f"{OUT}/vo.wav", "-af", "highpass=f=80,afftdn=nr=8:nf=-42,deesser=i=0.35,"
            "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2,equalizer=f=220:t=q:w=1:g=-1.5,"
            "loudnorm=I=-16:TP=-3:LRA=7"]))
# music: tame lows/highs, carve a pocket for the voice, normalise to -20 LUFS
mf, moff = CFG["music"]
m = fit(rd(["-ss", str(moff), "-i", mf, "-t", str(END + 1), "-af",
            "highpass=f=40,lowpass=f=13000,equalizer=f=2500:t=q:w=1.2:g=-5,equalizer=f=1000:t=q:w=1:g=-2,loudnorm=I=-20:TP=-4"]))
env = np.sqrt(np.convolve(v[:, 0] ** 2, np.ones(int(0.04 * SR)) / (0.04 * SR), "same"))
duck = np.where(env > 0.015, db(-9), db(-3)).astype(np.float32)
k = int(0.25 * SR); duck = np.convolve(duck, np.ones(k) / k, "same")          # slow, smooth ducking
t = np.arange(n) / SR
m *= (duck * np.clip(t / 0.6, 0, 1) * np.clip((END - t) / 1.2, 0, 1))[:, None]

s = np.zeros_like(v)
for c in CUES[VER]:
    if c[0] == "bed":
        _, kind, a, b, lvl, off = c; f, _ = LIB[kind]; b = min(b, END)
        y = rd(["-ss", str(off), "-i", f, "-t", str(b - a + 0.1), "-af", "highpass=f=60"])[: int((b - a) * SR)]
        rms = np.sqrt(np.mean(y ** 2) + 1e-12); y *= db(lvl) / rms
        L = len(y); fade = np.minimum(1, np.minimum(np.arange(L) / (0.35 * SR), (L - np.arange(L)) / (0.45 * SR)))
        y *= fade[:, None]; i0 = int(a * SR); s[i0:i0 + L] += y[: n - i0]
    else:
        kind, at, pk = c; f, align = LIB[kind]
        y = rd(["-i", f, "-af", "highpass=f=35"]); y *= db(pk) / (np.abs(y).max() + 1e-9)
        i0 = int((at - align) * SR); a0 = max(0, -i0); i0 = max(0, i0)
        seg = y[a0:a0 + (n - i0)]; s[i0:i0 + len(seg)] += seg
mix = v + m + s
mix.astype(np.float32).tofile(f"{OUT}/mix3.f32")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{OUT}/mix3.f32",
                "-af", "alimiter=limit=0.84:attack=3:release=60,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), f"{OUT}/mix3.wav"])
# stems report: how loud are music and SFX relative to the voice
def lufs(y):
    y.astype(np.float32).tofile("/tmp/_st.f32")
    o = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "/tmp/_st.f32", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [l.split()[1] for l in o.splitlines() if l.strip().startswith("I:")][-1]
print(VER, "VO", lufs(v), "music", lufs(m), "sfx", lufs(s))
o = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f"{OUT}/mix3.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print([l.strip() for l in o.splitlines() if l.strip().startswith(("I:", "Peak:"))][-2:])
