# synthesised score + SFX for the Persian intro (no samples, no licences needed)
import numpy as np, wave, sys
SR=48000; DUR=11.1; N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(d*SR))/SR
def add(sig,at,gain=1.0,pan=0.0):
    i=int(at*SR); n=min(len(sig),N-i)
    if n<=0: return
    L[i:i+n]+=sig[:n]*gain*np.sqrt((1-pan)/2)*1.414; R[i:i+n]+=sig[:n]*gain*np.sqrt((1+pan)/2)*1.414
def lp(x,a):  # one-pole lowpass, a in 0..1 (array or scalar)
    y=np.zeros_like(x); s=0.0; a=np.broadcast_to(a,x.shape)
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def env(n,att,rel): e=np.ones(n); a=int(att*SR); r=int(rel*SR); e[:a]=np.linspace(0,1,a) if a else 1; e[n-r:]*=np.linspace(1,0,r) if r else 1; return e
noise=lambda d: rng.standard_normal(int(d*SR))
mtof=lambda m: 440*2**((m-69)/12)
# --- dark pad 0..2.9
t=t_(3.0); pad=sum(np.sin(2*np.pi*mtof(m)*t+np.sin(2*np.pi*.3*t)*k) for m,k in [(45,0),(52,.3),(57,.2),(60,.1)])/4
add(pad*env(len(t),1.0,.5),0,0.22)
# --- typing ticks during write-on
for k,tt in enumerate(np.arange(.27,1.28,.067)+rng.uniform(-.012,.012,16)):
    c=noise(.03)*np.exp(-t_(.03)*260); c=c-lp(c,.25); add(c,tt,0.22,rng.uniform(-.3,.3))
# ball shimmer
t=t_(1.2); add(np.sin(2*np.pi*1760*t)*np.exp(-t*4)*.5+np.sin(2*np.pi*2637*t)*np.exp(-t*6)*.3,.18,0.10)
# --- riser 1.9..2.7 + whoosh pass
d=.85; t=t_(d); a=.02+.5*(t/d)**2; add(lp(noise(d),a)*(t/d)**2,1.85,0.45)
def whoosh(d,peak,lo=.03,hi=.45):
    t=t_(d); sh=np.exp(-((t-peak)/(d*.22))**2); return lp(noise(d),lo+(hi-lo)*sh)*sh
add(whoosh(.7,.35),2.35,0.6,.5)   # ball exits right
add(whoosh(.8,.3),2.55,0.75,-.5)  # stripes enter from left
# stripe land thump
def kick(f0=150,f1=45,d=.45,dec=9):
    t=t_(d); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*30))/SR; return np.sin(ph)*np.exp(-t*dec)
add(kick(120,40,.8,5),2.9,0.8)
# --- tension pulse 3.0..4.75 (120 bpm 8ths)
for i,tt in enumerate(np.arange(3.0,4.7,.25)):
    h=noise(.05)*np.exp(-t_(.05)*120); h=h-lp(h,.5); add(h,tt,0.12 if i%2 else 0.18,.2)
    t=t_(.25); add(np.sin(2*np.pi*55*t)*np.exp(-t*10),tt,0.25)
# --- ball wipe whoosh + impact into the car scene
add(whoosh(.55,.4,.03,.6),4.6,0.7,.4)
add(kick(160,38,1.2,3.5),5.08,1.0)
t=t_(1.0); add(lp(noise(1.0),.15)*np.exp(-t*5),5.08,0.5)
# tyre screech 5.15..6.6
d=1.5; t=t_(d); car=np.sin(2*np.pi*(2300*t+90*np.sin(2*np.pi*7*t)))*0.5+lp(noise(d),.35)*0.6
car*=np.minimum(1,t/.08)*np.exp(-np.maximum(0,t-.6)*3.5); add(car,5.15,0.16,-.2)
add(whoosh(.6,.3,.02,.3),5.3,0.4)   # title drop
add(whoosh(.7,.3,.05,.5),6.1,0.25,-.4)  # script write-on
# --- beat 5.1..11.1 (100 bpm)
bpm=100; beat=60/bpm; start=5.08
chords=[[57,60,64],[53,57,60],[48,55,64],[55,59,62]]
for b in range(int((DUR-start)/beat)+1):
    tt=start+b*beat
    if b%4 in (0,2): add(kick(),tt,0.9)
    if b%4 in (1,3):
        s=noise(.25)*np.exp(-t_(.25)*22); s=s-lp(s,.2); add(s,tt,0.33)
    for hh in (0,.5):
        h=noise(.04)*np.exp(-t_(.04)*140); h=h-lp(h,.6); add(h,tt+hh*beat,0.09,.3)
    if b%2==0:
        ch=chords[(b//2)%4]; t=t_(beat*2)
        p=sum(np.sin(2*np.pi*mtof(m)*t)+.3*np.sin(4*np.pi*mtof(m)*t) for m in ch)/3
        add(p*env(len(t),.05,.4),tt,0.12)
        add(np.sin(2*np.pi*mtof(ch[0]-24)*t)*env(len(t),.01,.3),tt,0.28)
# fade out
f=int(.5*SR); L[-f:]*=np.linspace(1,0,f); R[-f:]*=np.linspace(1,0,f)
st=np.stack([L,R],1); st/=np.abs(st).max()*1.05
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())
