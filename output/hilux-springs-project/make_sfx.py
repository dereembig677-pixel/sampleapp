# Synthesises the few SFX used (no third-party samples): whoosh, soft tick, low hit.
import numpy as np, wave
SR=48000; D=39.5; out=np.zeros(int(SR*D))
rng=np.random.default_rng(7)
def place(sig,t,g):
    i=int(t*SR); n=min(len(sig),len(out)-i); out[i:i+n]+=sig[:n]*g
def whoosh(dur=0.7):
    n=int(SR*dur); noise=rng.standard_normal(n); t=np.arange(n)/SR
    # sweeping one-pole lowpass
    y=np.zeros(n); a_prev=0
    for k in range(n):
        fc=300+2600*np.sin(np.pi*k/n)**2; a=np.exp(-2*np.pi*fc/SR); a_prev=(1-a)*noise[k]+a*a_prev; y[k]=a_prev
    env=np.sin(np.pi*t/dur)**2; return y*env/np.abs(y).max()
def tick():
    n=int(SR*0.06); t=np.arange(n)/SR
    return (np.sin(2*np.pi*2200*t)*0.6+rng.standard_normal(n)*0.4)*np.exp(-t*90)
def hit():
    n=int(SR*1.2); t=np.arange(n)/SR; f=55*np.exp(-t*1.5)+38
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2)+rng.standard_normal(n)*np.exp(-t*30)*0.15
place(whoosh(0.45),1.30,0.16)          # cut to spring B-roll in the hook
place(tick(),2.17,0.12)
place(whoosh(0.45),2.72,0.14)          # back to the road
place(whoosh(0.8),4.45,0.35)          # truck passes the camera
for c in [6.2,7.6,9.0,10.4,11.4]: place(tick(),c,0.18)   # spring close-up cuts
place(whoosh(0.5),12.75,0.22)         # into the road test
place(hit(),30.7,0.55)                # smoke burst
place(whoosh(0.9),33.6,0.2)           # into the end card
place(whoosh(0.5),35.15,0.12)         # buttons appear
for c in [35.95,36.65,37.35]: place(tick(),c,0.30)   # like / subscribe / bell taps
def ding():
    n=int(SR*0.9); t=np.arange(n)/SR
    return (np.sin(2*np.pi*1320*t)+0.5*np.sin(2*np.pi*1980*t)+0.25*np.sin(2*np.pi*2640*t))*np.exp(-t*5)
place(ding(),37.40,0.10)              # soft bell
w=wave.open('audio/sfx.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes()); w.close()
