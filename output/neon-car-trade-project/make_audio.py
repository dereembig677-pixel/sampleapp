"""Synthesised music bed (112 BPM, soft four-on-the-floor + pad) and sparse SFX for the reel.
usage: python3 make_audio.py out_dir duration"""
import numpy as np, scipy.io.wavfile as W, sys
out, D = sys.argv[1], float(sys.argv[2]); SR = 44100; N = int(D * SR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
def env(n, a, r): e = np.ones(n); ai = int(a * SR); e[:ai] = np.linspace(0, 1, ai); e *= np.exp(-np.arange(n) / (r * SR)); return e
def onepole(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y
# ---- music bed
bpm = 112; beat = 60 / bpm; bed = np.zeros(N)
k_len = int(.35 * SR); kt = np.arange(k_len) / SR
kick = np.sin(2 * np.pi * (48 * kt + 60 * (1 - np.exp(-kt * 30)) / 30)) * np.exp(-kt * 9)
for n in range(int(D / beat) + 1):
    s = int((0.15 + n * beat) * SR)
    if s + k_len < N: bed[s:s + k_len] += .55 * kick
    hs = int((0.15 + n * beat + beat / 2) * SR); hl = int(.05 * SR)
    if hs + hl < N: bed[hs:hs + hl] += .05 * rng.standard_normal(hl) * np.exp(-np.arange(hl) / (.012 * SR))
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7], [164.8, 196, 246.9]]  # Am F G Em
bar = beat * 4; pad = np.zeros(N)
for ci in range(int(D / bar) + 1):
    a, b = int(ci * bar * SR), min(N, int((ci + 1) * bar * SR))
    if a >= N: break
    tt = t[a:b]; seg = sum(np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt + .5) for f in chords[ci % 4])
    fade = np.minimum(1, np.minimum((tt - tt[0]) / .3, (tt[-1] - tt + 1e-3) / .3)); pad[a:b] += seg * fade
pad = onepole(pad, 1400) * .12
bed = bed + pad
fi, fo = int(.6 * SR), int(1.2 * SR); bed[:fi] *= np.linspace(0, 1, fi); bed[-fo:] *= np.linspace(1, 0, fo)
bed /= np.abs(bed).max(); W.write(f'{out}/bed.wav', SR, (bed * .9 * 32767).astype(np.int16))
# ---- SFX
sfx = np.zeros(N)
def put(x, at, g):
    s = int(at * SR); e = min(N, s + len(x)); sfx[s:e] += g * x[:e - s]
def impact():
    n = int(.9 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (70 * tt - 25 * tt * tt)) * np.exp(-tt * 5) + .25 * onepole(rng.standard_normal(n), 900) * np.exp(-tt * 14))
def whoosh(d, up=True):
    n = int(d * SR); tt = np.linspace(0, 1, n); nz = rng.standard_normal(n)
    e = np.sin(np.pi * tt) ** 2 if not up else tt ** 2 * (1 - tt) * 6.75
    return onepole(nz, 2500) * e
def click(): n = int(.08 * SR); tt = np.arange(n) / SR; return (rng.standard_normal(n) * np.exp(-tt * 120) + np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 60) * .5)
def shimmer(d): n = int(d * SR); tt = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * tt) for f in (2093, 2637, 3136)) * np.exp(-tt * 3) / 3
# put(impact(), 0.86, .9); put(impact(), 9.32, .8); put(impact(), 17.66, .7)
# put(click(), 7.633, .5); put(click(), 10.767, .5)
# put(whoosh(.35, False), 16.46, .35); put(whoosh(.35, False), 16.96, .35)
# put(whoosh(.45), 18.40, .5); put(shimmer(.8), 18.83, .35)
# put(whoosh(.25, False), 21.70, .45)
# v3: retention pass - a soft pop for every sticker, ticks for the clock ring, dings for the example comments, end hit
def pop(f=900):
    n = int(.12 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f * tt + 600 * tt * (1 - tt * 4))) * np.exp(-tt * 40)
def tick(): n = int(.03 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 200)
def ding(f=1318.5):
    n = int(.6 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 7)
# for at in (0.36, 1.02, 1.86, 5.40, 5.60, 9.80, 13.00, 15.20, 15.86, 20.24, 20.74, 21.96): put(pop(), at, .28)
# for k in range(9): put(tick(), 9.30 + k * .125, .18)
# put(tick(), 12.92, .3); put(tick(), 13.05, .3)
# put(whoosh(.3, False), 6.30, .3); put(whoosh(.3, False), 11.40, .3); put(whoosh(.3, False), 12.22, .3)
# for k, at in enumerate((22.95, 23.25, 23.55)): put(ding(1318.5 * (1.122 ** k)), at, .22)
# put(impact(), 22.30, .35); put(shimmer(1.2), 22.30, .25)
sfx /= max(1e-6, np.abs(sfx).max()); W.write(f'{out}/sfx.wav', SR, (sfx * .9 * 32767).astype(np.int16))
print('ok')
