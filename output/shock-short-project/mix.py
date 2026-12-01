# Audio: voice cleanup + one ducked music bed (NO sound effects) + two-pass loudness to -14 LUFS / TP -1.5 dBTP.
# usage: python3 mix.py <voice.wav> <music.mp3> <out.wav> <duration>
import subprocess, sys, json
V, M, OUT, D = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
MUSIC_START, MUSIC_DB = 0.0, -10.5
voice = ('aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,lowpass=f=14500,'
         'equalizer=f=280:t=q:w=1.1:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2.0,'
         'deesser=i=0.25,acompressor=threshold=-21dB:ratio=3:attack=6:release=140:makeup=3,'
         f'apad=whole_dur={D},asplit=2[voice][sc]')
music = (f'atrim={MUSIC_START}:{MUSIC_START + D},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,'
         f'volume={MUSIC_DB}dB,afade=t=in:d=0.35,afade=t=out:st={D - 1.4:.3f}:d=1.4[mus]')
fc = f'[0:a]{voice};[1:a]{music};[mus][sc]sidechaincompress=threshold=0.035:ratio=3.5:attack=25:release=350[duck];' \
     f'[voice][duck]amix=inputs=2:normalize=0,atrim=0:{D}[mix]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-i', M, '-filter_complex', fc, '-map', '[mix]', '-c:a', 'pcm_s24le', 'mix_raw.wav'], check=True)
# two-pass loudnorm
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mix_raw.wav', '-af', ln + ',aresample=48000', '-c:a', 'pcm_s24le', OUT], check=True)
print('measured', m['input_i'], m['input_tp'])
