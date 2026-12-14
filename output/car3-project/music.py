# Synthesised beat bed for the B-roll montage (97 BPM, 16 beats) + whooshes / hits locked to the cuts
import numpy as np, json, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
SR=48000; M=json.load(open('montage.json')); BEAT=M['beat']; FPS=30
N=int(M['N']/FPS*SR)+int(1.6*SR)          # tail rings into the narration
out=np.zeros(N); rng=np.random.default_rng(3)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig));
    if i<N: out[i:j]+=g*sig[:j-i]
def kick(d=0.45):
    t=np.arange(int(d*SR))/SR; f=48+90*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*7.5)+0.25*np.exp(-t*300)*rng.normal(0,1,len(t))*0.3
def sub(d=1.6,f0=41):
    t=np.arange(int(d*SR))/SR; f=f0+30*np.exp(-t*10); return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*2.2)
def hat(d=0.06):
    t=np.arange(int(d*SR))/SR; return hp(rng.normal(0,1,len(t)),7000)*np.exp(-t*70)
def clap(d=0.28):
    t=np.arange(int(d*SR))/SR; n=bp(rng.normal(0,1,len(t)),900,3800)
    env=np.exp(-t*18)+0.6*np.exp(-np.maximum(t-0.012,0)*40)*(t>0.012)
    return n*env
def whoosh(d=0.34,peak=0.75,lo=300,hi=5000):
    n=rng.normal(0,1,int(d*SR)); t=np.arange(len(n))/len(n)
    env=np.where(t<peak,(t/peak)**2.2,np.exp(-(t-peak)*14));
    a=bp(n,lo,hi); b=bp(n,lo*2.5,hi*1.4); mix=a*(1-t)+b*t
    return mix*env
def riser(d):
    n=rng.normal(0,1,int(d*SR)); t=np.arange(len(n))/len(n); y=np.zeros_like(n)
    for k in range(8):
        s=slice(k*len(n)//8,(k+1)*len(n)//8); f=600+k*700; y[s]=bp(n,f,f*2.2)[s]
    return y*t**2.5
def pad(d):
    t=np.arange(int(d*SR))/SR; y=0
    for f,g in [(55,0.5),(82.41,0.35),(110,0.3),(130.81,0.18),(164.81,0.12)]:
        y=y+g*(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.004*t))
    env=np.minimum(1,t/0.4)*np.minimum(1,(d-t)/1.2)
    return lp(np.tanh(y*0.9),900)*env
L=16*BEAT
add(pad(L+1.0),0,0.22)
add(riser(2*BEAT),0,0.30)                         # intro (2 beats) builds
for i in range(2,15):                               # groove from the drop
    add(kick(),i*BEAT,0.95)
    if i%2==1: add(clap(),i*BEAT,0.42)
    for h in (0,0.5): add(hat(),(i+h)*BEAT,0.16 if h else 0.10)
    if i in (6,10,13): add(hat(),(i+0.75)*BEAT,0.10)
add(sub(1.4,41),2*BEAT,0.9)                         # drop
add(sub(2.4,38),13*BEAT,0.95); add(kick(0.6),13*BEAT,1.0)   # final hero hit, rings out
bnd=M['bnd']; ty=M['types']
for k in range(1,len(bnd)-1):
    tc=bnd[k]/FPS; typ=ty[k]
    if typ in ('whipL','whipR','whipU'): w=whoosh(0.30,0.8); add(w,tc-0.8*0.30,0.55)
    elif typ in ('twirl','rot'): w=whoosh(0.45,0.75,180,3500); add(w,tc-0.75*0.45,0.6)
    elif typ=='punch': add(kick(0.25),tc,0.35); add(hat(0.12),tc,0.22)
w=whoosh(0.32,0.85); add(w,M['N']/FPS-0.85*0.32,0.6)   # exit whip back to the review
# gentle glue: soft clip + level
out=np.tanh(out*1.1)/np.tanh(1.1)
out*=0.5/np.max(np.abs(out))
fade=np.ones(N); tl=int(1.6*SR); fade[-tl:]=np.linspace(1,0,tl)**2; out*=fade
wf.write('montage_a.wav',SR,(out*32767).astype(np.int16)); print('audio',N/SR)
