import subprocess, re, json
IN='../in/'
parts=['narration-part1-clean.mp3','narration-part2-clean.mp3']
MAXP=0.30  # keep at most this much of any pause
res={'parts':[]}
for p in parts:
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',IN+p],capture_output=True,text=True).stdout)
    log=subprocess.run(['ffmpeg','-hide_banner','-i',IN+p,'-af','silencedetect=n=-38dB:d=0.38','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    keep=[]; cur=0.0
    for s,e in zip(st,en+[dur]*(len(st)-len(en))):
        d=e-s
        if d<=MAXP: continue
        a=s+MAXP*0.5; b=e-MAXP*0.5
        if s<0.05: keep_start=b; cur=b; continue
        keep.append([cur,a]); cur=b
    if cur<dur-0.05: keep.append([cur,min(dur,cur+ (dur-cur)) ])
    # trim trailing silence
    res['parts'].append({'file':p,'dur':dur,'keep':keep})
json.dump(res,open('cutmap.json','w'),indent=1)
tot=sum(b-a for P in res['parts'] for a,b in P['keep'])
print('kept',round(tot,2),'of',round(sum(P['dur'] for P in res['parts']),2), [len(P['keep']) for P in res['parts']])
