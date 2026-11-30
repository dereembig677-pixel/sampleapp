# Audio: speech pieces from the EDL (contiguous pieces merged, 8 ms fades at splices), the song's instrumental
# (Demucs htdemucs 'no_vocals' stem, +8% tempo) with its drop on "DON'T", transition SFX + riser into the drop, -14 LUFS.
# usage: python3 mix.py <raw.mp4> <video_noaudio.mp4> <out.mp4> <sfx library dir> <instrumental.wav>
import json, subprocess, sys, os
RAW, VID, OUT, LIB, SONG = sys.argv[1:6]
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edl.json')))
FPS, total = E['fps'], E['total'] / E['fps']; w, ev = E['words'], E['events']
pieces = []
for a, b in E['audio']:
    if pieces and abs(pieces[-1][1] - a) < 0.03: pieces[-1][1] = b
    else: pieces.append([a, b])
f = []; labels = []
for i, (a, b) in enumerate(pieces):
    d = b - a; fo = 0.10 if i == 2 else (0.25 if i == len(pieces) - 1 else (0.04 if i in (3, 4) else 0.008))  # laugh tail / ending / beat-cut joins
    f.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={d - fo:.4f}:d={fo}[p{i}]")
    labels.append(f"[p{i}]")
f.append("".join(labels) + f"concat=n={len(pieces)}:v=0:a=1,aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,asplit=2[sp][sc]")
LEAD = 2 / FPS
D = E['music']['drop']                       # the beat drops on the spoken "DON'T" (edl.py)
# (file, start time, gain dB, keep-until seconds into the file or None). Risers are cut dead at their peak = the drop.
sfx = [("sfx/whoosh-cine.wav", ev['card_in'] - 0.15, -15, None),          # into the black card
       ("sfx/cinematic-deep-boom.wav", ev['card_in'], -14, None),
       ("sfx/send-swoosh.wav", ev['card_out'] - 0.20, -18, None),          # out of the card
       ("sfx/riser-1.wav", D - 1.65, -15, 1.65),                            # build across the guest's silent beat
       ("sfx/cc0-whoosh-reverse.wav", D - 0.45, -13, 0.45),                 # reverse swell sucked into the drop
       ("sfx/tech-camera-flash.wav", ev['photo_cut'], -12, None)]
drop_out = D
TEMPO = E['music']['tempo']; song_in = E['music']['song_in']
inputs = ['-i', RAW, '-ss', f'{song_in:.3f}', '-i', SONG]
for k, (p, t, g, keep) in enumerate(sfx):
    inputs += ['-i', f'{LIB}/{p}']
    cut = f"atrim=0:{keep},afade=t=out:st={keep - 0.012}:d=0.012," if keep else ""
    f.append(f"[{k + 2}:a]aresample=48000,{cut}volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{k}]")
# v3 (+3 dB): quiet intro at -7.5 dB so the build is audible; from the drop on the beat sits at -14 dB (ducked under the voice)
f.append(f"[1:a]atempo={TEMPO},aresample=48000,atrim=0:{total:.3f},volume='if(lt(t,{drop_out - 0.02:.3f}),0.42,0.20)':eval=frame,"
         f"afade=t=in:d=0.25,afade=t=out:st={total - 0.35:.3f}:d=0.35[mu]")
f.append("[mu][sc]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=300[mud]")
f.append("[sp][mud]" + "".join(f"[s{k}]" for k in range(len(sfx))) +
         f"amix=inputs={2 + len(sfx)}:normalize=0:duration=first,atrim=0:{total:.3f}[mix]")
f.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]")
cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-i', VID, '-filter_complex', ";".join(f), '-map', f'{len(sfx) + 2}:v', '-map', '[aout]',
       '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True); print('ok', pieces)
