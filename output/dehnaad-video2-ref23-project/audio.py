"""Audio for the reel: the voice plus a quiet synthesized pad bed ~19 dB under it.
No sound effects (v2 correction from the user). Everything synthesized here, no third-party samples."""
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, subprocess
S='/tmp/claude-0/s/175998105372/scratchpad/'
SR=48000; DUR=33.97; N=int(SR*DUR)
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def place(buf,x,t0,g=1.0):
    i=int(t0*SR); j=min(len(buf),i+len(x)); buf[i:j]+=x[:j-i]*g
def bp(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x)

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
subprocess.run(['ffmpeg','-v','error','-y','-i',S+'src2/IMG_2301.MOV','-vn','-ac','1','-ar',str(SR),S+'w2/voice.wav'])
_,v=w.read(S+'w2/voice.wav'); v=v.astype(np.float64)/32768
voice=np.zeros(N); voice[:min(N,len(v))]=v[:N]
voice=hp(voice,70)
def rms(x): return np.sqrt(np.mean(x**2)+1e-12)
vr=rms(voice[voice!=0])
music*=vr*10**(-19/20)/rms(music)   # bed ~19 dB under the voice
mix=voice+music   # no sound effects (user correction, v2)
st=np.stack([mix,mix],1)
w.write(S+'w2/mix_pre.wav',SR,(st/np.abs(st).max()*0.8*32767).astype(np.int16))
