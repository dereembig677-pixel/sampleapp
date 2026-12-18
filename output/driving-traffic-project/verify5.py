"""Verify an exported MP4 against the v3 base: each meme visible, each SFX audible, dialogue not masked.

usage: python verify5.py <exported.mp4> <v3_base.mp4> <words.json> <sheet_out.jpg>
words.json: [[word, start, end], ...] for the dialogue around the additions (output time).
"""
import sys, json, subprocess, numpy as np, cv2

NEW, BASE, WORDS, SHEET = sys.argv[1:5]
CFG = json.load(open('finish5.json')); WS = json.load(open(WORDS)); SR = 48000


def pcm(f, t, d):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-t', f'{d:.3f}', '-i', f, '-ac', '1', '-ar', str(SR),
                        '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(a, np.float32)


def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def frame(f, t):
    c = cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = c.read(); return fr


print('== MEMES (picture difference exported vs base; >25 = a different image on screen)')
tiles = []
for m in CFG['memes']:
    row = []
    for k, t in enumerate([m['t'] - 0.15, m['t'] + 0.10, m['t'] + m['dur'] / 2, m['t'] + m['dur'] - 0.10, m['t'] + m['dur'] + 0.15]):
        a, b = frame(NEW, t), frame(BASE, t)
        d = float(np.abs(a.astype(int) - b.astype(int)).mean())
        tag = ['before', 'in', 'mid', 'out', 'after'][k]
        print(f"  {m['file']:28s} {tag:6s} t={t:7.2f}  diff={d:5.1f}  {'MEME VISIBLE' if d > 25 else 'original footage'}")
        im = cv2.resize(a, (384, 216)); cv2.putText(im, f'{t:.2f} {tag}', (6, 22), 0, 0.6, (0, 255, 255), 2); row.append(im)
    tiles.append(np.hstack(row))
cv2.imwrite(SHEET, np.vstack(tiles))

print('== SFX (added layer = exported minus base, time-aligned)')
for s in CFG['sfx']:
    t0 = s['t'] - 0.5; d = 1.6
    a, b = pcm(BASE, t0, d), pcm(NEW, t0, d); n = min(len(a), len(b)) - 400
    lag = min(range(0, 400, 2), key=lambda L: np.abs(b[L:L + n] - a[:n]).sum())
    add = b[lag:lag + n] - a[:n]
    env = np.array([db(add[i:i + 480]) for i in range(0, n - 480, 480)])  # 10 ms frames
    on = np.where(env > env.max() - 20)[0]
    st, en = t0 + on[0] / 100, t0 + (on[-1] + 1) / 100
    i0, i1 = int((st - t0) * SR), int((en - t0) * SR)
    lvl, prog = db(add[i0:i1]), db(a[i0:i1])
    # dialogue under the effect: words overlapping its active span
    words = [w for w in WS if w[1] < en and w[2] > st]
    mask = []
    for w, ws, we in words:
        j0, j1 = int((max(ws, st) - t0) * SR), int((min(we, en) - t0) * SR)
        if j1 - j0 > 240: mask.append((w, round(db(a[j0:j1]) - db(add[j0:j1]), 1)))
    print(f"  {s['file'].split('/')[-1][:34]:34s} active {st:7.2f}-{en:7.2f}  level {lvl:6.1f} dB  bed {prog:6.1f} dB  "
          f"(+{lvl - prog:4.1f} over bed)  words under it: {mask if mask else 'none'}")
