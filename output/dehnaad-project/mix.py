# usage: mix.py <t0> <t1> <out.wav>   (voice from raw.mp4 + music bed + SFX cues)
import subprocess, sys
L='/root/.claude/skills/ghost-editor/library/sfx/'; MUS='/root/.claude/skills/ghost-editor/library/music/digital-clouds.mp3'
T0,T1,OUT=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
# (time, file, gain dB, duration)
S=[(0.02,'cinematic-deep-boom',-24,1.6),
   (0.36,'tech-digital-whoosh',-21,1.1),(0.44,'click-1',-25,0.25),
   (1.30,'whoosh-1',-19,0.8),(1.40,'impact-1',-23,1.3),
   (1.90,'pop-2',-15,0.05),(2.10,'click-1',-22,0.25),
   (2.70,'whoosh-cine',-22,0.31),(2.88,'whoosh-2',-20,0.8),
   (3.05,'click-1',-26,0.25),(3.44,'whoosh-1',-21,0.8),(3.84,'impact-2',-21,1.1),
   (4.46,'cinematic-film-flash',-17,1.0)]
S=[c for c in S if T0-1<=c[0]<T1]
D=T1-T0
args=['ffmpeg','-v','error','-y','-ss',str(T0),'-t',str(D),'-i','raw.mp4','-ss',str(6+T0),'-i',MUS]
fc=[]; mix=[]
for k,(t,f,g,d) in enumerate(S):
    args+=['-i',L+f+'.wav']; i=k+2; ms=max(0,int((t-T0)*1000))
    fc.append(f'[{i}:a]atrim=0:{d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={max(0,d-0.06)}:d=0.06,volume={g}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]')
fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,lowpass=f=14000,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,apad=whole_dur={D},asplit=2[voice][sc]')
fc.append(f'[1:a]atrim=0:{D},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,volume=-21dB,afade=t=in:d=0.3[mus]')
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[duck]')
fc.append('[voice][duck]'+''.join(mix)+f'amix=inputs={len(S)+2}:normalize=0,atrim=0:{D}[m]')
fc.append('[m]loudnorm=I=-14:TP=-1.5:LRA=9[out]')
args+=['-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','-c:a','pcm_s16le',OUT]
subprocess.run(args,check=True); print('cues',len(S))
