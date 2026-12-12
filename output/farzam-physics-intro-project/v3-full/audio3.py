import subprocess
S='../job/sfx/'
C=[(4.21,'whoosh1.wav',-16),(6.33,'shine.mp3',-17),(6.67,'text1.wav',-19),(8.64,'whoosh_tonal.wav',-18),(10.56,'pop.mp3',-18),(11.14,'text1.wav',-19),
 (14.11,'pop.mp3',-16),(14.25,'click5.mp3',-22),(14.65,'click5.mp3',-22),(15.05,'click5.mp3',-22),(15.57,'pop.mp3',-16),(15.75,'click5.mp3',-22),(16.15,'click5.mp3',-22),(16.55,'click5.mp3',-22),(16.91,'text1.wav',-19),
 (22.85,'whoosh1.wav',-16),(22.95,'shine.mp3',-20),(34.27,'whoosh_tonal.wav',-19),(36.82,'text1.wav',-19),(41.21,'select.mp3',-18),
 (42.79,'pop.mp3',-14),(42.85,'shine.mp3',-20),(46.3,'whoosh1.wav',-20),(48.84,'pop.mp3',-14),(48.9,'shine.mp3',-20),(52.6,'whoosh1.wav',-20),
 (59.30,'pop.mp3',-14),(59.96,'click5.mp3',-20),(60.81,'click5.mp3',-20),(61.33,'click5.mp3',-20),(65.6,'whoosh1.wav',-20),
 (76.10,'pop.mp3',-14),(76.16,'shine.mp3',-20),(77.30,'whoosh_tonal.wav',-19),(80.2,'whoosh1.wav',-20),
 (87.65,'pop.mp3',-18),(88.71,'select.mp3',-19),(90.21,'select.mp3',-19),(91.63,'select.mp3',-19),(93.17,'select.mp3',-19),
 (104.35,'whoosh_tonal.wav',-15),(104.85,'whoosh1.wav',-18),(105.25,'pop.mp3',-16),(105.65,'pop.mp3',-17),(109.73,'click5.mp3',-20),(113.33,'click5.mp3',-20),(116.16,'shine.mp3',-18),(119.3,'whoosh1.wav',-18),(59.96,'pop.mp3',-19),(60.81,'pop.mp3',-19),(61.33,'pop.mp3',-19),(110.57,'pop.mp3',-17),(111.71,'pop.mp3',-17),(112.45,'pop.mp3',-17)]
END=123.66
args=['ffmpeg','-v','error','-y','-i','../job/raw/raw.mp4','-i','../dl_music/labyrinth.wav']
for t,f,g in C: args+=['-i',S+f]
fc=[f'[0:a]atrim=0:{END},asetpts=PTS-STARTPTS,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,asplit=2[v][sc]',
    f"[1:a]atrim=0:{END},asetpts=PTS-STARTPTS,acompressor=threshold=-26dB:ratio=3:attack=200:release=1500:makeup=1,volume='if(between(t,104.4,119.6),0.42,0.30)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={END-2.5}:d=2.5[m0]",
    '[m0][sc]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[m]']
lab=['[v]','[m]']
for i,(t,f,g) in enumerate(C):
    d=int(t*1000); fc.append(f'[{i+2}:a]volume={g}dB,adelay={d}|{d}[s{i}]'); lab.append(f'[s{i}]')
fc.append(''.join(lab)+f'amix=inputs={len(lab)}:normalize=0:duration=first,atrim=0:{END},afade=t=out:st={END-0.4}:d=0.4,loudnorm=I=-14:TP=-1.5[a]')
args+=['-filter_complex',';'.join(fc),'-map','[a]','-ar','48000','mix3.wav']
subprocess.run(args,check=True)
