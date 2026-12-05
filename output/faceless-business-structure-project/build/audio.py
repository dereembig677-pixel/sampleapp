import json, subprocess, os, re
WK = os.path.dirname(os.path.abspath(__file__)); A = f'{WK}/../assets'
meta = json.load(open(f'{WK}/edit_meta.json'))
TL = json.loads(re.sub(r'^window.TL=|;\s*$', '', open(f'{WK}/../project/timeline.js').read().strip()))
DUR = meta['dur']
# 1) narration (v4): pieces (cold open, part 1, part 2), pauses cut with tiny fades, sped up with atempo (pitch kept);
#    each piece is rendered on its own and placed sample-exactly with numpy
import numpy as np, wave
SPEED = meta.get('speed', 1.0); pieces = meta['pieces']
NV = int(DUR * 48000); vbuf = np.zeros((NV, 2), np.float32)
for k, P in enumerate(pieces):
    segs = []
    for i, (a_, b_) in enumerate(P['keep']):
        d = b_ - a_
        segs.append(f"[0:a]atrim={a_:.4f}:{b_:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0,d-0.012):.4f}:d=0.012[s{i}]")
    n = len(P['keep'])
    fg = f"[0:a]asplit={n}" + ''.join(f'[i{i}]' for i in range(n)) + ';' + ';'.join(x.replace('[0:a]', f'[i{i}]', 1) for i, x in enumerate(segs)) + ';' + ''.join(f'[s{i}]' for i in range(n)) + f"concat=n={n}:v=0:a=1,atempo={SPEED},aresample=48000,aformat=channel_layouts=stereo[o]"
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f"{WK}/../in/{P['file']}", '-filter_complex', fg, '-map', '[o]', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2); i0 = int(round(P['off'] * 48000)); i1 = min(NV, i0 + len(x))
    vbuf[i0:i1] += x[:i1 - i0]
with wave.open(f'{WK}/voice.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(vbuf, -1, 1) * 32767).astype('<i2').tobytes())
# 2) SFX cue list from scenes
SFX = {'whoosh': ('whoosh_air', -21), 'pop': ('pop_light', -23), 'ui': ('ui_select', -23), 'shutter': ('whoosh_air', -21), 'hit': ('whoosh_cine', -21),
       'impact': ('impact_trailer', -20), 'sparkle': ('sparkle', -21), 'notif': ('msg_pop', -23), 'tick': ('whoosh_air', -22), 'cash': ('confirm', -22), 'click': ('select', -19), 'riser': ('whoosh_air', -24)}
cues = []
for s in TL['scenes']:
    kind = s.get('sfx')
    if not kind: continue
    if s.get('riser'): cues.append((s['s'] + 0.25, 'riser'))
    if s.get('sfxAt') is not None:
        cues.append((s['sfxAt'], kind)); continue
    if s['type'] == 'ythome':
        cues.append((s['s'], 'whoosh')); cues.append((s['click'], 'click')); continue
    if s['type'] == 'phone':
        cues.append((s['s'], 'whoosh')); cues += [(x, 'whoosh') for x in s['swipes']]
    elif s['type'] == 'subscribe':
        cues.append((s['s'], 'pop')); cues.append((s['click'], 'click')); cues.append((s['click'] + 0.25, 'notif'))
    elif s['type'] == 'grid':
        cues.append((s['s'], 'whoosh')); cues.append((s['hlAt'], 'pop')); cues.append((s['click'], 'click'))
    elif s['type'] == 'compare':
        cues.append((s['s'], 'whoosh')); cues.append((s.get('leftAt', s['s'] + .9), 'pop'))
    elif s['type'] == 'counter':
        cues.append((s.get('at', s['s']), 'whoosh'))
    else:
        cues.append((s['s'], kind))
cues = sorted((round(t, 3), k) for t, k in cues if 0 <= t < DUR)
# thin out: no two cues closer than 0.12 s
th = []
for t, k in cues:
    if th and t - th[-1][0] < 0.45 and k != 'riser' and th[-1][1] != 'riser': continue
    th.append((t, k))
json.dump(th, open(f'{WK}/sfx_cues.json', 'w'))
print('sfx cues', len(th))
import numpy as np
def dec(path, af):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-af', af, '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
N = int(DUR * 48000); buf = np.zeros((N, 2), np.float32); cache = {}
for t, k in th:
    n, db = SFX[k]; lp = 3200 if k in ('pop', 'notif', 'ui', 'click', 'cash') else 6000
    key = (n, lp, db, k == 'riser')
    if key not in cache: cache[key] = dec(f'{A}/sfx/{n}.mp3', f'highpass=f=120,lowpass=f={lp},afade=t=in:d=0.03,volume={db}dB' if k != 'riser' else f'highpass=f=150,lowpass=f=5000,afade=t=out:st=1.6:d=0.6,volume={db}dB')
    x = cache[key]
    if k == 'riser': x = x[::-1].copy(); i0 = max(0, int(t * 48000) - len(x))
    else: i0 = int(max(0, t - 0.03) * 48000)
    i1 = min(N, i0 + len(x))
    buf[i0:i1] += x[:i1 - i0]
import wave
pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
with wave.open(f'{WK}/sfx.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(pcm.tobytes())
# 3) music only where it helps: hook, the chapter transition, the ending
wins = TL['music']; ins = []; fl = []
for j, (t0, t1, name, off) in enumerate(wins):
    ins += ['-stream_loop', '-1', '-i', f'{A}/music/{name}.mp3']; d = t1 - t0
    fl.append(f"[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={off}:{off+d},asetpts=PTS-STARTPTS,afade=t=in:d=3.0,afade=t=out:st={max(0,d-4.0)}:d=4.0,adelay={int(t0*1000)}:all=1[m{j}]")
fg = ';'.join(fl) + ';' + ''.join(f'[m{j}]' for j in range(len(wins))) + f"amix=inputs={len(wins)}:normalize=0,apad,atrim=0:{DUR}[m]"
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', fg, '-map', '[m]', '-t', str(DUR), '-c:a', 'pcm_s16le', f'{WK}/music.wav'], check=True)
# 4) final mix: voice dominant, music ~25 dB under the voice, soft sfx; linear gain to -14 LUFS, limiter
fg = ("[0:a]volume=-4dB,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2dB,asplit=2[v][vk];"
      "[1:a]volume=-30dB[mu];[mu][vk]sidechaincompress=threshold=0.05:ratio=2:attack=80:release=1200[md];"
      "[v][md][2:a]amix=inputs=3:normalize=0[mix]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WK}/voice.wav', '-i', f'{WK}/music.wav', '-i', f'{WK}/sfx.wav', '-filter_complex', fg, '-map', '[mix]', '-c:a', 'pcm_f32le', f'{WK}/premix.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{WK}/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1]); g = -14.0 - I
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WK}/premix.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=5:release=80:level=false', '-ar', '48000', '-c:a', 'pcm_s16le', f'{WK}/mix.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{WK}/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('final', re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[\d.]+)', m)[-1])
