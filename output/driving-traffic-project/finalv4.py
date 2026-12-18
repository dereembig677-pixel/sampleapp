"""Cue-sheet sound pass on the V3 picture master -> Driving-Traffic-V4-Final-Sound-Pass.mp4

usage: python finalv4.py <master.mp4> <asset_pack_dir> <voice_key.npy> <workdir> <out.mp4>

Picture and original audio come only from the master (never modified on disk).
Layers: original (gently peak-repaired) + music stem (ducked on speech) + SFX stem.
voice_key.npy = mono speech-only stem of V3 (48 kHz), used only as the ducking key.
"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d

MASTER, PACK, KEY, WD, OUT = sys.argv[1:6]
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finalv4.json')))
SR = 48000
os.makedirs(WD, exist_ok=True)

def load(path, ch=2, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if af: cmd += ['-af', af]
    cmd += ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout, np.float32)
    return a.reshape(-1, ch).astype(np.float64)

def db(x): return 20 * np.log10(max(x, 1e-12))

def true_peak(x):
    return np.abs(resample_poly(x, 4, 1, axis=0)).max()

def tp_limit(x, ceil_db, win_ms=5.0, iters=4):
    """Lookahead gain-envelope limiter on the 4x oversampled peak. Untouched wherever already below ceiling."""
    c = 10 ** (ceil_db / 20)
    x = x.copy(); log = []
    for _ in range(iters):
        env = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
        if env.max() <= c: break
        g = np.minimum(1.0, c / np.maximum(env, 1e-12))
        w = int(win_ms * 1e-3 * SR * 4) | 1
        g = minimum_filter1d(g, 2 * w)
        g = uniform_filter1d(g, w)
        g = g[:len(g) // 4 * 4].reshape(-1, 4).min(1)
        g = np.pad(g, (0, len(x) - len(g)), constant_values=1.0)
        idx = np.where(g < 0.999)[0]
        if len(idx): log.append((round(idx[0] / SR, 3), round(idx[-1] / SR, 3), round(db(g.min()), 2), len(idx)))
        x *= g[:, None]
    return x, log

# ---------------- original audio ----------------
orig = load(MASTER)
N = len(orig)
print('master audio', N / SR, 's  true peak', round(db(true_peak(orig)), 2), 'dBTP')
# list the over-ceiling regions before repair
env = np.abs(resample_poly(orig, 4, 1, axis=0)).max(1)
over = np.where(env > 10 ** (CFG['source_peak_ceiling_dbtp'] / 20))[0] / (4 * SR)
if len(over):
    groups = np.split(over, np.where(np.diff(over) > 0.05)[0] + 1)
    print('source peaks over ceiling:', [(round(g[0], 3), round(db(env[int(g[0]*4*SR):int(g[-1]*4*SR)+1].max()), 1)) for g in groups])
orig_fix, log = tp_limit(orig, CFG['source_peak_ceiling_dbtp'])
changed = np.abs(orig_fix - orig).max(1) > 1e-6
print('source repair: samples touched', int(changed.sum()), '(', round(changed.sum() / SR * 1000, 1), 'ms )  min gain', min([l[2] for l in log] or [0]), 'dB')

# ---------------- speech key ----------------
key = np.load(KEY).astype(np.float64).reshape(-1)[:N]
key = np.pad(key, (0, N - len(key)))
B = int(0.02 * SR)
nb = N // B
krms = np.sqrt((key[:nb * B].reshape(nb, B) ** 2).mean(1) + 1e-12)
voiced = 20 * np.log10(krms) > -32
voiced = np.convolve(voiced.astype(float), np.ones(5), 'same') > 0          # +-40 ms hangover
orms = np.sqrt((orig_fix[:nb * B] ** 2).mean(1).reshape(nb, B).mean(1) + 1e-12)

def duck_curve(t0, t1, duck_db):
    """per-sample gain (linear), 0 dB in gaps, -duck_db on voiced blocks; attack 40 ms, release 300 ms."""
    b0, b1 = int(t0 * SR) // B, int(t1 * SR) // B + 1
    tgt = np.where(voiced[b0:b1], -duck_db, 0.0)
    out = np.empty_like(tgt); cur = tgt[0]
    a_att = 1 - np.exp(-0.02 / 0.04); a_rel = 1 - np.exp(-0.02 / 0.30)
    for i, v in enumerate(tgt):
        cur += (v - cur) * (a_att if v < cur else a_rel); out[i] = cur
    g = np.repeat(10 ** (out / 20), B)
    return g, b0 * B

# ---------------- music stem ----------------
music = np.zeros((N, 2))
music_report = []
for m in CFG['music']:
    a = load(os.path.join(PACK, m['file']))
    a = a[int(m['src_in'] * SR):]
    s0 = int(round(m['at'] * SR)); s1 = min(int(round(m['out'] * SR)), N, s0 + len(a))
    seg = a[:s1 - s0].copy()
    # level: speech reference = master RMS on voiced blocks inside the window
    b0, b1 = s0 // B, s1 // B
    sp = orms[b0:b1][voiced[b0:b1]]
    sp_db = db(np.sqrt((sp ** 2).mean())) if len(sp) else -20.0
    mr = np.sqrt((seg ** 2).mean(1)); mr_db = db(np.sqrt((mr[mr > 1e-4] ** 2).mean()))
    gain = 10 ** ((sp_db - m['below_speech_db'] - mr_db) / 20)
    seg *= gain
    g, gs = duck_curve(m['at'], m['out'], m['duck_db'])
    gg = np.ones(len(seg)); off = gs - s0
    lo = max(0, off); gg[lo:lo + len(g) - max(0, -off)] = g[max(0, -off):max(0, -off) + len(gg) - lo]
    seg *= gg[:, None]
    fi = int(m['fade_in'] * SR); fo = int(m['fade_out'] * SR)
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]
    seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    music[s0:s1] += seg
    music_report.append((m['id'], m['at'], round(s1 / SR, 3), round(sp_db, 1), round(db(gain), 1)))
print('music (id, start, end, speech ref dBFS, gain dB):', music_report)

# ---------------- SFX stem ----------------
sfx = np.zeros((N, 2))
sfx_report = []
for c in CFG['sfx']:
    a = load(os.path.join(PACK, c['file']), 1, c.get('af'))[:, 0]
    if 'src_from' in c: base = int(c['src_from'] * SR)
    else: base = 0
    k = int(0.01 * SR)
    if c['align'] == 'onset':
        ap = int(np.argmax(np.abs(a) > 0.05 * np.abs(a).max()))
    elif c['align'] == 'crest':
        r = np.sqrt(np.convolve(a ** 2, np.ones(k) / k, 'same')); ap = int(r.argmax())
    else:
        ap = 0
    if base:
        a = a[base:]; ap -= base
    else:
        # drop leading silence before the onset (keeps 2 ms) so 'at' stays the alignment point
        cut = max(0, ap - int(0.002 * SR)) if c['align'] == 'onset' else 0
        a = a[cut:]; ap -= cut
    if 'trim' in c: a = a[:int(c['trim'] * SR)]
    if 'trim_after' in c: a = a[:ap + int(c['trim_after'] * SR)]
    a = a.copy()
    fo = int(c.get('fade', 0.01) * SR); fo = min(fo, len(a))
    a[-fo:] *= np.linspace(1, 0, fo)
    if 'fade_in' in c:
        fi = int(c['fade_in'] * SR); a[:fi] *= np.linspace(0, 1, fi)
    a *= 10 ** (c['peak'] / 20) / np.abs(a).max()
    s0 = int(round(c['t'] * SR)) - ap
    if s0 < 0: a = a[-s0:]; s0 = 0
    s1 = min(N, s0 + len(a))
    sfx[s0:s1] += a[:s1 - s0, None]
    sfx_report.append((c['t'], os.path.basename(c['file']), round(s0 / SR, 3), round(s1 / SR, 3), c['peak']))
for r in sfx_report: print('sfx', r)
json.dump([{'t': r[0], 'file': r[1], 's0': r[2], 's1': r[3], 'peak': r[4]} for r in sfx_report], open(os.path.join(WD, 'sfx_spans.json'), 'w'), indent=1)

np.save(os.path.join(WD, 'stem_orig.npy'), orig_fix.astype(np.float32))
np.save(os.path.join(WD, 'stem_music.npy'), music.astype(np.float32))
np.save(os.path.join(WD, 'stem_sfx.npy'), sfx.astype(np.float32))

# ---------------- sum, loudness guard, final true-peak limiter ----------------
mix = orig_fix + music + sfx
def lufs(x):
    p = os.path.join(WD, 'tmp_meas.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p],
                   input=x.astype(np.float32).tobytes(), check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       stderr=subprocess.PIPE, text=True).stderr
    I = float(e.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    return I
L = lufs(mix)
trim = min(0.0, CFG['loudness_max_lufs'] - L)
mix *= 10 ** (trim / 20)
print('mix loudness', L, 'LUFS -> trim', round(trim, 2), 'dB')
ceil = CFG['final_ceiling_dbtp']
mix, flog = tp_limit(mix, ceil)
print('final limiter regions', len(flog), 'tp', round(db(true_peak(mix)), 2))
# ---------------- AAC encode with decoded true-peak check ----------------
# AAC can overshoot on clipped source passages; measure the decoded file and pull down only those spots.
aac = os.path.join(WD, 'mix_final.m4a')
for it in range(8):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    '-c:a', 'aac', '-b:a', '192k', aac], input=mix.astype(np.float32).tobytes(), check=True)
    dec = load(aac)[:N]
    env = np.abs(resample_poly(dec, 4, 1, axis=0)).max(1)
    env = env[:len(env) // 4 * 4].reshape(-1, 4).max(1)
    lim = 10 ** (CFG['aac_tp_max_dbtp'] / 20)
    print('aac pass', it, 'decoded true peak', round(db(env.max()), 2), 'dBTP')
    if env.max() <= lim: break
    need = np.minimum(1.0, lim / np.maximum(env, 1e-12)) * 10 ** (-1.0 / 20)   # 1 dB margin: AAC overshoot varies between encodes
    need[env <= lim] = 1.0
    w = int(0.03 * SR) | 1
    g = uniform_filter1d(minimum_filter1d(need, 2 * w), w)
    g = np.pad(g, (0, N - len(g)), constant_values=1.0)
    bad = np.where(env > lim)[0]
    print('   pulling down', len(np.split(bad, np.where(np.diff(bad) > SR // 10)[0] + 1)), 'spot(s) at', sorted(set(round(b / SR, 1) for b in bad))[:10])
    mix *= g[:, None]
else:
    raise SystemExit('decoded AAC true peak still over the limit')
wav = os.path.join(WD, 'mix_final.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', wav],
               input=mix.astype(np.float32).tobytes(), check=True)
if os.environ.get('AUDIO_ONLY'): sys.exit(0)

# ---------------- meme overlay frames (RGBA PNGs) ----------------
me = CFG['meme']
ov = os.path.join(WD, 'ovl'); os.makedirs(ov, exist_ok=True)
for f in os.listdir(ov): os.remove(os.path.join(ov, f))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(me['src_in']), '-i', os.path.join(PACK, me['file']), '-frames:v', str(me['frames']),
                      '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
assert len(fr) == me['frames'], len(fr)
x0, y0, cw, ch = me['crop']; W, H, R = me['w'], me['h'], me['radius']
S = 4  # supersampled mask for smooth corners
mask = np.zeros((H * S, W * S), np.uint8)
cv2.rectangle(mask, (R * S, 0), ((W - R) * S - 1, H * S - 1), 255, -1)
cv2.rectangle(mask, (0, R * S), (W * S - 1, (H - R) * S - 1), 255, -1)
for cx, cy in [(R, R), (W - R, R), (R, H - R), (W - R, H - R)]:
    cv2.circle(mask, (cx * S, cy * S), R * S, 255, -1)
mask = cv2.resize(mask, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
inner = cv2.erode((mask > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
border = np.clip(mask - cv2.GaussianBlur(inner, (3, 3), 0), 0, 1)   # ~1.5 px light rim
for i, f in enumerate(fr):
    img = cv2.resize(f[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    img = img * (1 - border[..., None] * 0.85) + 245 * border[..., None] * 0.85
    a = mask.copy()
    if i == 0: a *= 0.55              # 1-frame soft entrance
    if i == len(fr) - 1: a *= 0.55    # 1-frame soft exit
    rgba = np.dstack([np.clip(img, 0, 255), a * 255]).astype(np.uint8)
    cv2.imwrite(os.path.join(ov, 'o%02d.png' % i), rgba)

# ---------------- encode ----------------
vid = os.environ.get('REUSE_VIDEO')   # an earlier export of this same script: copy its picture stream
if not vid:
    vid = os.path.join(WD, 'video_only.mp4')
    st = me['start_frame']
    fc = (f"[1:v]setpts=PTS-STARTPTS+{st}/(30*TB)[m];"
          f"[0:v][m]overlay=x={me['x']}:y={me['y']}:eof_action=pass:repeatlast=0:format=auto,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MASTER, '-framerate', '30', '-i', os.path.join(ov, 'o%02d.png'),
                    '-filter_complex', fc, '-map', '[v]', '-an',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-r', '30', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'smpte170m', '-color_primaries', 'bt470bg', '-color_trc', 'smpte170m', '-color_range', 'tv',
                    vid], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', aac, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                '-movflags', '+faststart', OUT], check=True)
print('wrote', OUT)
