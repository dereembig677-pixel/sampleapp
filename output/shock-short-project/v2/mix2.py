# v2 audio: demucs vocals (+ a little of the room) for both full clips, crossfaded at the junction,
# one ducked music bed, NO sound effects, two-pass loudness to -14 LUFS / TP -1.5 dBTP.
# usage: python3 mix2.py <sep dir (htdemucs)> <music.mp3> <out.wav>
import subprocess, sys, json
SEP, MUS, OUT = sys.argv[1:4]
FPS = 60000 / 1001; N1, N2, OV = 3159, 7621, 24
D1, XF = N1 / FPS, OV / FPS; TOTAL = (N1 + N2 - OV) / FPS
ROOM = 0.20                       # how much of the separated background to keep (natural room, less noise)
MUSIC_START, MUSIC_DB = 26.0, -11.0
vchain = ('highpass=f=85,lowpass=f=14500,equalizer=f=280:t=q:w=1.1:g=-2.0,equalizer=f=3200:t=q:w=1.0:g=1.5,'
          'deesser=i=0.2,acompressor=threshold=-21dB:ratio=3:attack=6:release=140:makeup=3')
fc = (f'[0:a][1:a]amix=inputs=2:weights=1 {ROOM}:normalize=0,aresample=48000,atrim=0:{D1:.6f}[c1];'
      f'[2:a][3:a]amix=inputs=2:weights=1 {ROOM}:normalize=0,aresample=48000[c2];'
      f'[c1][c2]acrossfade=d={XF:.6f}:c1=tri:c2=tri,{vchain},atrim=0:{TOTAL:.6f},afade=t=out:st={TOTAL - 0.5:.3f}:d=0.5,asplit=2[voice][sc];'
      f'[4:a]atrim={MUSIC_START}:{MUSIC_START + TOTAL},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,'
      f'volume={MUSIC_DB}dB,afade=t=in:d=1.0,afade=t=out:st={TOTAL - 2.5:.3f}:d=2.5[mus];'
      f'[mus][sc]sidechaincompress=threshold=0.035:ratio=3.5:attack=25:release=400[duck];'
      f'[voice][duck]amix=inputs=2:normalize=0,atrim=0:{TOTAL:.6f}[mix]')
args = ['ffmpeg', '-v', 'error', '-y']
for c in ('full1', 'full2'): args += ['-i', f'{SEP}/{c}/vocals.wav', '-i', f'{SEP}/{c}/no_vocals.wav']
args += ['-i', MUS, '-filter_complex', fc, '-map', '[mix]', '-c:a', 'pcm_s24le', 'mix2_raw.wav']
subprocess.run(args, check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix2_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mix2_raw.wav', '-af', ln + ',aresample=48000', '-c:a', 'pcm_s24le', OUT], check=True)
print('measured', m['input_i'], m['input_tp'], 'total', round(TOTAL, 3))
