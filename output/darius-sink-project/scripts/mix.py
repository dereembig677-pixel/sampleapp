# Audio for the full edit: voice cut by edl.json + ducked music (8-bar loop splice) + sparse SFX, -14 LUFS.
import json, subprocess, sys
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else 'audio/mix_full.wav'
E = json.load(open('edl.json')); o = 0.0; segs = []
for s in E['segments']:
    segs.append((s['src'], s['end'], o)); o += s['end'] - s['src']
D = o
sys.path.insert(0, '.')
from composite import out_time as out_t    # picture-cut aware (vlead)
run = lambda a: subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)

# 1) voice: each segment with 12 ms edge fades so the trims never click
fc = []; ins = []
for k, (a, b, oo) in enumerate(segs):
    d = b - a
    f = f'[0:a]atrim={a}:{b},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo'
    if k: f += ',afade=t=in:d=0.012'
    if k < len(segs) - 1: f += f',afade=t=out:st={d-0.012:.3f}:d=0.012'
    fc.append(f + f'[v{k}]'); ins.append(f'[v{k}]')
fc.append(''.join(ins) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=80,lowpass=f=15500,afftdn=nf=-30,'
          'equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=3:attack=6:release=110:makeup=3,'
          f'alimiter=limit=0.89:attack=3:release=40,afade=t=out:st={D-0.25:.3f}:d=0.25[v]')
run(['-i', RAW, '-filter_complex', ';'.join(fc), '-map', '[v]', '-c:a', 'pcm_s16le', 'audio/voice_cut.wav'])

# 2) music: Trapanomics from 12.75 s; at track 38.01 (a kick) jump back exactly 8 bars (12.8 s) so the drums never stop
M = 'audio/music-trapanomics.mp3'; J = 38.01; back = 12.8; L1 = J - 12.75; L2 = D - L1 + 0.05
run(['-i', M, '-filter_complex',
     f'[0:a]atrim=12.75:{J+0.03},asetpts=N/SR/TB[a];[0:a]atrim={J-back-0.03}:{J-back+L2},asetpts=N/SR/TB[b];'
     f'[a][b]acrossfade=d=0.06:c1=tri:c2=tri,atrim=0:{D},aformat=sample_rates=48000:channel_layouts=stereo,'
     f'afade=t=out:st={D-1.3:.3f}:d=1.3[m]', '-map', '[m]', '-c:a', 'pcm_s16le', 'audio/music_cut.wav'])

# 3) SFX at real moments (times in output seconds)
S = []
for f in E['flashes']: S.append((out_t(f['src']), 'audio/sfx1440.mp3', -13 if f['kind'] != 'sil' else -15, 0.0, 0.9))
for b in E['blobs']:   S.append((out_t(b) + 0.02, 'audio/sfx1022.mp3', -15, 0.0, 0.75))
for g in E['giants']:  S.append((max(0, out_t(g) - 0.28), 'audio/sfx1491.mp3', -15, 0.0, 1.1))
for c in E['cards']:   S.append((max(0, out_t(c) - 0.08), 'audio/sfx1491.mp3', -23, 0.25, 0.6))
S = [s for s in S if s[0] is not None]
args = ['-i', 'audio/voice_cut.wav', '-i', 'audio/music_cut.wav']; fc = []; mx = []
for k, (t, f, g, ts, d) in enumerate(S):
    args += ['-i', f]; i = k + 2; ms = int(round(t * 1000))
    fc.append(f'[{i}:a]atrim={ts}:{ts+d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,'
              f'afade=t=out:st={max(0, d-0.1):.3f}:d=0.1,volume={g}dB,adelay={ms}|{ms}[s{k}]'); mx.append(f'[s{k}]')
fc.append(f'[0:a]apad=whole_dur={D},asplit=2[voice][sc]')
fc.append('[1:a]volume=-15dB[mus]')
fc.append('[mus][sc]sidechaincompress=threshold=0.035:ratio=3:attack=25:release=320[duck]')
fc.append('[voice][duck]' + ''.join(mx) + f'amix=inputs={len(S)+2}:normalize=0,atrim=0:{D}[mix]')
run(args + ['-filter_complex', ';'.join(fc), '-map', '[mix]', '-c:a', 'pcm_s16le', 'audio/mix_raw.wav'])

# 4) loudness: two-pass loudnorm to -14 LUFS, true peak -1.5 dB
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'audio/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
run(['-i', 'audio/mix_raw.wav', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
     f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
     '-c:a', 'pcm_s16le', OUT])
print('duration', D, 'sfx', len(S), 'input I', j['input_i'])
