import subprocess
L='/root/.claude/skills/ghost-editor/library/sfx/'; MUS='/root/.claude/skills/ghost-editor/library/music/cyberpunk-city.mp3'
D=34.97
# (time, file, gain dB, duration)
S=[(0.05,L+'tech-digital-whoosh.wav',-20,1.2),(1.90,L+'cinematic-cine-hit.wav',-17,1.6),
   (3.20,L+'whoosh-2.wav',-21,0.8),(6.85,L+'whoosh-1.wav',-23,0.8),(9.90,L+'whoosh-2.wav',-23,0.8),
   (13.98,L+'cinematic-deep-boom.wav',-19,1.5),(16.35,L+'whoosh-1.wav',-23,0.8),(18.00,L+'pop-1.wav',-21,0.3),
   (21.20,L+'cc0-glass-break.wav',-18,1.4),(23.95,L+'whoosh-2.wav',-22,0.8),(28.74,L+'kaching-1.wav',-21,1.0),
   (31.80,L+'pop-3.wav',-19,0.4),(32.80,L+'pop-3.wav',-19,0.4),(33.52,L+'tech-notification-2.wav',-20,1.0)]
args=['ffmpeg','-v','error','-y','-i','voice.m4a','-ss','6','-i',MUS]
fc=[];mix=[]
for k,(t,f,g,d) in enumerate(S):
    args+=['-i',f]; i=k+2; ms=int(t*1000)
    fc.append(f'[{i}:a]atrim=0:{d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={max(0,d-0.1)}:d=0.1,volume={g}dB,adelay={ms}|{ms}[s{k}]');mix.append(f'[s{k}]')
fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,apad=whole_dur={D},asplit=2[voice][sc]')
fc.append(f'[1:a]atrim=0:{D},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,volume=-17dB,afade=t=in:d=0.5,afade=t=out:st={D-1.0}:d=1.0[mus]')
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300[duck]')
fc.append('[voice][duck]'+''.join(mix)+f'amix=inputs={len(S)+2}:normalize=0,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=9[mix]')
args+=['-filter_complex',';'.join(fc),'-map','[mix]','-ar','48000','-c:a','pcm_s16le','mix.wav']
subprocess.run(args,check=True)
