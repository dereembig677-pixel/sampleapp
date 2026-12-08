# Sound: cleaned voice from the cut segments + ducked music bed + sparse SFX on visual events.
# python3 mix_audio.py <timeline.json> <rawdir> <snddir> <out.wav>
import json, subprocess, sys
tl, raw, snd, out = sys.argv[1:5]
D = json.load(open(tl)); T = D['total']

MUSIC = ('music_made_for_you.wav', 36.72)   # drop (38.82 s in the track) lands on her first word at 2.10 s
SFX = [  # (time, file, gain dB) - one sound per real visual event, kept low
    (0.05, 'text_anim.wav', -13), (2.06, 'sharp_hit.mp3', -14),
    (12.05, 'ui6.mp3', -13), (14.77, 'pop.mp3', -11), (16.47, 'pop.mp3', -11), (18.15, 'pop.mp3', -11),
    (21.72, 'sharp_hit.mp3', -13),
    (26.22, 'ui6.mp3', -13), (27.57, 'pop.mp3', -11), (31.31, 'text_anim3.wav', -15),
    (37.08, 'ui6.mp3', -13), (38.70, 'sound7.mp3', -16),
    (43.30, 'click4.mp3', -15), (44.27, 'sharp_hit.mp3', -12), (45.47, 'pop.mp3', -13),
    (46.55, 'subdrop.wav', -12),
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
fc.append(f"{''.join(vl)}concat=n={nv}:v=0:a=1,highpass=f=80,afftdn=nr=8:nf=-32,"
          "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.89,asplit=2[voice][sc]")
# music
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
