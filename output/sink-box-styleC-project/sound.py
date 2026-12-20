# sound.py VOICE.wav MUSIC.mp3 OUT.wav
# Original voice (high-pass 70 Hz, untouched otherwise) + Mixkit "21" (Arulo) aligned so its drop lands on the
# flash-1 cut (8.867 s), muffled pad ~25 dB under the voice before the drop, ~13 dB under after it,
# No sound effects. Mix is normalised later.
import sys, subprocess, re, numpy as np, wave
from scipy import signal

VOICE, MUSIC, OUT = sys.argv[1:4]
import os
SR = 48000; NFR = int(os.environ.get('NFRAMES', 904)); DUR = NFR / 30; N = int(round(DUR * SR))   # 717 main + 169 CTA + 18 hold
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
fade = np.clip((DUR - t) / 0.5, 0, 1)
music = np.where(t[:, None] < CUT1, pre, m) * (gain * fade)[:, None]

# no sound effects: voice + music only (user request)
mix = v + music
write(OUT, mix)
print(f'voice {Lv:.1f} LUFS | music pre {Lpre:.1f}->{Lpre + 20*np.log10(g_pre):.1f}, post {Lpost:.1f}->{Lpost + 20*np.log10(g_post):.1f} | mix peak {np.abs(mix).max():.2f}')
