import numpy as np, scipy.signal as ss, scipy.io.wavfile as wf
SR=48000; BPM=75; beat=60/BPM; bar=4*beat; NB=10; T=NB*bar+3.0
n=int(T*SR); L=np.zeros(n); R=np.zeros(n)
def hz(m): return 440*2**((m-69)/12)
# C maj: Cmaj7 Am7 Fmaj7 G6 | Cmaj7 Em7 Fmaj7 Gsus | Am7 Fmaj9 -> end Cadd9
chords=[[48,55,64,71],[45,52,60,67],[41,48,57,64],[43,50,59,64],[48,55,64,71],[40,47,55,62],[41,48,57,64],[43,50,55,62],[45,52,60,67],[41,48,55,64]]
endc=[36,48,55,62,64]
rng=np.random.default_rng(3)
def add(sig,start,pan=0.0):
    i=int(start*SR); sig=sig[:n-i]
    L[i:i+len(sig)]+=sig*np.sqrt((1-pan)/2); R[i:i+len(sig)]+=sig*np.sqrt((1+pan)/2)
def pad(m,start,dur):
    t=np.arange(int((dur+1.5)*SR))/SR; f=hz(m)
    s=sum(np.sin(2*np.pi*f*(1+d)*t+rng.uniform(0,6)) for d in(-0.003,0,0.003))/3
    env=np.minimum(t/1.2,1)*np.where(t<dur,1,np.exp(-(t-dur)/0.5))
    return s*env
def pluck(m,start,vel):
    t=np.arange(int(3*SR))/SR; f=hz(m)
    s=np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t)*np.exp(-t*3)+0.1*np.sin(6*np.pi*f*t)*np.exp(-t*5)
    env=np.minimum(t/0.006,1)*np.exp(-t*1.6)
    add(s*env*vel,start,rng.uniform(-0.4,0.4))
for b in range(NB+1):
    st=b*bar; ch=chords[b] if b<NB else endc; dur=bar if b<NB else 3.0
    for k,m in enumerate(ch[1:]): add(pad(m,st,dur)*0.05,st,(k-1)*0.3)
    # soft bass
    t=np.arange(int((dur+1)*SR))/SR; add(np.sin(2*np.pi*hz(ch[0]-12 if ch[0]>40 else ch[0])*t)*np.minimum(t/0.3,1)*np.exp(-t*0.35)*0.10,st)
    if b<NB:
        arp=[ch[1]+12,ch[2]+12,ch[3]+12,ch[2]+12,ch[1]+24,ch[3]+12,ch[2]+12,ch[3]+12]
        for k,m in enumerate(arp): pluck(m,st+k*beat/2,0.05 if k else 0.06)
    else:
        for k,m in enumerate([72,76,79,84]): pluck(m,st+k*0.25,0.05)
x=np.stack([L,R],1)
# simple reverb
ir_t=np.arange(int(2.2*SR))/SR; ir=rng.standard_normal((len(ir_t),2))*np.exp(-ir_t*3)[:,None]*0.02
wet=np.stack([ss.fftconvolve(x[:,c],ir[:,c])[:n] for c in range(2)],1)
b_,a_=ss.butter(2,4500/(SR/2)); y=ss.lfilter(b_,a_,x+wet*0.6,axis=0)
fade=int(2.5*SR); y[-fade:]*=np.linspace(1,0,fade)[:,None]
y/=np.abs(y).max()*1.1
wf.write('music.wav',SR,(y*32767).astype(np.int16))
print('bar',bar,'len',T)
