# v5 mix — Glow Text guide Part III §29. usage:
#   python3 mix.py <raw.mp4> <video_noaudio.mp4> <out.mp4> <sfx library dir> <instrumental.wav>
# Voice is king · 30 ms fades at every cut (§33) · music bed measured and set 22 dB under the voice, ducked a further
# ~3–4 dB under speech, 0.5 s fade in/out · SFX only on visible events, ≤ 1 accent per 1.5 s · -14 LUFS / ≤ -1 dBTP.
import json, subprocess, sys, os, re, tempfile
RAW, VID, OUT, LIB, SONG = sys.argv[1:6]
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edl.json')))
FPS, total = E['fps'], E['total'] / E['fps']; w, s0 = E['words'], E['seg_t0']
tmp = tempfile.mkdtemp()

def run(args): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)
def lufs(path):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])

# 1) voice stem
f, labels = [], []
for i, p in enumerate(E['audio']):
    if p[0] == 'sil':
        f.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{p[1]:.4f}[p{i}]")
    else:
        a, b = p; d = b - a; fo = 0.10 if abs(a - 6585.04) < 0.01 else (0.18 if i == len(E['audio']) - 1 else 0.03)
        f.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d - fo:.4f}:d={fo}[p{i}]")
    labels.append(f"[p{i}]")
BL = E.get('bleeps', [])
mute = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in BL) or "0"
f.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
         f"volume='if({mute},0.0,1)':eval=frame[v]")
run(['-i', RAW, '-filter_complex', ";".join(f), '-map', '[v]', f'{tmp}/voice0.wav'])
env = "+".join(f"between(t,{a:.3f},{b:.3f})*min(1,min((t-{a:.3f}),({b:.3f}-t))/0.012)" for a, b in BL) or "0"
run(['-i', f'{tmp}/voice0.wav', '-filter_complex',
     f"aevalsrc='0.10*sin(2*PI*950*t)*({env})':s=48000:d={total:.3f},aformat=channel_layouts=stereo[tone];[0:a][tone]amix=inputs=2:normalize=0[v]",
     '-map', '[v]', f'{tmp}/voice.wav'])

# 2) music stem: the song's instrumental (+8 % tempo), its drop on "Don't", 0.5 s fades in/out
m = E['music']
run(['-ss', f"{m['song_in']:.3f}", '-i', SONG, '-af',
     f"atempo={m['tempo']},aresample=48000,atrim=0:{total:.3f},afade=t=in:d=0.5,afade=t=out:st={total - 0.5:.3f}:d=0.5",
     f'{tmp}/music.wav'])
gain = (lufs(f'{tmp}/voice.wav') - 15.0) - lufs(f'{tmp}/music.wav')        # v6: bed 15 dB under the voice (guide: 22–28)

# 3) SFX palette (§29.2), every sound tied to a visible event, density ≤ 1 accent / 1.5 s
TWO = 2 / FPS
hero = lambda t: [("sfx/whoosh-cine.wav", t - TWO, -18, None), ("sfx/cc0-swell-short.wav", t - 1.55, -32, 1.55)]  # whoosh + faint riser tail
sfx = ([("sfx/whoosh-cine.wav", 0.0, -18, None)]                   # v6: teaser hero on frame 0
       + hero(s0['card'] + TWO)                                    # Part I card entrance
       + hero(w['pussy'])                                          # hero "P*ssy."
       + [("sfx/cc0-paper-flip.wav", s0['photo'], -22, None)]      # halftone / print treatment enters (once) = cut to B-roll
       + hero(w['gay'])                                            # hero "Gay Talese"
       + hero(w['sticks']))                                        # hero "Sticks"
accents = sorted({round(t + (TWO if 'whoosh' in p else 0), 2) for p, t, g, k in sfx if 'swell' not in p})
assert all(b - a >= 1.5 for a, b in zip(accents, accents[1:])), accents

inputs = ['-i', f'{tmp}/voice.wav', '-i', f'{tmp}/music.wav']; f = []
for k, (p, t, g, keep) in enumerate(sfx):
    inputs += ['-i', f'{LIB}/{p}']; t = max(0.0, t)
    cut = f"atrim=0:{keep},afade=t=out:st={keep - 0.02}:d=0.02," if keep else ""
    f.append(f"[{k + 2}:a]aresample=48000,{cut}volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{k}]")
f.append("[0:a]asplit=2[vo][sc]")
f.append(f"[1:a]volume={gain:.2f}dB[mu]")
f.append("[mu][sc]sidechaincompress=threshold=0.02:ratio=2:attack=20:release=300:knee=4[mud]")      # ≈3–4 dB more under speech
f.append("[vo][mud]" + "".join(f"[s{k}]" for k in range(len(sfx))) + f"amix=inputs={2 + len(sfx)}:normalize=0:duration=first,atrim=0:{total:.3f}[mix]")
f.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]")
run(inputs + ['-i', VID, '-filter_complex', ";".join(f), '-map', f'{len(sfx) + 2}:v', '-map', '[aout]',
              '-c:v', 'libx264', '-preset', 'slow', '-b:v', '11M', '-maxrate', '12M', '-bufsize', '22M', '-r', '24000/1001',
              '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
              '-movflags', '+faststart', '-shortest', OUT])
print('ok  music gain %.1f dB  accents %s' % (gain, accents))
