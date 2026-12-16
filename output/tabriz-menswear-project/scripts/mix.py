# Audio: cleaned voice + groovy music (downbeats on 1.10 and 3.09) ducked under the voice + soft SFX, -14 LUFS.
import json, subprocess
L = '/root/.claude/skills/ghost-editor/library/sfx/'; D = 5.0; MUS_OFF = 16.535
run = lambda a: subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)
# (time, file, gain dB, trim start, duration)
S = [(0.30, L + 'cc0-whoosh-reverse.wav', -20, 0, 0.62),   # TABRIZ rises
     (1.04, L + 'whoosh-cine.wav', -14, 0, 0.31),          # punch-in
     (1.10, L + 'shutter-1.wav', -13, 0, 0.44),            # lookbook flash
     (1.56, L + 'click-1.wav', -16, 0, 0.25),              # tag lands
     (2.24, L + 'send-swoosh.wav', -22, 0, 0.6),           # «مردانه» wipe
     (3.03, L + 'whoosh-2.wav', -18, 0, 0.8),              # pull back
     (3.09, L + 'shutter-1.wav', -19, 0, 0.44),
     (4.14, L + 'tick-1.wav', -15, 0, 0.2)]                # «؟»
args = ['-i', 'raw.mp4', '-ss', str(MUS_OFF), '-i', 'audio/music.mp3']; fc = []; mx = []
for k, (t, f, g, ts, d) in enumerate(S):
    args += ['-i', f]; i = k + 2; ms = int(t * 1000)
    fc.append(f'[{i}:a]atrim={ts}:{ts+d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,'
              f'afade=t=out:st={max(0, d-0.08):.3f}:d=0.08,volume={g}dB,adelay={ms}|{ms}[s{k}]'); mx.append(f'[s{k}]')
fc.append('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:4.32,afade=t=out:st=4.29:d=0.03,highpass=f=85,lowpass=f=15000,'
          'afftdn=nf=-30,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=100:makeup=3,'
          f'alimiter=limit=0.89,apad=whole_dur={D},asplit=2[voice][sc]')
fc.append(f'[1:a]atrim=0:{D},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,volume=-11dB,'
          f'afade=t=in:d=0.12,afade=t=out:st={D-0.45}:d=0.45[mus]')
fc.append('[mus][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=220[duck]')
fc.append('[voice][duck]' + ''.join(mx) + f'amix=inputs={len(S)+2}:normalize=0,atrim=0:{D}[mix]')
run(args + ['-filter_complex', ';'.join(fc), '-map', '[mix]', '-c:a', 'pcm_s16le', 'audio/mix_raw.wav'])
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'audio/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
run(['-i', 'audio/mix_raw.wav', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
     f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
     '-c:a', 'pcm_s16le', 'audio/mix.wav'])
print('input I', j['input_i'])
