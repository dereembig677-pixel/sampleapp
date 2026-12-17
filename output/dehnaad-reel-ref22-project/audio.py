"""Sound design for the reference-22 style: quiet synthesized pad bed, two sub-bass impacts,
light whooshes on stickers/transitions, a paper rip on the torn strip. Everything synthesized here
(no third-party samples, so no licensing questions)."""
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, subprocess
S='/tmp/claude-0/s/175998105372/scratchpad/'
SR=48000; DUR=37.9; N=int(SR*DUR)
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def place(buf,x,t0,g=1.0):
    i=int(t0*SR); j=min(len(buf),i+len(x)); buf[i:j]+=x[:j-i]*g
def bp(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x)

def whoosh(d=0.45,f0=300,f1=4000,peak=0.6):
    n=rng.standard_normal(int(SR*d)); out=np.zeros_like(n); seg=256
    tt=np.linspace(0,1,len(n))
    fc=f0*(f1/f0)**tt
    for i in range(0,len(n),seg):
        c=fc[i]; out[i:i+seg]=bp(n[max(0,i-2048):i+seg],c*0.7,min(c*1.4,20000))[-len(n[i:i+seg]):]
    env=np.where(tt<peak,(tt/peak)**2,((1-tt)/(1-peak))**1.5)
    return out*env/ (np.abs(out).max()+1e-9)
def boom(d=1.1):
    tt=t_(d); f=55*np.exp(-tt*2.2)+30
    ph=2*np.pi*np.cumsum(f)/SR; s=np.sin(ph)*np.exp(-tt*3.2)
    click=hp(rng.standard_normal(len(tt)),2000)*np.exp(-tt*120)*0.5
    return (s+click)/1.2
def rip(d=0.32):
    tt=t_(d); n=hp(rng.standard_normal(len(tt)),1500)
    crackle=(rng.random(len(tt))<0.02)*rng.standard_normal(len(tt))*3
    env=np.exp(-tt*6)*(1+0.6*np.sin(2*np.pi*38*tt))
    x=(n*0.6+hp(crackle,800))*env; return x/np.abs(x).max()
def zap(d=0.16):
    tt=t_(d); f=1800*np.exp(-tt*18)+200
    s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-tt*14)
    s+=hp(rng.standard_normal(len(tt)),3000)*np.exp(-tt*30)*0.6
    return lp(s,9000)/1.5
def shimmer(d=0.9):
    tt=t_(d); x=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*(3+k)) for k,f in enumerate([1568,2093,2637,3136]))
    return x/4*np.minimum(1,tt/0.01)
def swell(d=0.6):
    x=whoosh(d,150,2500,0.85); return x

sfx=np.zeros(N)
place(sfx,whoosh(0.5,250,3500,0.55),1.68,0.30)   # sparkle sticker burst
place(sfx,whoosh(0.42,500,6000,0.5),6.16,0.22)    # light leak
place(sfx,boom(),10.56,0.85)                      # IMPACT 1: the accountant's "not 24/7" -> software
place(sfx,zap(),10.69,0.25)                       # inverted glitch frame
place(sfx,whoosh(0.5,250,3500,0.55),10.95,0.28)  # brand sticker
place(sfx,shimmer(),12.24,0.10)                   # logo spins in
place(sfx,swell(0.55),14.08,0.26)                 # blur -> white -> app
place(sfx,whoosh(0.25,600,7000,0.5),17.61,0.14)   # app whip
place(sfx,whoosh(0.25,600,7000,0.5),21.09,0.14)
for t0 in (18.58,19.36,21.38): place(sfx,whoosh(0.3,400,5000,0.6),t0,0.12)  # diamonds
place(sfx,zap(0.2),23.30,0.22)                    # rgb split back
place(sfx,swell(0.4),28.84,0.24)                  # glow bloom
place(sfx,rip(),30.38,0.22)                       # torn paper strip
place(sfx,boom(),31.36,0.75)                      # IMPACT 2: punch-in "no more questions"
place(sfx,whoosh(0.6,200,2500,0.6),33.62,0.20)    # fog
place(sfx,shimmer(0.7),35.86,0.08)                # CTA badge

# quiet pad bed: warm chords, slow, no beat
def pad(freqs,d):
    tt=t_(d); x=np.zeros(len(tt))
    for f in freqs:
        for det in (-0.3,0.3):
            x+=sg.sawtooth(2*np.pi*(f+det)*tt)*0.5
    x=lp(x,900); env=np.minimum(1,tt/0.8)*np.minimum(1,(d-tt)/0.8)
    return x*env
chords=[[110,164.8,220,261.6],[87.3,130.8,174.6,220],[130.8,196,261.6,329.6],[98,146.8,196,246.9]]
music=np.zeros(N); cd=5.0; k=0; t0=0.0
while t0<DUR:
    place(music,pad(chords[k%4],cd+0.8),t0,1.0); t0+=cd; k+=1
music=music/np.abs(music).max()
music*=np.minimum(1,np.arange(N)/SR/1.0)*np.clip((DUR-np.arange(N)/SR)/1.2,0,1)

# voice
subprocess.run(['ffmpeg','-v','error','-y','-i',S+'src/raw.mp4','-vn','-ac','1','-ar',str(SR),S+'work/voice.wav'])
_,v=w.read(S+'work/voice.wav'); v=v.astype(np.float64)/32768
voice=np.zeros(N); voice[:min(N,len(v))]=v[:N]
voice=hp(voice,70)
def rms(x): return np.sqrt(np.mean(x**2)+1e-12)
vr=rms(voice[voice!=0])
music*=vr*10**(-19/20)/rms(music)   # bed ~19 dB under the voice
sfx_g=sfx*vr*3.0
mix=voice+music+sfx_g
st=np.stack([mix,mix],1)
w.write(S+'work/mix_pre.wav',SR,(st/np.abs(st).max()*0.8*32767).astype(np.int16))
