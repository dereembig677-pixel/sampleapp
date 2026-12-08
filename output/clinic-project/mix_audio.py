# Sound: cleaned voice from the cut segments + ducked music bed + sparse SFX on visual events.
# python3 mix_audio.py <timeline.json> <rawdir> <snddir> <out.wav>
import json, subprocess, sys
tl, raw, snd, out = sys.argv[1:5]
D = json.load(open(tl)); T = D['total']

MUSIC = ('music_made_for_you.wav', 37.38)   # same track as v1/v2; drop (38.82 s) lands on her first word (1.44 s)
SFX = [  # (time, file, gain dB) - one sound per real visual event, kept low
    (2.02, 'boing.wav', -9), (2.04, 'pop.mp3', -14),                       # anger marks pop on the girl in brown
    (12.08, 'ui6.mp3', -14), (15.43, 'pop.mp3', -12), (17.81, 'pop.mp3', -12), (18.89, 'pop.mp3', -12),
    (22.10, 'ui6.mp3', -13),
    (22.150, 'tick.wav', -15.0),
    (22.209, 'tick.wav', -15.4),
    (22.276, 'tick.wav', -15.8),
    (22.351, 'tick.wav', -16.2),
    (22.434, 'tick.wav', -16.6),
    (22.525, 'tick.wav', -17.0),
    (22.624, 'tick.wav', -17.4),
    (22.731, 'tick.wav', -17.8),
    (22.846, 'tick.wav', -18.2),
    (22.969, 'tick.wav', -18.6),
    (23.100, 'tick.wav', -19.0),
    (22.85, 'sharp_hit.mp3', -10),                                          # counter lands on 100
    (26.95, 'ui6.mp3', -14), (27.62, 'text_anim3.wav', -17), (28.05, 'pop.mp3', -12), (31.87, 'pop.mp3', -14),
    (32.75, 'whoosh_in.wav', -11), (34.97, 'pop.mp3', -10), (35.64, 'sound7.mp3', -17), (36.40, 'whoosh_rev.wav', -12),
    (37.75, 'ui6.mp3', -14), (39.29, 'sound7.mp3', -17),
    (43.52, 'click4.mp3', -15), (44.77, 'sharp_hit.mp3', -13), (45.89, 'pop.mp3', -13),
    (48.72, 'sharp_hit.mp3', -7), (48.72, 'subdrop.wav', -9),               # impact on "don't touch"
]
inputs, fc = [], []
# voice segments
vl = []
for i, s in enumerate(D['segs']):
    inputs += ['-ss', f"{s['in']:.3f}", '-t', f"{s['out'] - s['in']:.3f}", '-i', f"{raw}/{s['clip']}.mp4"]
    d = s['out'] - s['in']
    fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[v{i}]")
    vl.append(f"[v{i}]")
nv = len(D['segs'])
fc.append(f"{''.join(vl)}concat=n={nv}:v=0:a=1,apad=whole_dur={T:.3f},highpass=f=80,afftdn=nr=8:nf=-32,"
          "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.89,asplit=2[voice][sc]")
# music, ducked under the voice
mi = nv; inputs += ['-ss', str(MUSIC[1]), '-t', f"{T + 0.6:.2f}", '-i', f"{snd}/{MUSIC[0]}"]
fc.append(f"[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-23dB,"
          f"afade=t=out:st={T - 1.6:.2f}:d=1.6[mus]")
fc.append("[mus][sc]sidechaincompress=threshold=0.04:ratio=5:attack=40:release=450:makeup=1[musd]")
# sfx
sl = []
for j, (t, f, g) in enumerate(SFX):
    k = nv + 1 + j; inputs += ['-i', f"{snd}/{f}"]
    ms = int(t * 1000)
    fc.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{j}]")
    sl.append(f"[s{j}]")
fc.append(f"[voice][musd]{''.join(sl)}amix=inputs={2 + len(SFX)}:normalize=0:duration=first,atrim=0:{T:.3f}[mix]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[mix]',
                '-c:a', 'pcm_s16le', out + '.pre.wav'], check=True)
# two-pass loudness to -14 LUFS, true peak -1.5 dBTP
r = subprocess.run(['ffmpeg', '-i', out + '.pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.pre.wav', '-af',
                f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
                "aresample=48000", out], check=True)
print('done')
