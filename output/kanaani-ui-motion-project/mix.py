import subprocess
L='/root/.claude/skills/ghost-editor/library/sfx/';MUS='/root/.claude/skills/ghost-editor/library/music/digital-clouds.mp3'
S=[(0.0,'tech-digital-whoosh',-24,1.2),(2.05,'tech-ui-confirm',-20,0.6),(5.45,'whoosh-1',-25,0.8),(9.6,'tech-ui-error',-23,0.6),
(14.45,'whoosh-1',-25,0.8),(15.02,'typing-1',-24,0.85),(16.0,'tech-ui-confirm',-22,0.6),(16.45,'whoosh-2',-26,0.8),
(17.2,'pop-1',-23,0.3),(17.92,'pop-1',-23,0.3),(19.35,'pop-3',-22,0.4),(22.0,'reaction-tape-rewind',-27,1.1),
(27.4,'whoosh-1',-25,0.8),(33.05,'whoosh-1',-26,0.8),(34.45,'pop-2',-22,0.4),(38.3,'whoosh-2',-25,0.8),
(38.69,'tech-notification-2',-24,0.7),(41.27,'send-swoosh',-23,0.7),(42.63,'tech-notification-2',-24,0.7),(43.26,'tech-notification-2',-25,0.7),(45.95,'tech-notification-2',-24,0.7),
(52.9,'whoosh-1',-25,0.8),(54.85,'pop-3',-23,0.4),(56.85,'pop-1',-23,0.3),(58.55,'whoosh-2',-26,0.8),(61.76,'pop-3',-22,0.4),
(66.33,'whoosh-1',-25,0.8),(67.0,'tech-ui-confirm',-23,0.5),(68.45,'tech-ui-confirm',-23,0.5),(69.0,'pop-2',-23,0.4),(70.4,'tech-ui-confirm',-23,0.5),(70.85,'whoosh-cine',-24,0.6)]
D=72.95
a=['ffmpeg','-v','error','-y','-i','voice.wav','-i',MUS];fc=[];m=[]
for k,(t,f,g,d) in enumerate(S):
    a+=['-i',L+f+'.wav'];i=k+2;ms=int(t*1000)
    fc.append(f'[{i}:a]atrim=0:{d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={d-0.08}:d=0.08,volume={g}dB,adelay={ms}|{ms}[s{k}]');m.append(f'[s{k}]')
fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,apad=whole_dur={D},atrim=0:{D},asplit=2[v][sc]')
fc.append(f'[1:a]atrim=0:{D},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,volume=-27dB,afade=t=in:d=1,afade=t=out:st={D-1.2}:d=1.2[mu]')
fc.append('[mu][sc]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=350[du]')
fc.append('[v][du]'+''.join(m)+f'amix=inputs={len(S)+2}:normalize=0,afade=t=out:st={D-0.5}:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]')
a+=['-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s16le','mix.wav'];subprocess.run(a,check=True);print('ok',len(S))
