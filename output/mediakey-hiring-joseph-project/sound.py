import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt
SR=48000; DUR=15.58; N=int(SR*DUR); rng=np.random.default_rng(7)
def db(x): return 10**(x/20)
def env(n,a,d): t=np.arange(n)/SR; e=np.minimum(t/a,1)*np.exp(-t/d); return e
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def pop():  # dull "swallow" pop
    n=int(.12*SR); t=np.arange(n)/SR; f=170*np.exp(-t*18)+70
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.035); s+=lp(rng.normal(0,1,n),1800)*env(n,.0005,.006)*.25
    return lp(s,2500)
def whoosh(L,rise=.6):  # filtered noise with moving band
    n=int(L*SR); x=rng.normal(0,1,n); out=np.zeros(n); k=8
    for i in range(k):
        a,b=i*n//k,(i+1)*n//k; c=300+2200*np.sin(np.pi*(i+.5)/k); out[a:b]=bp(x,c*.6,c*1.6)[a:b]
    t=np.linspace(0,1,n); e=np.where(t<rise,(t/rise)**2,((1-t)/(1-rise))**1.5); return out*e
def chime():
    n=int(.6*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for f,o in [(1318.5,0),(1760,.09)]:
        i=int(o*SR); m=n-i; tt=t[:m]; s[i:]+=(np.sin(2*np.pi*f*tt)+.3*np.sin(2*np.pi*2*f*tt))*env(m,.003,.18)
    return s
def tick(): n=int(.012*SR); return bp(rng.normal(0,1,n),2500,6000)*env(n,.0005,.003)
def lock():
    n=int(.08*SR); t=np.arange(n)/SR; s=np.sin(2*np.pi*420*t)*env(n,.001,.012)+bp(rng.normal(0,1,n),1500,5000)*env(n,.0003,.004)*.6
    return s
sfx=np.zeros(N)
def put(t,s,lv):
    i=int(t*SR); s=s/np.max(np.abs(s))*db(lv); m=min(len(s),N-i); sfx[i:i+m]+=s[:m]
cues=[(0.0,pop(),-8),(0.44,pop(),-10),(1.56,pop(),-10),(3.70,whoosh(.35,.5),-15),(3.72,pop(),-10),
 *[(3.92+k*.1,tick(),-20) for k in range(5)],(4.36,pop(),-11),(5.12,pop(),-11),(6.29,whoosh(.3,.55),-13),
 (7.38,pop(),-12),(7.58,chime(),-14),(8.12,pop(),-12),(8.92,pop(),-12),(10.25,whoosh(.55,.55),-10),
 (11.02,pop(),-9),(11.92,pop(),-9),(12.20,whoosh(.4,.4),-12),(14.34,whoosh(.3,.5),-16),(14.40,lock(),-12),(15.22,pop(),-10)]
for t,s,lv in cues: put(t,s,lv)
# music: soft pad Am-F-C-G (2 s each) + light kick; lifts at the full-screen (10.55 s)
t=np.arange(N)/SR; mus=np.zeros(N)
chords=[[220,261.6,329.6],[174.6,220,261.6],[130.8,196,261.6],[196,246.9,293.7]]
for ci in range(8):
    a,b=int(ci*2*SR),min(int((ci*2+2.2)*SR),N)
    if a>=N: break
    tt=t[a:b]-ci*2; e=np.minimum(tt/.4,1)*np.minimum((2.2-tt)/.4,1)
    for f in chords[ci%4]:
        for h,g in [(1,1),(2,.35),(3,.15)]: mus[a:b]+=g*np.sin(2*np.pi*f*h*tt*(1+.002*np.sin(tt*3)))*e
mus=lp(mus,1800)*.15
beat=60/100
for k in range(int(DUR/beat)):
    bt=k*beat; i=int(bt*SR); n=int(.25*SR); tt=np.arange(n)/SR
    kk=np.sin(2*np.pi*np.cumsum(50+90*np.exp(-tt*30))/SR)*env(n,.002,.09)*(1.0 if bt>=10.55 else .45)
    m=min(n,N-i); mus[i:i+m]+=kk[:m]*.5
mus=mus/np.max(np.abs(mus))
# voice
v=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
v=np.frombuffer(v,np.float32)[:N]; v=np.pad(v,(0,N-len(v)))
rms=lambda x: np.sqrt(np.mean(x**2))+1e-9
mus=mus*rms(v)/rms(mus)*db(-19)            # music ~19 dB under the voice
fade=np.ones(N); fl=int(.4*SR); fade[-fl:]=np.linspace(1,0,fl); fade[:int(.05*SR)]=np.linspace(0,1,int(.05*SR))
mix=(v+sfx*rms(v)/0.1*0.1+mus)*fade
mix=np.stack([mix,mix],1).astype(np.float32)
open(sys.argv[2],'wb').write(mix.tobytes()); print('ok peak',np.max(np.abs(mix)))
