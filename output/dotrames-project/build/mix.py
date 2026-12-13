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
 (S["I"]+0.55,"sfx/riser-1.wav",-16),
 (K["sup"]-0.1,"sfx/pop-1.wav",-13),(K["hefz"]-0.1,"sfx/pop-2.wav",-13),(K["amn"]-0.1,"sfx/pop-3.wav",-13),
 (K["pay"]+0.5,"sfx/impact-1.wav",-15),(K["pay"]+1.1,"sfx/tech-notification-2.wav",-17),
 (S["F"]-0.35,"sfx/cc0-swell-short.wav",-17),
]
for i,b in enumerate(sorted(set([S["C"],S["D"],S["E"],S["H"],S["I"],K["pay"]]))):
    cues.append((b-0.2,f"sfx/whoosh-{1+i%3}.wav",-11))
# soft sound palette: swap sharp effects for soft ones, then tame every effect (high cut, fade-in, -3 dB)
SOFT={"sfx/whoosh-1.wav":"sfx/whoosh-3.wav","sfx/whoosh-2.wav":"sfx/whoosh-3.wav","sfx/whoosh-cine.wav":"sfx/cc0-whoosh-reverse.wav",
 "sfx/send-swoosh.wav":"sfx/whoosh-3.wav","sfx/tech-glitch-1.wav":"sfx/cc0-whoosh-reverse.wav",
 "sfx/pop-2.wav":"sfx/pop-1.wav","sfx/pop-3.wav":"sfx/pop-1.wav","sfx/impact-1.wav":"sfx/impact-2.wav",
 "sfx/tech-notification-2.wav":"sfx/tech-ui-confirm.wav","sfx/riser-1.wav":"sfx/cc0-swell-short.wav"}
cues=[(t,SOFT.get(f,f),g-3) for t,f,g in cues]
inp=["-i",f"{SC}/voice.wav","-stream_loop","-1","-i",f"{L}/music/infinity.mp3"]
fc=["[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,alimiter=limit=0.89[v]",
    f"[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,volume=-21dB,volume='if(gte(t,{K['pay']+0.45}),2.5,1)':eval=frame,afade=t=in:d=0.6,afade=t=out:st={TOTAL-1.2}:d=1.2[m]"]
mx=["[v]","[m]"]
for i,(t,f,g) in enumerate(cues):
    inp+=["-i",f"{L}/{f}"]; n=i+2; d=int(max(0,t)*1000)
    fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=5500,highpass=f=90,afade=t=in:d=0.02,volume={g}dB,adelay={d}|{d}[s{i}]"); mx.append(f"[s{i}]")
fc.append("".join(mx)+f"amix=inputs={len(mx)}:normalize=0:duration=first,atrim=0:{TOTAL}[pre]")
pre=f"{SC}/mix_pre.wav"
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc),"-map","[pre]","-ar","48000",pre],check=True)
# two-pass loudnorm to -14 LUFS, TP -1
r=subprocess.run(["ffmpeg","-i",pre,"-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex("{"):r.rindex("}")+1])
af=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,volume=-1.3dB,alimiter=limit=0.84"
subprocess.run(["ffmpeg","-v","error","-y","-i",pre,"-af",af,"-ar","48000",f"{SC}/mix.wav"],check=True)
print(len(cues),"cues")
