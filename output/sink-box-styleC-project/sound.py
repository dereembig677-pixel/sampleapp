# sound.py VOICE.wav MUSIC.mp3 OUT.wav
# Original voice (high-pass 70 Hz, untouched otherwise) + Mixkit "21" (Arulo) aligned so its drop lands on the
# flash-1 cut (8.867 s), muffled pad ~25 dB under the voice before the drop, ~13 dB under after it,
# + synthesised SFX 18–24 dB under the voice, 0–7 frames before graphic entrances. Mix is normalised later.
import sys, subprocess, re, numpy as np, wave
from scipy import signal

VOICE, MUSIC, OUT = sys.argv[1:4]
SR = 48000; DUR = 717 / 30; N = int(round(DUR * SR))
CUT1 = 266 / 30
MUSIC_OFFSET = 14.218 - CUT1          # the track's drop (14.218 s) -> edit 8.867 s

def load(p, ss=0.0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{ss:.4f}', '-i', p] + (['-t', f'{t:.4f}'] if t else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    out = np.zeros((N, 2), np.float32); out[:min(N, len(x))] = x[:N]; return out
def write(p, x):
    y = np.clip(x, -1, 1); y = (y * 32767).astype('<i2')
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
def lufs(x):
    write('/tmp/_m.wav', x)
    r = subprocess.run(['ffmpeg', '-nostats', '-i', '/tmp/_m.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
db = lambda d: 10 ** (d / 20)
def sec(a, b): return slice(int(a * SR), int(b * SR))

# ---------- voice ----------
v = load(VOICE)
sos = signal.butter(2, 70, 'highpass', fs=SR, output='sos'); v = signal.sosfilt(sos, v, axis=0).astype(np.float32)
Lv = lufs(v)

# ---------- music ----------
m = load(MUSIC, ss=MUSIC_OFFSET, t=DUR + 0.1)
lp = signal.sosfilt(signal.butter(4, 1400, 'lowpass', fs=SR, output='sos'), m, axis=0).astype(np.float32)
t = np.arange(N) / SR
open_f = np.clip((t - (CUT1 - 0.95)) / 0.95, 0, 1) ** 2          # filter opens over the last 0.95 s of the build
pre = lp * (1 - open_f[:, None]) + m * open_f[:, None]
Lpre = lufs(pre[sec(0.5, CUT1 - 1.0)]); Lpost = lufs(m[sec(CUT1, DUR)])
g_pre = db((Lv - 25) - Lpre); g_post = db((Lv - 13) - Lpost)
gain = np.where(t < CUT1, g_pre, g_post).astype(np.float32)
ramp = (t >= CUT1 - 0.95) & (t < CUT1)                              # level rises with the build into the drop
gain[ramp] = g_pre * (g_post / g_pre) ** (((t[ramp] - (CUT1 - 0.95)) / 0.95) ** 2 * 0.6)
fade = np.clip((DUR - t) / 0.35, 0, 1)
music = np.where(t[:, None] < CUT1, pre, m) * (gain * fade)[:, None]

# ---------- SFX (synthesised) ----------
rng = np.random.default_rng(7)
def env(n, a, d): e = np.ones(n); na = int(a * SR); e[:na] = np.linspace(0, 1, na) ** 2; e *= np.exp(-np.maximum(0, np.arange(n) - na) / (d * SR)); return e
def whoosh(dur=0.42, f0=500, f1=3800, peak=0.7):
    n = int(dur * SR); x = rng.standard_normal(n)
    out = np.zeros(n); fc = np.geomspace(f0, f1, 8); seg = n // 8
    for i in range(8):     # band-pass sweep in chunks with overlap
        b = signal.butter(2, [fc[i] * 0.6, min(fc[i] * 1.6, SR / 2 - 100)], 'bandpass', fs=SR, output='sos')
        y = signal.sosfilt(b, x); w = np.zeros(n); a0 = max(0, i * seg - seg // 2); a1 = min(n, (i + 1) * seg + seg // 2)
        w[a0:a1] = np.hanning(a1 - a0); out += y * w
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.5 * np.linspace(0.6, 1, n) ** 2
    return out * e / (np.abs(out * e).max() + 1e-9) * peak
def pop(f0=900, f1=300, dur=0.09, peak=0.6):
    n = int(dur * SR); ph = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR
    return np.sin(ph) * env(n, 0.002, dur / 4) * peak
def boom(f0=95, f1=38, dur=0.9, peak=0.9):
    n = int(dur * SR); ph = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR
    x = np.sin(ph) * env(n, 0.004, dur / 3.5); nz = signal.sosfilt(signal.butter(2, 180, 'lowpass', fs=SR, output='sos'), rng.standard_normal(n)) * env(n, 0.002, 0.05) * 0.5
    y = x + nz; return y / np.abs(y).max() * peak
def tick(peak=0.35):
    n = int(0.025 * SR); x = signal.sosfilt(signal.butter(2, [2500, 7000], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n)) * env(n, 0.0005, 0.006)
    return x / np.abs(x).max() * peak
def shimmer(peak=0.4):
    n = int(0.7 * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for k, (fq, d) in enumerate([(1568, 0), (2093, 0.05), (2637, 0.1), (3136, 0.15)]):
        s = int(d * SR); x[s:] += np.sin(2 * np.pi * fq * tt[:n - s]) * env(n - s, 0.003, 0.18)
    return x / np.abs(x).max() * peak
def thud(peak=0.6):
    y = boom(140, 60, 0.25, 1.0); n = min(len(y), int(0.025 * SR)); y[:n] += tick(0.5)[:n]
    return y / np.abs(y).max() * peak
def riser(dur=1.3, peak=0.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    nz = rng.standard_normal(n); out = np.zeros(n); seg = n // 10
    fc = np.geomspace(400, 6000, 10)
    for i in range(10):
        b = signal.butter(2, [fc[i] * 0.7, min(fc[i] * 1.5, SR / 2 - 100)], 'bandpass', fs=SR, output='sos')
        y = signal.sosfilt(b, nz); w = np.zeros(n); a0 = max(0, i * seg - seg // 2); a1 = min(n, (i + 1) * seg + seg // 2); w[a0:a1] = np.hanning(a1 - a0); out += y * w
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(180, 720, n)) / SR) * 0.25
    y = (out / np.abs(out).max() + tone) * (tt / dur) ** 2.2
    return y / np.abs(y).max() * peak

fx = np.zeros(N)
def put(x, at, gdb):
    i = int(at * SR); j = min(N, i + len(x)); fx[i:j] += x[:j - i] * db(gdb)
F = lambda fr: fr / 30
EV = [
    (whoosh(0.30, 900, 5000), F(1), -8),                # pill opens
    (whoosh(0.40), F(44) - 0.30, -4), (pop(), F(45), -10),     # «خط‌وخش» pops (f44–55)
    (shimmer(), F(62), -10),                            # 3D sink box fades in
    (whoosh(0.42, 400, 3000), F(99) - 0.28, -3),        # «به‌جاش» behind the subject
    (tick(), F(147), -6), (tick(), F(149), -7), (tick(), F(151), -8),   # «ضدِ» typed
    (riser(1.3), CUT1 - 1.3, -6),                        # into flash 1
    (boom(80, 40, 0.6), CUT1 - 0.52, -6), (boom(80, 40, 0.6), CUT1 - 0.23, -4), (boom(70, 32, 1.2, 1.0), CUT1, -2),
    (thud(), F(296), -9), (thud(), F(299.5), -10), (thud(), F(303), -9),   # «۳۰۴» digits land
    (pop(1200, 500, 0.07), F(343), -8), (tick(), F(347), -8), (tick(), F(350), -8), (tick(), F(353), -8),  # label bar
    (whoosh(0.45, 500, 6000), F(423) - 0.30, -3),        # flash 2
    (whoosh(0.35), F(440) - 0.2, -7), (thud(0.5), F(444), -12), (thud(0.5), F(464), -11),   # «گوشه‌گرد»
    (shimmer(0.5), F(506), -9), (pop(1500, 700, 0.06), F(506), -10),        # magnifier
    (whoosh(0.30, 700, 6000), F(577) - 0.22, -4),        # flash 3
    (whoosh(0.40, 400, 3000), F(650) - 0.25, -4),        # «ولی اینجا»
    (whoosh(0.32, 600, 4500), F(685) - 0.25, -6), (boom(110, 45, 0.5, 0.8), F(689), -7),   # «۰٪» lands
]
for x, at, gdb in EV: put(x, at, gdb)
fx = np.stack([fx, fx], 1).astype(np.float32)
Lfx_target = Lv - 21
Lfx = lufs(fx); fx *= db(Lfx_target - Lfx)
mix = v + music + fx
write(OUT, mix)
print(f'voice {Lv:.1f} LUFS | music pre {Lpre:.1f}->{Lpre + 20*np.log10(g_pre):.1f}, post {Lpost:.1f}->{Lpost + 20*np.log10(g_post):.1f} | sfx {Lfx:.1f}->{Lfx_target:.1f} | mix peak {np.abs(mix).max():.2f}')
