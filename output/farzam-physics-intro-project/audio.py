import json, subprocess
TL=json.load(open("timeline.json",encoding="utf8")); DUR=TL["dur"]
ins=["-i","raw/raw.mp4","-ss","8","-i","sfx/music.wav"]
fl=[]
fl.append("[0:a]aresample=48000,pan=stereo|c0=c0|c1=c1,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5,asplit=2[v][vsc]")
# music: quiet bed, fade in/out, lifted in the outro
fl.append(f"[1:a]aresample=48000,atrim=0:{DUR},volume=-22dB,volume='if(gte(t,119.7),2.2,1)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={DUR-1.8}:d=1.8[m0]")
fl.append("[m0][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=400[m]")
labels=[]
for i,c in enumerate(TL["sfx"]):
    ins+=["-i",f"sfx/{c['f']}"]
    k=2+i
    d=max(0,int(c["t"]*1000))
    fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c['g']}dB,adelay={d}|{d}[s{i}]")
    labels.append(f"[s{i}]")
fl.append(f"[v][m]{''.join(labels)}amix=inputs={2+len(labels)}:normalize=0:duration=first,atrim=0:{DUR}[mix]")
fl.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=9[out]")
cmd=["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","48000","-c:a","pcm_s16le","mix.wav"]
subprocess.run(cmd,check=True)
