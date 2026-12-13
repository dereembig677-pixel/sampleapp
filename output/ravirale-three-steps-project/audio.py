# Sound pass: cleaned voice + ducked Mixkit music bed + sparse Mixkit SFX on real visual events.
# usage: python3 audio.py <raw.mp4> <ghost-editor library dir> <out.wav>
import sys, subprocess, numpy as np, wave
raw, lib, out = sys.argv[1], sys.argv[2], sys.argv[3]
SR, DUR = 48000, 307 / 30
n = int(DUR * SR)

def load(path, extra_af=None, start=0.0):
    af = ['-af', extra_af] if extra_af else []
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, *af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()

def db(x): return 10 ** (x / 20)

voice = load(raw, 'highpass=f=75,lowpass=f=15000,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.8')
voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]

sfx = np.zeros(n)
def place(name, t0, gain_db, max_len=None):
    s = load(f'{lib}/sfx/{name}.wav')
    if max_len: L = int(max_len * SR); s = s[:L] * np.clip((L - np.arange(min(L, len(s)))) / (0.08 * SR), 0, 1)
    s = s / (np.abs(s).max() + 1e-9) * db(gain_db)
    i0 = int(t0 * SR); m = max(0, min(len(s), n - i0)); sfx[i0:i0 + m] += s[:m]

place('whoosh-2', 0.22, -20)                 # camera eases in, card rises
place('whoosh-cine', 2.82, -17)              # whip-pan
place('cinematic-film-flash', 5.64, -21, 0.8)  # light leak
for tt in (0.55, 1.62, 3.02): place('pop-2', tt, -22)     # number badges
place('pop-3', 3.78, -23)                                 # handle pill
for tt in (6.44, 6.60, 6.80): place('pop-2', tt, -22)     # recap pills
place('cinematic-deep-boom', 7.90, -17, 1.6)              # «ویرال»

music = load(f'{lib}/music/digital-clouds.mp3', start=8.0)
music = np.pad(music, (0, max(0, n - len(music))))[:n]
t = np.arange(n) / SR
music *= np.clip(t / 0.5, 0, 1) * np.clip((DUR - t) / 0.7, 0, 1)
venv = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode='same')
duck = 1 - 0.55 * np.clip(venv / (np.percentile(venv, 90) * 0.6), 0, 1)
music = music / (np.sqrt(np.mean(music ** 2)) + 1e-9) * np.sqrt(np.mean(voice ** 2)) * db(-17) * duck

mix = np.clip(voice + music + sfx, -1, 1).astype(np.float32)
tmp = out + '.tmp.wav'
with wave.open(tmp, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
# two-pass-ish: measure, then linear gain to -14 LUFS with a true-peak safety limiter
m = subprocess.run(['ffmpeg', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float([l for l in m.splitlines() if l.strip().startswith('I:')][-1].split()[1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:level=false',
                '-ar', str(SR), '-ac', '2', out], check=True)
print('input I', I)
