#!/usr/bin/env python3
"""Analyse a reference video before copying its style. Run: python3 -I refscan.py ref.mp4 outdir
Writes  frames/NNNN.jpg (every frame) · overview.jpg (4 fps, time-stamped) · strip_NNNN.jpg (every frame around each cut) · mel.png · report.txt
Then look closer:   python3 -I refscan.py strip outdir 350 380 [x0 y0 x1 y1]      frame-by-frame crop of one event
Measure motion:     python3 -I refscan.py fit 25 "494,540,570,577,..."            one value per frame -> spring frequency / decay / overshoot"""
import sys, os, subprocess, glob
import numpy as np
def sh(*a): return subprocess.run(a, capture_output=True, text=True)
def sheet(out, files, idx, fps, cols, width, box=None):
    import cv2
    ims = []
    for i in idx:
        im = cv2.imread(files % i)
        if im is None: continue
        if box: im = im[box[1]:box[3], box[0]:box[2]]
        im = cv2.resize(im, (width, int(im.shape[0] * width / im.shape[1])), interpolation=cv2.INTER_AREA)
        for c, w in ((0, 0, 0), 4), ((0, 255, 255), 1): cv2.putText(im, f'{i} {i / fps:.2f}', (4, 18), 0, .5, c, w)
        ims.append(im)
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out, np.vstack([np.hstack(ims[k:k + cols]) for k in range(0, len(ims), cols)]), [1, 88])
def fit(fps, v):
    from scipy.optimize import curve_fit
    v = np.array(v, float); t = np.arange(len(v)) / fps; f = lambda t, A, d, w, p, c: A * np.exp(-d * t) * np.cos(2 * np.pi * w * t + p) + c; best = None
    for w0 in (1.5, 2.5, 4):
        for p0 in (0, 1.5, 3, 4.5):
            try: q, _ = curve_fit(f, t, v, [np.std(v) * 2, 3, w0, p0, v[-1]], maxfev=6000)
            except Exception: continue
            r = np.sqrt(np.mean((f(t, *q) - v) ** 2)); best = (q, r) if best is None or r < best[1] else best
    if best is None: return 'no fit'
    (A, d, w, p, c), r = best; dev = np.abs(v - c).max()
    if not (d > 0 and r < .12 * dev and d < .8 * 2 * np.pi * abs(w)):   # heavily damped = no visible overshoot = plain ease
        return f'NOT a spring (no real overshoot, or a poor fit, rms {r:.2f}): use an ease-out curve, {len(v)} values, {v[0]:g} -> {v[-1]:g}'
    return f'SPRING: {abs(w):.2f} Hz, decay {d:.2f}/s, settles at {c:.1f}, max deviation {dev:.1f} ({dev / abs(c) * 100 if c else 0:.0f} %), rms error {r:.2f}\n  value(t) = target + A*sin(2*pi*{abs(w):.2f}*t)*exp(-{d:.2f}*t)'
def scan(src, out):
    import cv2; from concurrent.futures import ThreadPoolExecutor
    os.makedirs(out + '/frames', exist_ok=True)
    p = sh('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate,codec_name:format=duration', '-of', 'default=nw=1', src).stdout
    kv = dict(l.split('=') for l in p.split()); a, b = map(int, kv['avg_frame_rate'].split('/')); fps = a / b; dur = float(kv['duration'])
    jobs = [('ffmpeg', '-v', 'error', '-y', '-i', src, '-start_number', '0', '-fps_mode', 'passthrough', '-q:v', '3', out + '/frames/%04d.jpg'),
            ('ffmpeg', '-hide_banner', '-nostats', '-i', src, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'),
            ('ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '44100', out + '/audio.wav')]
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(lambda j: sh(*j), jobs))
    F = out + '/frames/%04d.jpg'; n = len(glob.glob(out + '/frames/*.jpg')); cv2.setNumThreads(1)
    small = lambda i: cv2.resize(cv2.imread(F % i), (90, 160), interpolation=cv2.INTER_AREA).astype(np.float32)
    with ThreadPoolExecutor(4) as ex: sm = np.stack(list(ex.map(small, range(n))))
    d = np.abs(np.diff(sm, axis=0)).mean((1, 2, 3)); L = sm.mean((1, 2, 3)); base = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(len(d))])
    hits = [i + 1 for i in range(len(d)) if d[i] > 4.5 and d[i] > 2.2 * base[i] + 2]; cuts = []
    for h in hits:
        if not cuts or h - cuts[-1] > max(6, fps * .3): cuts.append(h)
    rep = [f'{os.path.basename(src)}  {kv["width"]}x{kv["height"]}  {fps:.3f} fps  {dur:.2f} s  {n} frames  {kv["codec_name"]}', 'loudness: ' + ' '.join(l.strip() for l in res[1].stderr.splitlines()[-14:] if l.strip().startswith(('I:', 'LRA:', 'Peak:'))),
           f'cuts / flashes / whips ({len(cuts)}; soft cuts and fast gestures can be missed or added: confirm in the strips), with frame brightness around them:']
    rep += [f'  {c / fps:6.2f} s  f{c}  luma ' + ' '.join(f'{L[k]:.0f}' for k in range(max(0, c - 2), min(n, c + 9))) for c in cuts]
    if os.path.exists(out + '/audio.wav'):
        import librosa, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from scipy.signal import find_peaks
        y, sr = librosa.load(out + '/audio.wav', sr=None); H = int(sr * .02); P = np.abs(librosa.stft(y, n_fft=2048, hop_length=H)) ** 2; fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
        for name, lo, hi in ('low booms 20-90 Hz', 20, 90), ('bright hits 9-16 kHz (SFX or speech s/sh: compare with the picture)', 9000, 16000):
            v = 10 * np.log10(P[(fr >= lo) & (fr < hi)].sum(0) + 1e-6); m = np.median(v); k, _ = find_peaks(v, height=m + (10 if lo < 100 else 20), prominence=8, distance=5); rep.append(f'{name}: ' + (' '.join(f'{i * .02:.2f}(+{v[i] - m:.0f})' for i in k) or 'none'))
        M = librosa.power_to_db(librosa.feature.melspectrogram(S=P, sr=sr, n_mels=96), ref=np.max); rows = int(np.ceil(dur / 12)); fg, ax = plt.subplots(rows, 1, figsize=(22, 3.6 * rows), squeeze=False)
        for r in range(rows):
            x0, x1 = r * 12, min(dur, r * 12 + 12); ax[r][0].imshow(M[:, int(x0 / .02):int(x1 / .02)], origin='lower', aspect='auto', extent=[x0, x1, 0, 96], vmin=-65, vmax=0, cmap='magma'); ax[r][0].set_xlim(x0, x0 + 12); [ax[r][0].axvline(c / fps, color='cyan', lw=.8) for c in cuts if x0 <= c / fps < x1]
        plt.tight_layout(); plt.savefig(out + '/mel.png', dpi=60)
    step = max(1, round(fps / 4)); T = [(f'{out}/overview.jpg', F, list(range(0, n, step))[:200], fps, 12, 170)] + [(f'{out}/strip_{c:04d}.jpg', F, range(max(0, c - 3), min(n, c + 21)), fps, 8, 240) for c in cuts[:30]]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a: sheet(*a), T))
    open(out + '/report.txt', 'w').write('\n'.join(rep) + '\n'); open(out + '/fps', 'w').write(str(fps)); print('\n'.join(rep))
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__)
    elif a[0] == 'fit': print(fit(float(a[1]), [float(x) for x in a[2].replace(' ', ',').split(',') if x]))
    elif a[0] == 'strip': o = a[1]; s, e = int(a[2]), int(a[3]); box = list(map(int, a[4:8])) or None; sheet(f'{o}/zoom_{s}_{e}.jpg', o + '/frames/%04d.jpg', range(s, e + 1), float(open(o + '/fps').read()), 8, 280, box); print(f'{o}/zoom_{s}_{e}.jpg')
    else: scan(a[0], a[1])
