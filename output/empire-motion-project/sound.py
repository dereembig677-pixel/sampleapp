# python3 sound.py vocals.wav out.f32  -> stereo 48k float32 mix: voice + synthesized music + SFX
import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt
SR=48000; DUR=15.833; N=int(SR*DUR); rng=np.random.default_rng(3)
db=lambda x:10**(x/20)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
lp=lambda x,f: sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
hp=lambda x,f: sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
bp=lambda x,lo,hi: sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def whoosh(L,rise=.6,lo=300,hi=2600):
    n=int(L*SR); x=rng.normal(0,1,n); out=np.zeros(n); k=10
    for i in range(k):
        a,b=i*n//k,(i+1)*n//k; c=lo+(hi-lo)*np.sin(np.pi*(i+.5)/k); out[a:b]=bp(x,c*.6,c*1.6)[a:b]
    t=np.linspace(0,1,n); return out*np.where(t<rise,(t/rise)**2,((1-t)/(1-rise))**1.5)
def pop():
    n=int(.12*SR); t=np.arange(n)/SR; f=190*np.exp(-t*20)+80
    return lp(np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.03)+lp(rng.normal(0,1,n),2000)*env(n,.0005,.005)*.3,3000)
def click():
    n=int(.05*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1900*t)*env(n,.0005,.006)+bp(rng.normal(0,1,n),3000,8000)*env(n,.0003,.003)*.5
def chime(fs=(1318.5,1975.5)):
    n=int(.9*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for j,f in enumerate(fs):
        i=int(j*.06*SR); m=n-i; s[i:]+=(np.sin(2*np.pi*f*t[:m])+.25*np.sin(2*np.pi*2*f*t[:m]))*env(m,.003,.25)
    return s
def boom():
    n=int(1.2*SR); t=np.arange(n)/SR; f=48+60*np.exp(-t*12)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.003,.35)+lp(rng.normal(0,1,n),400)*env(n,.001,.08)*.4
def riser(L):
    n=int(L*SR); t=np.linspace(0,1,n); x=rng.normal(0,1,n); out=np.zeros(n); k=12
    for i in range(k):
        a,b=i*n//k,(i+1)*n//k; c=400+3000*(i/k)**2; out[a:b]=bp(x,c*.7,c*1.4)[a:b]
    return out*t**2
sfx=np.zeros(N)
def put(t,s,lv):
    i=int(t*SR); s=s/np.max(np.abs(s))*db(lv); m=min(len(s),N-i); sfx[i:i+m]+=s[:m]
cues=[(0.0,whoosh(.45,.35,500,3000),-20),(0.85,whoosh(.7,.4,200,1400),-16),(2.08,whoosh(.9,.5,150,900),-17),
 *[(2.6+i*.07,chime((1567.98+i*90,)),-30) for i in range(7)],
 (4.0,riser(.4),-20),(4.36,whoosh(.35,.2,400,3200),-15),
 *[(t,pop(),-14) for t in (4.60,5.56,6.60,7.14,8.10)],*[(t+.02,click(),-24) for t in (4.60,5.56,6.60,7.14,8.10)],
 (8.95,riser(.38),-19),(9.33,boom(),-9),(9.33,click(),-18),
 *[(10.05+k*.08,click(),-28) for k in range(10)],(10.05,whoosh(.9,.5,300,1800),-20),
 (11.45,whoosh(.4,.4,600,2600),-22),*[(12.12+k*.08,click(),-28) for k in range(12)],(12.12,whoosh(1.0,.5,300,2400),-19),
 (13.6,whoosh(.4,.5,300,2000),-18),(14.9,chime((987.77,1318.5,1975.5)),-19),(15.12,whoosh(.5,.6,1500,5000),-26)]
for t,s,lv in cues: put(t,s,lv)
# music: airy pad (light section) -> pulse + sub (dark section), ~100 BPM
t=np.arange(N)/SR; mus=np.zeros(N)
ch=[[220,277.2,329.6,415.3],[185,233.1,277.2,370],[146.8,220,277.2,329.6],[164.8,207.7,246.9,329.6]]
for ci in range(9):
    a=int(ci*1.8*SR);b=min(int((ci*1.8+2.1)*SR),N)
    if a>=N:break
    tt=t[a:b]-ci*1.8; e=np.minimum(tt/.35,1)*np.clip((2.1-tt)/.4,0,1)
    for f in ch[ci%4]:
        for h,g in [(1,1),(2,.3),(3,.1)]: mus[a:b]+=g*np.sin(2*np.pi*f*h*tt*(1+.003*np.sin(tt*2.3)))*e
mus=lp(mus,1600)*.12
beat=60/100
for k in range(int(DUR/beat)+1):
    bt=k*beat
    if bt<9.33: continue
    i=int(bt*SR);n=int(.3*SR);tt=np.arange(n)/SR
    kk=np.sin(2*np.pi*np.cumsum(45+80*np.exp(-tt*28))/SR)*env(n,.002,.12)
    m=min(n,N-i);mus[i:i+m]+=kk[:m]*.55
    j=int((bt+beat/2)*SR); hh=hp(rng.normal(0,1,int(.04*SR)),7000)*env(int(.04*SR),.0005,.01)*.12
    m=min(len(hh),N-j);
    if m>0: mus[j:j+m]+=hh[:m]
mus=mus/np.max(np.abs(mus))
# voice
v=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
v=np.frombuffer(v,np.float32)[:N]; v=np.pad(v,(0,N-len(v)))
rms=lambda a: np.sqrt(np.mean(a**2))+1e-9
mus*=rms(v)/rms(mus)*db(-17)
fade=np.ones(N); fl=int(.35*SR); fade[-fl:]=np.linspace(1,0,fl)
mix=(v+sfx*rms(v)/0.1*0.1*1.0+mus)*fade
mix=np.stack([mix,mix],1).astype(np.float32)
open(sys.argv[2],'wb').write(mix.tobytes()); print('peak',float(np.max(np.abs(mix))))
