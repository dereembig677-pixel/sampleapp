import subprocess
S='/root/.claude/skills/ghost-editor/library/sfx'
ev=[('whoosh-2',0.00,0.16,0.5),('tick-1',0.30,0.32,0),('typing-1',0.63,0.12,0.35),('whoosh-cine',1.08,0.24,0),('pop-2',1.13,0.22,0),
('tech-notification-2',1.42,0.24,0),('pop-2',1.62,0.15,0),('pop-2',1.82,0.15,0),('whoosh-2',2.08,0.28,0.6),('impact-1',2.29,0.30,0),
('tick-1',2.46,0.18,0),('whoosh-cine',2.54,0.30,0),('cc0-swell-short',3.18,0.18,0),('whoosh-2',3.30,0.14,0.5),('whoosh-2',4.68,0.14,0.5)]
cmd=['ffmpeg','-v','error','-y','-i','src.mp4','-i','/root/.claude/skills/ghost-editor/library/music/a-new-life.mp3']
for n,*_ in ev: cmd+=['-i',f'{S}/{n}.wav']
fc='[0:a]atrim=0:5.2,highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=5:release=80,afade=t=out:st=5.08:d=0.12,aformat=sample_rates=48000:channel_layouts=stereo,asplit[vk][vs];'
fc+='[1:a]atrim=0:5.2,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.11,afade=t=in:d=0.3,afade=t=out:st=4.8:d=0.4[m];[m][vs]sidechaincompress=threshold=0.03:ratio=4:attack=10:release=250[md];'
L=[]
for k,(n,t,v,d) in enumerate(ev):
    tr=f'atrim=0:{d},afade=t=out:st={d-0.1}:d=0.1,' if d else ''
    fc+=f'[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,{tr}adelay={int(t*1000)}:all=1,volume={v}[e{k}];'; L.append(f'[e{k}]')
fc+='[vk][md]'+''.join(L)+f'amix=inputs={len(L)+2}:normalize=0:duration=first,atrim=0:5.2,loudnorm=I=-14:TP=-1.5:LRA=7,alimiter=limit=0.84:level=0[out]'
subprocess.run(cmd+['-filter_complex',fc,'-map','[out]','-ar','48000','mix2.wav'],check=True)
