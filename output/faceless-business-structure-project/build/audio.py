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
SFX = {'whoosh': ('whoosh_air', -14), 'pop': ('pop_light', -11), 'ui': ('ui_select', -13), 'shutter': ('shutter', -10), 'hit': ('whoosh_cine', -11),
       'impact': ('impact_trailer', -13), 'sparkle': ('sparkle', -14), 'notif': ('msg_pop', -12), 'tick': ('tick', -12), 'cash': ('confirm', -11), 'click': ('select', -8)}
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
        cues.append((s.get('at', s['s']), 'tick')); cues.append((s.get('at', s['s']) + s.get('dur', 1.2), 'pop'))
    else:
        cues.append((s['s'], kind))
    if s.get('cross'): cues.append((s['cross'], 'hit'))
    if s.get('strike'): cues.append((s['strike'], 'hit'))
cues = sorted((round(t, 3), k) for t, k in cues if 0 <= t < DUR)
# thin out: no two cues closer than 0.12 s
th = []
for t, k in cues:
    if th and t - th[-1][0] < 0.12: continue
    th.append((t, k))
json.dump(th, open(f'{WK}/sfx_cues.json', 'w'))
print('sfx cues', len(th))
inputs = []; fl = []
names = sorted(set(SFX[k][0] for _, k in th))
for n in names: inputs += ['-i', f'{A}/sfx/{n}.mp3']
idx = {n: i for i, n in enumerate(names)}
for j, (t, k) in enumerate(th):
    n, db = SFX[k]
    fl.append(f"[{idx[n]}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={int(max(0,t-0.03)*1000)}:all=1[c{j}]")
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
# 3) music: bed A until part 2, bed B (drop) from part 2 chapter
p2 = meta['offs']['p2'] - 0.6
fg = (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{p2+1.5},afade=t=in:d=2,afade=t=out:st={p2-0.5}:d=2,volume=-1dB[a];"
      f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR-p2+1},adelay={int(p2*1000)}:all=1,afade=t=out:st={DUR-3.5}:d=3.5[b];"
      f"[a][b]amix=inputs=2:normalize=0,apad,atrim=0:{DUR}[m]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{A}/music/deep_urban.mp3', '-i', f'{A}/music/skyline.mp3', '-filter_complex', fg, '-map', '[m]', '-c:a', 'pcm_s16le', f'{WK}/music.wav'], check=True)
# 4) final mix: voice dominant, music ducked ~ -20 dB under voice, sfx; loudness -14 LUFS / -1 dBTP
fg = ("[0:a]volume=-4dB,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2dB,asplit=2[v][vk];"
      "[1:a]volume=-21dB[mu];[mu][vk]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[md];"
      "[2:a]volume=0dB[sx];[v][md][sx]amix=inputs=3:normalize=0[mix];"
      "[mix]loudnorm=I=-14:TP=-1.5:LRA=9:print_format=summary[out]")
r = subprocess.run(['ffmpeg', '-y', '-hide_banner', '-i', f'{WK}/voice.wav', '-i', f'{WK}/music.wav', '-i', f'{WK}/sfx.wav', '-filter_complex', fg, '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', f'{WK}/mix.wav'], capture_output=True, text=True)
print(r.stderr[-900:])
