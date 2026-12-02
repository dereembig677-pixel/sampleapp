"""Audio mix: VO (cleaned) + ducked music + whoosh/hit SFX -> -14 LUFS. python3 mix.py v30|v15"""
import json, subprocess, sys, numpy as np
sys.path.insert(0, "ed"); from versions import VERSIONS
VER = sys.argv[1]; OUT = f"ed/{VER}"; SR = 48000; CFG = VERSIONS[VER]
vo = json.load(open(f"{OUT}/vo.json")); DUR = vo["dur"]
MFILE, MOFF = CFG["music"]; WHIPS = CFG.get("whips", []); HITS = CFG.get("hits", WHIPS)
END = DUR + 0.0
def rd(args):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error"] + args + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
n = int(END * SR)
# VO: highpass, gentle compression, de-ess-ish, normalise
v = rd(["-i", f"{OUT}/vo.wav", "-af", "highpass=f=85,lowpass=f=14000,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=4,"
        "equalizer=f=3200:t=q:w=1.2:g=2,equalizer=f=250:t=q:w=1:g=-2,alimiter=limit=0.89"])
v = np.pad(v, ((0, max(0, n - len(v))), (0, 0)))[:n]
m = rd(["-ss", str(MOFF), "-i", MFILE, "-t", str(END + 0.5)])
m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]
# ducking envelope from VO energy
env = np.sqrt(np.convolve((v[:, 0] ** 2), np.ones(int(0.05 * SR)) / (0.05 * SR), "same"))
duck = np.where(env > 0.02, 0.30, 0.55).astype(np.float32)
k = int(0.12 * SR); duck = np.convolve(duck, np.ones(k) / k, "same")
t = np.arange(n) / SR
fade = np.clip(t / 0.25, 0, 1) * np.clip((END - t) / 0.9, 0, 1)
m *= (duck * fade)[:, None]
# SFX
rng = np.random.default_rng(3); sfx = np.zeros_like(v)
for w in WHIPS:   # filtered-noise whoosh, 0.35 s, peaks at the cut
    L = int(0.45 * SR); s0 = int((w - 0.30) * SR); x = rng.normal(0, 1, L).astype(np.float32)
    env_w = np.sin(np.linspace(0, np.pi, L)) ** 2
    # sweeping one-pole lowpass
    y = np.zeros(L, np.float32); a = 0.0
    for i in range(L):
        c = 0.02 + 0.25 * env_w[i]; a += c * (x[i] - a); y[i] = a
    y *= env_w * 0.55
    e = min(n, s0 + L); sfx[s0:e] += np.stack([y[:e - s0], y[:e - s0]], 1)
for h in HITS:    # soft sub hit
    L = int(0.6 * SR); s0 = int(h * SR); tt = np.arange(L) / SR
    y = (np.sin(2 * np.pi * (55 * tt - 20 * tt ** 2)) * np.exp(-tt * 7) * 0.45).astype(np.float32)
    e = min(n, s0 + L); sfx[s0:e] += np.stack([y[:e - s0], y[:e - s0]], 1)
mix = v * 1.0 + m * 1.0 + sfx * 0.6
mix.astype(np.float32).tofile(f"{OUT}/mix.f32")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{OUT}/mix.f32",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=summary", f"{OUT}/mix.wav"])
print(subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f"{OUT}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"],
                     capture_output=True, text=True).stderr.split("Summary:")[-1])
