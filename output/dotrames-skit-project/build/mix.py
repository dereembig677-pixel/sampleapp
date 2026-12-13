import json,subprocess,sys
SC="/tmp/claude-0/s/339185795580/scratchpad"
L="/root/.claude/skills/ghost-editor/library"
k=json.load(open("keys.json")); K,S=k["K"],k["S"]
TOTAL=json.load(open("timeline.json"))["total"]
cues=[ # (time, file, gain dB)
 (K["tala"]-0.15,"sfx/send-swoosh.wav",-12),(K["geroon"]-0.05,"sfx/pop-2.wav",-12),
 (S["B"]-0.35,"sfx/whoosh-1.wav",-14),
 (K["gooshi"]-0.1,"sfx/whoosh-cine.wav",-10),(K["gooshi"]+0.55,"sfx/tech-ui-confirm.wav",-18),
 (K["mes"]-0.1,"sfx/pop-1.wav",-12),
 (S["C"]-0.12,"sfx/impact-1.wav",-15),(K["mesQ"]-0.05,"sfx/pop-3.wav",-13),
 (S["D"]-0.2,"sfx/whoosh-2.wav",-10),(S["D"]+0.1,"sfx/riser-1.wav",-20),
 (K["sarmaye"]-0.1,"sfx/whoosh-1.wav",-16),
 (K["amn"]-0.1,"sfx/pop-1.wav",-13),(K["nasb"]-0.1,"sfx/pop-2.wav",-13),(K["jayeze"]-0.1,"sfx/pop-3.wav",-13),
 (K["jayeze"]+0.3,"sfx/tech-notification-2.wav",-17),
 (S["END"]-0.2,"sfx/whoosh-3.wav",-11),(S["END"]+0.25,"sfx/impact-1.wav",-14),(S["END"]+1.4,"sfx/tech-ui-confirm.wav",-17),
]
# soft sound palette: swap sharp effects for soft ones, then tame every effect (high cut, fade-in, -3 dB)
SOFT={"sfx/whoosh-1.wav":"sfx/whoosh-3.wav","sfx/whoosh-2.wav":"sfx/whoosh-3.wav","sfx/whoosh-cine.wav":"sfx/cc0-whoosh-reverse.wav",
 "sfx/send-swoosh.wav":"sfx/whoosh-3.wav","sfx/tech-glitch-1.wav":"sfx/cc0-whoosh-reverse.wav",
 "sfx/pop-2.wav":"sfx/pop-1.wav","sfx/pop-3.wav":"sfx/pop-1.wav","sfx/impact-1.wav":"sfx/impact-2.wav",
 "sfx/tech-notification-2.wav":"sfx/tech-ui-confirm.wav","sfx/riser-1.wav":"sfx/cc0-swell-short.wav"}
cues=[(t,SOFT.get(f,f),g-3) for t,f,g in cues]
inp=["-i",f"{SC}/voice3.wav","-stream_loop","-1","-i",f"{L}/music/infinity.mp3"]
fc=["[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,alimiter=limit=0.89[v]",
    f"[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,volume=-21dB,volume='if(gte(t,{S['END']}),2.5,1)':eval=frame,afade=t=in:d=0.6,afade=t=out:st={TOTAL-1.2}:d=1.2[m]"]
mx=["[v]","[m]"]
for i,(t,f,g) in enumerate(cues):
    inp+=["-i",f"{L}/{f}"]; n=i+2; d=int(max(0,t)*1000)
    fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=5500,highpass=f=90,afade=t=in:d=0.02,volume={g}dB,adelay={d}|{d}[s{i}]"); mx.append(f"[s{i}]")
fc.append("".join(mx)+f"amix=inputs={len(mx)}:normalize=0:duration=first,atrim=0:{TOTAL}[pre]")
pre=f"{SC}/mix3_pre.wav"
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc),"-map","[pre]","-ar","48000",pre],check=True)
# two-pass loudnorm to -14 LUFS, TP -1
r=subprocess.run(["ffmpeg","-i",pre,"-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex("{"):r.rindex("}")+1])
af=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,volume=-1.5dB,alimiter=limit=0.84"
subprocess.run(["ffmpeg","-v","error","-y","-i",pre,"-af",af,"-ar","48000",f"{SC}/mix3.wav"],check=True)
print(len(cues),"cues")
