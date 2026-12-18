"""v5 finishing pass: adds a few reaction memes and purposeful SFX on top of the v3 master.

usage: python finish4.py <v3_master.mp4> <mix3.wav> <memes_dir> <sfx_dir> <out.mp4>
Nothing in v3 is changed: same cuts, captions, dialogue, music. Only overlays + added SFX.
"""
import os, sys, json, subprocess, numpy as np, cv2

MASTER, MIX, MEMES, SFXD, OUT = sys.argv[1:6]
SR, FPS, W, H = 48000, 30, 1920, 1080
CFG = json.load(open(os.environ.get('CFG', 'finish4.json')))

# ---------------- audio ----------------
def load(path, ch=2):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, ch).copy()

mix = load(MIX)
for s in CFG['sfx']:
    af = s.get('af')
    path = f"{SFXD}/{s['file']}"
    if af:  # optional per-cue filter (e.g. high-pass so it does not mask a word)
        a = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                           capture_output=True, check=True).stdout
        x = np.frombuffer(a, np.float32).reshape(-1, 2).copy()
    else:
        x = load(path)
    if s.get('trim'):
        n = int(s['trim'] * SR); x = x[:n]
        fo = int(s.get('fade', 0.1) * SR); x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    env = np.abs(x).max(1)
    # sync the audible transient (first sample within -20 dB of peak), not the file start
    onset = int(np.argmax(env > env.max() * 0.1)) if s.get('sync', 'onset') == 'onset' else int(np.argmax(env))
    x = x / env.max() * 10 ** (s['peak'] / 20)
    st = int(s['t'] * SR) - onset
    e = min(len(mix), st + len(x)); mix[st:e] += x[:e - st]
    print(f"sfx {s['file'][:40]:40s} transient @ {s['t']:.2f}s  peak {s['peak']} dBFS")

pk = np.abs(mix).max(); print('sample peak dBFS', 20 * np.log10(pk))
wav = OUT + '.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-af', 'alimiter=limit=0.89:attack=1:release=50:level=false', '-c:a', 'pcm_s16le', wav],
               input=mix.astype(np.float32).tobytes(), check=True)

import os
if os.environ.get('AUDIO_ONLY'): sys.exit(0)
# ---------------- video ----------------
memes = []
for m in CFG['memes']:
    cap = cv2.VideoCapture(f"{MEMES}/{m['file']}"); cap.set(cv2.CAP_PROP_POS_MSEC, m['in'] * 1000)
    n = int(round(m['dur'] * FPS)); sp = m.get('speed', 1.0); src = []
    while len(src) < int(n * sp) + 2:
        ok, fr = cap.read()
        if not ok: break
        src.append(cv2.resize(fr, (W, H), interpolation=cv2.INTER_LANCZOS4))
    frames = [src[min(int(k * sp), len(src) - 1)] for k in range(n)]  # speed < 1 = gentle slow-mo
    f0 = int(round(m['t'] * FPS)); memes.append((f0, frames))
    print(f"meme {m['file']} frames {f0}-{f0 + len(frames)} ({len(frames) / FPS:.2f}s)")

def punch(img, k):  # quick 5-frame settle-in: 1.07 -> 1.0, expo ease-out
    if k >= 5: return img
    s = 1 + 0.07 * (1 - k / 5) ** 3
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT],
                       stdin=subprocess.PIPE)
cap = cv2.VideoCapture(MASTER); f = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    for f0, frames in memes:
        if f0 <= f < f0 + len(frames): fr = punch(frames[f - f0], f - f0)
    enc.stdin.write(fr.tobytes()); f += 1
enc.stdin.close(); enc.wait()
print('frames', f, 'done')
