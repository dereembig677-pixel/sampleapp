"""Mix effect cues under finished dialogue: mix.py video cues.json out.mp4
cues.json: [[seconds, "shutter", peak_dBFS], ...]. The bank peaks at -3 dBFS. Video is copied; the result is set to -14 LUFS."""
import json, re, subprocess as sp, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1] / 'sound'
video, cues, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]

def loudness(path):
    log = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1])

def render(gain):
    c = ['ffmpeg', '-v', 'error', '-y', '-i', video]
    f = f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB[v];'
    for i, (t, n, p) in enumerate(cues, 1):
        c += ['-i', str(S / f'{n}.wav')]
        f += f'[{i}:a]volume={p + 3}dB,adelay={round(t * 1000)}:all=1[s{i}];'
    f += '[v]' + ''.join(f'[s{i}]' for i in range(1, len(cues) + 1))
    f += f'amix={len(cues) + 1}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.8:level=0,aresample=48000[a]'
    sp.run(c + ['-filter_complex', f, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', out], check=True)

gain = -14 - loudness(video)
for _ in range(3):
    render(gain)
    got = loudness(out)
    if abs(got + 14) < .4:
        break
    gain += -14 - got
print(f'{got:.1f} LUFS')
