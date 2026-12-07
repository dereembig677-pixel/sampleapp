import json, subprocess, numpy as np
SR=48000; E=json.load(open('edl.json')); EDL=E['edl']; TOT=E['total']; N=int(TOT*SR)+SR
L='/root/.claude/skills/ghost-editor/library/'; X='../sfx/'
def load(path,ss=0,t=None):
    a=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',path,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).copy()
db=lambda g:10**(g/20)
def fade(x,fi=0.01,fo=0.01):
    n=len(x); a=int(fi*SR); b=int(fo*SR)
    if a: x[:a]*=np.linspace(0,1,a)
    if b: x[-b:]*=np.linspace(1,0,b)
    return x
voice=np.zeros(N,np.float32); amb=np.zeros(N,np.float32); sfx=np.zeros(N,np.float32)
def place(buf,x,t,g=0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; buf[i:i+len(x)]+=x*db(g)
RAW={}
def raw(c):
    if c not in RAW: RAW[c]=load(f'../raw/{c}.MP4')
    return RAW[c]
broll_regions=[]
for s in EDL:
    d=s['d']
    if s['aud']=='speech':
        r=raw(s['clip']); x=r[int((s['i']-0.012)*SR):int((s['o']+0.012)*SR)].copy(); place(voice,fade(x,0.012,0.012),s['t']-0.012)
    elif s['aud']=='amb':
        r=raw(s['clip']); x=r[int(s['i']*SR):int(s['o']*SR)].copy(); place(amb,fade(x,0.03,0.03),s['t'],-4)
    else:
        broll_regions.append((s['t'],s['t']+d,s))
        if s['aud']=='press' and s['clip']=='GH017302':
            r=raw(s['clip']); x=r[int(s['i']*SR):int((s['i']+d)*SR)].copy(); place(amb,fade(x,0.05,0.05),s['t'],-9)
# SFX beds for silent B-roll
GR=load(X+'823.mp3'); SP=load(X+'824.mp3'); HY=load(X+'849.mp3'); HM=load(X+'833.mp3'); MACH=load(X+'803.mp3',10,60)
for a,b,s in broll_regions:
    d=b-a
    if s['aud']=='grind':
        x=np.tile(GR,int(d/3.8)+2)[:int(d*SR)].copy(); place(sfx,fade(x,0.06,0.10),a,-9); place(sfx,SP.copy(),a+0.3,-12)
    elif s['aud']=='press' and s['clip']!='GH017302':
        x=MACH[:int(d*SR)].copy(); place(sfx,fade(x,0.1,0.1),a,-14)
        place(sfx,fade(HY[:int(min(d,4)*SR)].copy(),0.02,0.3),a+0.2,-12); place(sfx,HM.copy(),a+d*0.6,-14)
# transitions & UI sounds
def S(n): return load(L+'sfx/'+n)
WH=[S('whoosh-1.wav'),S('whoosh-2.wav'),S('whoosh-3.wav')]; k=0
for i in range(1,len(EDL)):
    if EDL[i]['clip']!=EDL[i-1]['clip']: place(sfx,WH[k%3].copy(),EDL[i]['t']-0.18,-17); k+=1
P=json.load(open('phrases.json'))
cues=[(1.10,'cinematic-cine-hit.wav',-15),(0.30,'tech-digital-whoosh.wav',-22),
 (11.55,'tech-digital-whoosh.wav',-19),(11.66,'pop-2.wav',-18),(14.25,'click-1.wav',-16),
 (31.17,'tick-1.wav',-12),(31.95,'tick-1.wav',-12),(32.57,'tick-1.wav',-12),(33.0,'pop-3.wav',-14),
 (68.6,'pop-1.wav',-18),(77.8,'pop-1.wav',-18),(83.38,'whoosh-cine.wav',-18),
 (83.45,'click-1.wav',-17),(84.07,'click-1.wav',-17),(85.0,'click-1.wav',-17),(85.74,'click-1.wav',-17),
 (88.50,'ding-1.wav',-17),(91.0,'tech-ui-confirm.wav',-16),(96.45,'pop-2.wav',-18),
 (116.4,'tech-ui-confirm.wav',-15),(119.55,'pop-1.wav',-18),(124.8,'whoosh-2.wav',-18),(126.56,'click-1.wav',-10),(126.62,'pop-3.wav',-15)]
for t0,lbl in [(17.15,1),(33.70,2),(47.83,3),(97.78,4)]: cues+=[(t0-0.05,'whoosh-cine.wav',-17),(t0+0.05,'impact-2.wav',-21)]
for t0,f,g in cues: place(sfx,S(f),t0,g)
# music: lower under speech, up on B-roll
MUS=load(L+'music/cyberpunk-city.mp3'); MUS=np.tile(MUS,2)[:N]
env=np.full(N,db(-25),np.float32)
for a,b,s in broll_regions:
    i0,i1=int(a*SR),int(b*SR); env[i0:i1]=db(-16)
env=np.convolve(env,np.ones(int(0.25*SR))/int(0.25*SR),mode='same').astype(np.float32)
env[:int(0.5*SR)]*=np.linspace(0,1,int(0.5*SR)); tail=int(TOT*SR)
env[tail-int(1.0*SR):tail]*=np.linspace(1,0,int(1.0*SR)); env[tail:]=0
# voice processing: light compression via ffmpeg, then mix
voice.tofile('voice.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','voice.f32','-af',
 'highpass=f=80,lowpass=f=14000,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=3,alimiter=limit=0.9','-f','f32le','voice_p.f32'],check=True)
vp=np.fromfile('voice_p.f32',np.float32); vp=np.pad(vp,(0,max(0,N-len(vp))))[:N]
# sidechain duck of music + ambience under voice
ve=np.convolve(np.abs(vp),np.ones(int(0.2*SR))/int(0.2*SR),mode='same'); duck=1-0.5*np.clip(ve/0.05,0,1)
mix=vp+MUS*env*duck+amb*duck+sfx
mix=mix[:int(TOT*SR)]
st=np.stack([mix,mix],1).astype(np.float32); st.tofile('mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','mix.f32','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','pcm_s16le','mix.wav'],check=True)
print('done',TOT)
