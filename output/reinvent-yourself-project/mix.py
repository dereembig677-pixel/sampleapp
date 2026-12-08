import subprocess
S='../dl/sfx/'
cues=[(0.00,'whoosh_simple.wav',-14),(1.22,'pop_smooth.wav',-8),(1.45,'ui_open.wav',-12),(1.55,'text_anim.wav',-15),(2.95,'ui_click.wav',-12),
*[(3.70+i*5/30,'pop_slow.wav',-14) for i in range(5)],*[(6.65+i*0.15,'ui_popup.mp3',-13) for i in range(5)],
(8.52,'whoosh_low.wav',-14),(9.84,'pop_smooth.wav',-10),(10.95,'whoosh_fast.wav',-9),(11.86,'pop_premium.wav',-8),(12.45,'whoosh_simple.wav',-11),
(12.90,'ui_open.wav',-13),(13.95,'whoosh_data.wav',-15),(15.40,'shine.mp3',-12),(16.88,'text_anim3.wav',-14),
(18.52,'shutter.wav',-9),(18.52,'whoosh_low.wav',-15),(21.78,'pop_smooth.wav',-10),(22.32,'pop_smooth.wav',-10),(23.84,'cash.wav',-14),(21.92,'riser_premium.wav',-12),
(24.38,'subdrop.wav',-6),(24.38,'shutter.wav',-8),(26.28,'pop_premium.wav',-10),(26.40,'tonal_whoosh.wav',-13),(27.56,'pop_premium.wav',-10),
(28.08,'whoosh_fast.wav',-11),(28.40,'riser_smooth.wav',-16),(30.55,'shutter.wav',-8),(30.65,'shine.mp3',-12),(31.42,'whoosh_fast.wav',-12),
(33.62,'ui_open.wav',-12),(34.95,'ui_popup.mp3',-11),(35.25,'ui_popup.mp3',-11),(35.55,'ui_popup.mp3',-11),
*[(36.65+i*5/30,'pop_slow.wav',-14) for i in range(3)],(37.57,'pop_smooth.wav',-10),(38.33,'pop_smooth.wav',-10),(39.19,'pop_smooth.wav',-10),
(40.10,'whoosh_low.wav',-11),(41.05,'shine.mp3',-14)]
inp=['-i','../w/sep/htdemucs/a/vocals.wav','-i','../dl/music/moorlands_ealot.mp3']
f=[]
for k,(t,fn,g) in enumerate(cues):
    inp+=['-i',S+fn]; d=int(t*1000)
    lim=',atrim=0:2.17' if fn=='riser_smooth.wav' else ''
    f.append(f'[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo{lim},volume={g}dB,adelay={d}|{d}[s{k}]')
f.append('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,volume=1.0,asplit=2[v][vsc]')
f.append('[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=380|380,volume=-20dB,afade=t=out:st=40.6:d=1.4,atrim=0:42[m0]')
f.append('[m0][vsc]sidechaincompress=threshold=0.05:ratio=4:attack=30:release=350[m]')
f.append('[v][m]'+''.join(f'[s{k}]' for k in range(len(cues)))+f'amix=inputs={len(cues)+2}:normalize=0:duration=longest,atrim=0:42,loudnorm=I=-14:TP=-1.5:LRA=9[out]')
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(f),'-map','[out]','-ar','48000','-c:a','pcm_s16le','mix.wav'],check=True)
