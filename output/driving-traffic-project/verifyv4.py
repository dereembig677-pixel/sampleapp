"""Verify the exported V4 against the V3 master and the render stems.

usage: python verifyv4.py <master.mp4> <export.mp4> <stem_dir> <voice_key.npy>
"""
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt

MASTER, EXP, STEMS, KEY = sys.argv[1:5]
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finalv4.json')))
SR = 48000

def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,duration,bit_rate:format=duration,size',
                        '-of', 'json', p], capture_output=True, text=True).stdout
    return json.loads(o)
for p in (MASTER, EXP):
    j = probe(p)
    print(os.path.basename(p), 'format', j['format']['duration'], 's', round(int(j['format']['size']) / 1e6, 1), 'MB')
    for s in j['streams']:
        print('   ', s['codec_type'], s['codec_name'], s.get('width', ''), s.get('height', ''), s.get('r_frame_rate', ''), s['duration'])

# ---------- picture: frame-by-frame difference vs master ----------
def frames(p):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(640 * 360)
        if len(b) < 640 * 360: break
        yield np.frombuffer(b, np.uint8).reshape(360, 640).astype(np.int16)
me = CFG['meme']; x, y, w, h = me['x'], me['y'], me['w'], me['h']
full, roi, outside = [], [], []
nm = ne = 0
for i, (a, b) in enumerate(zip(frames(MASTER), frames(EXP)) if not os.environ.get('SKIP_PIC') else []):
    d = np.abs(a - b)
    full.append(d.mean()); roi.append(d[y:y + h, x:x + w].mean())
    m = d.copy(); m[y:y + h, x:x + w] = 0; outside.append(m.mean())
nf = len(full)
if nf:
    full, roi, outside = map(np.array, (full, roi, outside))
    mf = range(me['start_frame'], me['start_frame'] + me['frames'])
    print('\nframes compared', nf, '| meme frames', mf.start, '-', mf.stop - 1,
          '(%.3f-%.3f s)' % (mf.start / 30, mf.stop / 30))
    print('  meme box mean diff on meme frames: min %.1f max %.1f' % (roi[list(mf)].min(), roi[list(mf)].max()))
    others = np.setdiff1d(np.arange(nf), list(mf))
    print('  meme box diff on all other frames: max %.2f' % roi[others].max())
    print('  rest of picture (outside box) diff, all frames: mean %.2f max %.2f (re-encode only)' % (outside.mean(), outside.max()))
    print('  frames with any region diff > 8:', [int(i) for i in np.where(roi > 8)[0]])

# ---------- audio ----------
def load(p):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    return a.reshape(-1, 2).astype(np.float64)
ex = load(EXP)
orig = np.load(os.path.join(STEMS, 'stem_orig.npy')).astype(np.float64)
mus = np.load(os.path.join(STEMS, 'stem_music.npy')).astype(np.float64)
sfx = np.load(os.path.join(STEMS, 'stem_sfx.npy')).astype(np.float64)
key = np.load(KEY).astype(np.float64).reshape(-1)
N = min(len(ex), len(orig))
print('\naudio samples export %d (%.4f s) vs source %d (%.4f s)' % (len(ex), len(ex) / SR, len(orig), len(orig) / SR))
# lag check
a = ex[100 * SR:104 * SR, 0]; b = orig[100 * SR - 960:104 * SR + 960, 0]
lag = int(np.correlate(b, a, 'valid').argmax() - 960)
print('lag export vs source (samples):', lag)
if lag > 0: ex = np.pad(ex, ((lag, 0), (0, 0)))[:N]
elif lag < 0: ex = ex[-lag:]
N = min(len(ex), len(orig)); ex, orig, mus, sfx = ex[:N], orig[:N], mus[:N], sfx[:N]
# overall gain (loudness trim) between export and stems
g = (ex[:, 0] * (orig + mus + sfx)[:, 0]).sum() / ((orig + mus + sfx)[:, 0] ** 2).sum()
print('export/stem-sum gain %.3f dB' % (20 * np.log10(g)))
res_sfx = ex - g * (orig + mus)          # what is left: added SFX + codec noise
res_mus = ex - g * (orig + sfx)          # added music + codec noise
def r(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
sos = butter(4, [1000, 5000], 'bandpass', fs=SR, output='sos')

print('\nSFX presence in the exported file (residual = export - original - music):')
print('  t        file                                   win s   residual  control  above-floor | sfx vs original in the same window: 1-5 kHz / broadband')
SP = json.load(open(os.path.join(STEMS, 'sfx_spans.json')))
for c, sp in zip(CFG['sfx'], SP):
    i0, i1 = int(round(sp['s0'] * SR)), int(round(sp['s1'] * SR)); L = i1 - i0
    rw = r(res_sfx[i0:i1])
    ctrl = [r(res_sfx[j:j + L]) for j in (i0 - 3 * L - int(0.15 * SR), i1 + 2 * L + int(0.15 * SR)) if j > 0 and j + L < N]
    ctrl_db = max(ctrl)
    p0 = max(0, i0 - SR)
    band_s = sosfiltfilt(sos, sfx[p0:i1 + SR, 0])[i0 - p0:i0 - p0 + L]
    band_o = sosfiltfilt(sos, orig[p0:i1 + SR, 0])[i0 - p0:i0 - p0 + L]
    print('  %-8.3f %-38s %5.3f  %7.1f  %7.1f  %+6.1f dB   | band %+5.1f dB  broadband %+5.1f dB (sfx %.1f, orig %.1f)' % (
        c['t'], os.path.basename(c['file'])[:38], L / SR, rw, ctrl_db, rw - ctrl_db, r(band_s) - r(band_o),
        r(sfx[i0:i1]) - r(orig[i0:i1]), r(sfx[i0:i1]), r(orig[i0:i1])))

print('\nMusic presence (residual = export - original - sfx):')
B = int(0.05 * SR)
for m in CFG['music']:
    i0, i1 = int((m['at'] + 0.3) * SR), int((m['out'] - 0.4) * SR)
    inside = r(res_mus[i0:i1]); after = r(res_mus[i1 + int(0.8 * SR):i1 + int(0.8 * SR) + min(i1 - i0, 5 * SR)]) if m['out'] < 632 else float('nan')
    k = key[i0:i1]; n = (i1 - i0) // B
    kb = 20 * np.log10(np.sqrt((k[:n * B].reshape(n, B) ** 2).mean(1)) + 1e-9) > -32
    ob = np.sqrt((orig[i0:i0 + n * B] ** 2).mean(1).reshape(n, B).mean(1))
    mb = np.sqrt((mus[i0:i0 + n * B] ** 2).mean(1).reshape(n, B).mean(1))
    sp = 20 * np.log10(np.sqrt((ob[kb] ** 2).mean())); mv = 20 * np.log10(np.sqrt((mb[kb] ** 2).mean()))
    mg = 20 * np.log10(np.sqrt((mb[~kb] ** 2).mean())) if (~kb).any() else float('nan')
    print('  %s %.2f-%.2f  residual %.1f dBFS (after its end %.1f) | speech %.1f, music under speech %.1f (%.1f dB below)' % (
        m['id'], m['at'], m['out'], inside, after, sp, mv, sp - mv) + ('' if np.isnan(mg) else ', in pauses %.1f (%.1f below)' % (mg, sp - mg)))

# original audio untouched outside cue windows? correlation of export with original in a no-cue region
for a0, a1 in [(80, 150), (250, 380), (450, 540)]:
    i0, i1 = a0 * SR, a1 * SR
    print('  no-cue region %d-%d s: export - original residual %.1f dBFS vs original %.1f dBFS' % (a0, a1, r(ex[i0:i1] - g * orig[i0:i1]), r(orig[i0:i1])))

e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', EXP, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                   stderr=subprocess.PIPE, text=True).stderr
summ = e.split('Summary:')[1]
print('\nloudness (decoded export):', ' '.join(summ.split()))
