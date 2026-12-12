import json,subprocess,sys
SC="/tmp/claude-0/s/339185795580/scratchpad"
L="/root/.claude/skills/ghost-editor/library"
k=json.load(open("keys.json")); K,S=k["K"],k["S"]
TOTAL=json.load(open("timeline.json"))["total"]
cues=[ # (time, file, gain dB)
 (K["p2"]-0.1,"sfx/send-swoosh.wav",-12),(K["p3"]-0.1,"sfx/send-swoosh.wav",-12),
 (K["glitch0"],"sfx/tech-glitch-1.wav",-10),(S["B"]-0.05,"sfx/whoosh-cine.wav",-9),
 (K["bTitle"]+0.1,"sfx/whoosh-1.wav",-16),
 (K["cTitle"]-0.15,"sfx/pop-2.wav",-14),
 (K["mal"]-0.1,"sfx/pop-1.wav",-13),(K["ojr"]-0.1,"sfx/pop-2.wav",-13),(K["dard"]-0.1,"sfx/pop-3.wav",-13),
 (K["hamoon"]-0.1,"sfx/pop-1.wav",-13),(S["F"]+0.75,"sfx/tech-ui-confirm.wav",-18),
 (K["spin"]-0.05,"sfx/whoosh-2.wav",-10),(K["variz"]-0.1,"sfx/send-swoosh.wav",-12),(K["sood"]-0.1,"sfx/pop-2.wav",-13),
 (K["c3"],"sfx/tick-1.wav",-8),(K["c2"],"sfx/tick-1.wav",-8),(K["c1"],"sfx/tick-1.wav",-8),
 (S["I"]+0.55,"sfx/riser-1.wav",-16),
 (K["sup"]-0.1,"sfx/pop-1.wav",-13),(K["hefz"]-0.1,"sfx/pop-2.wav",-13),(K["amn"]-0.1,"sfx/pop-3.wav",-13),
 (S["END"]+0.25,"sfx/impact-1.wav",-14),(S["END"]+1.15,"sfx/tech-notification-2.wav",-16),
]
for i,b in enumerate([S["C"],S["D"],S["E"],S["F"],S["H"],S["I"],K["pay"]]):
    cues.append((b-0.2,f"sfx/whoosh-{1+i%3}.wav",-11))
inp=["-i",f"{SC}/voice.wav","-stream_loop","-1","-i",f"{L}/music/infinity.mp3"]
fc=["[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,alimiter=limit=0.89[v]",
    f"[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,volume=-21dB,volume='if(gte(t,{S['END']}),2.5,1)':eval=frame,afade=t=in:d=0.6,afade=t=out:st={TOTAL-1.2}:d=1.2[m]"]
mx=["[v]","[m]"]
for i,(t,f,g) in enumerate(cues):
    inp+=["-i",f"{L}/{f}"]; n=i+2; d=int(max(0,t)*1000)
    fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={d}|{d}[s{i}]"); mx.append(f"[s{i}]")
fc.append("".join(mx)+f"amix=inputs={len(mx)}:normalize=0:duration=first,atrim=0:{TOTAL}[pre]")
pre=f"{SC}/mix_pre.wav"
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc),"-map","[pre]","-ar","48000",pre],check=True)
# two-pass loudnorm to -14 LUFS, TP -1
r=subprocess.run(["ffmpeg","-i",pre,"-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex("{"):r.rindex("}")+1])
af=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.87"
subprocess.run(["ffmpeg","-v","error","-y","-i",pre,"-af",af,"-ar","48000",f"{SC}/mix.wav"],check=True)
print(len(cues),"cues")
