# Audio: speech pieces from the EDL (contiguous pieces merged, 8 ms fades at splices), a quiet ducked
# piano bed, 4 sparse SFX on real moments, then loudness to -14 LUFS / -1 dBTP.
# usage: python3 mix.py <raw.mp4> <video_noaudio.mp4> <out.mp4> <library dir>
import json, subprocess, sys, os
RAW, VID, OUT, LIB = sys.argv[1:5]
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edl.json')))
FPS, total = E['fps'], E['total'] / E['fps']; w, ev = E['words'], E['events']
pieces = []
for a, b in E['audio']:
    if pieces and abs(pieces[-1][1] - a) < 0.03: pieces[-1][1] = b
    else: pieces.append([a, b])
f = []; labels = []
for i, (a, b) in enumerate(pieces):
    d = b - a; fo = 0.06 if i in (2,) else (0.12 if i == len(pieces) - 1 else 0.008)   # laugh tail / ending get longer fades
    f.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={d - fo:.4f}:d={fo}[p{i}]")
    labels.append(f"[p{i}]")
f.append("".join(labels) + f"concat=n={len(pieces)}:v=0:a=1,aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,asplit=2[sp][sc]")
LEAD = 2 / FPS
sfx = [("sfx/cinematic-deep-boom.wav", ev['card_in'], -13), ("sfx/cinematic-cine-hit.wav", w['pussy'] - LEAD, -19),
       ("sfx/tech-camera-flash.wav", ev['photo_cut'], -12), ("sfx/cinematic-cine-hit.wav", w['pussy2'] - LEAD, -19)]
inputs = ['-i', RAW, '-ss', '18', '-i', f'{LIB}/music/silent-descent.mp3']
for k, (p, t, g) in enumerate(sfx):
    inputs += ['-i', f'{LIB}/{p}']
    f.append(f"[{k + 2}:a]aresample=48000,volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{k}]")
f.append(f"[1:a]aresample=48000,atrim=0:{total:.3f},volume=-27dB,afade=t=in:d=0.4,afade=t=out:st={total - 0.5:.3f}:d=0.5[mu]")
f.append("[mu][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350[mud]")
f.append("[sp][mud]" + "".join(f"[s{k}]" for k in range(len(sfx))) +
         f"amix=inputs={2 + len(sfx)}:normalize=0:duration=first,atrim=0:{total:.3f}[mix]")
f.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]")
cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-i', VID, '-filter_complex', ";".join(f), '-map', f'{len(sfx) + 2}:v', '-map', '[aout]',
       '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True); print('ok', pieces)
