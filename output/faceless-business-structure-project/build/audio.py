import json, subprocess, os, re
WK = os.path.dirname(os.path.abspath(__file__)); A = f'{WK}/../assets'
cm = json.load(open(f'{WK}/cutmap.json')); meta = json.load(open(f'{WK}/edit_meta.json'))
TL = json.loads(re.sub(r'^window.TL=|;\s*$', '', open(f'{WK}/../project/timeline.js').read().strip()))
DUR = meta['dur']
# 1) narration: cut pauses with tiny fades, place parts at offsets
parts = []
for k, (key, P) in enumerate(zip(['p1', 'p2'], cm['parts'])):
    f = f'{WK}/../in/{P["file"]}'; segs = []
    for i, (a, b) in enumerate(P['keep']):
        d = b - a
        segs.append(f"[{k}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0,d-0.012):.4f}:d=0.012[{key}s{i}]")
    segs.append(''.join(f'[{key}s{i}]' for i in range(len(P['keep']))) + f"concat=n={len(P['keep'])}:v=0:a=1,adelay={int(meta['offs'][key]*1000)}:all=1[{key}]")
    parts.append(';'.join(segs))
fg = ';'.join(parts) + f";[p1][p2]amix=inputs=2:normalize=0,apad,atrim=0:{DUR},aformat=sample_rates=48000:channel_layouts=stereo[voice]"
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WK}/../in/{cm["parts"][0]["file"]}', '-i', f'{WK}/../in/{cm["parts"][1]["file"]}',
                '-filter_complex', fg, '-map', '[voice]', '-c:a', 'pcm_s16le', f'{WK}/voice.wav'], check=True)
# 2) SFX cue list from scenes
SFX = {'whoosh': ('whoosh_air', -21), 'pop': ('pop_light', -23), 'ui': ('ui_select', -23), 'shutter': ('whoosh_air', -21), 'hit': ('whoosh_cine', -21),
       'impact': ('impact_trailer', -20), 'sparkle': ('sparkle', -21), 'notif': ('msg_pop', -23), 'tick': ('whoosh_air', -22), 'cash': ('confirm', -22), 'click': ('select', -19)}
cues = []
for s in TL['scenes']:
    kind = s.get('sfx')
    if not kind: continue
    if s['type'] in ('chips', 'flow', 'agenda', 'bars'):
        for it in s['items']: cues.append((it.get('at', s['s']), 'pop'))
        if s['type'] == 'flow' or s['type'] == 'agenda': cues.append((s['s'], 'whoosh'))
    elif s['type'] == 'phone':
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
    if s.get('cross'): cues.append((s['cross'], 'hit'))
    if s.get('strike'): cues.append((s['strike'], 'hit'))
cues = sorted((round(t, 3), k) for t, k in cues if 0 <= t < DUR)
# thin out: no two cues closer than 0.12 s
th = []
for t, k in cues:
    if th and t - th[-1][0] < 0.45: continue
    th.append((t, k))
json.dump(th, open(f'{WK}/sfx_cues.json', 'w'))
print('sfx cues', len(th))
inputs = []; fl = []
names = sorted(set(SFX[k][0] for _, k in th))
for n in names: inputs += ['-i', f'{A}/sfx/{n}.mp3']
idx = {n: i for i, n in enumerate(names)}
for j, (t, k) in enumerate(th):
    n, db = SFX[k]
    fl.append(f"[{idx[n]}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=120,lowpass=f={3200 if k in ('pop','notif','ui','click','cash') else 6000},afade=t=in:d=0.03,volume={db}dB,adelay={int(max(0,t-0.03)*1000)}:all=1[c{j}]")
# split sources so each can be used many times
uses = {}
for j, (t, k) in enumerate(th): uses.setdefault(SFX[k][0], []).append(j)
fl2 = []
for n, js in uses.items():
    fl2.append(f"[{idx[n]}:a]asplit={len(js)}" + ''.join(f'[s{j}]' for j in js))
fl = [x.replace(f"[{idx[SFX[th[j][1]][0]]}:a]", f"[s{j}]", 1) for j, x in enumerate(fl)]
mixin = ''.join(f'[c{j}]' for j in range(len(th)))
fg = ';'.join(fl2 + fl) + f";{mixin}amix=inputs={len(th)}:normalize=0,apad,atrim=0:{DUR}[sfx]"
open(f'{WK}/sfx_graph.txt', 'w').write(fg)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex_script', f'{WK}/sfx_graph.txt', '-map', '[sfx]', '-c:a', 'pcm_s16le', f'{WK}/sfx.wav'], check=True)
# 3) music only where it helps: hook, the chapter transition, the ending
wins = TL['music']; ins = []; fl = []
for j, (t0, t1, name, off) in enumerate(wins):
    ins += ['-i', f'{A}/music/{name}.mp3']; d = t1 - t0
    fl.append(f"[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={off}:{off+d},asetpts=PTS-STARTPTS,afade=t=in:d=2.0,afade=t=out:st={max(0,d-3.0)}:d=3.0,adelay={int(t0*1000)}:all=1[m{j}]")
fg = ';'.join(fl) + ';' + ''.join(f'[m{j}]' for j in range(len(wins))) + f"amix=inputs={len(wins)}:normalize=0,apad,atrim=0:{DUR}[m]"
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', fg, '-map', '[m]', '-c:a', 'pcm_s16le', f'{WK}/music.wav'], check=True)
# 4) final mix: voice dominant, music ~25 dB under the voice, soft sfx; linear gain to -14 LUFS, limiter
fg = ("[0:a]volume=-4dB,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2dB,asplit=2[v][vk];"
      "[1:a]volume=-26dB[mu];[mu][vk]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=900[md];"
      "[v][md][2:a]amix=inputs=3:normalize=0[mix]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WK}/voice.wav', '-i', f'{WK}/music.wav', '-i', f'{WK}/sfx.wav', '-filter_complex', fg, '-map', '[mix]', '-c:a', 'pcm_f32le', f'{WK}/premix.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{WK}/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1]); g = -14.0 - I
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WK}/premix.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=5:release=80:level=false', '-ar', '48000', '-c:a', 'pcm_s16le', f'{WK}/mix.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{WK}/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('final', re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[\d.]+)', m)[-1])
