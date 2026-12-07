# Synthesised foley for the collage (no matching sounds in the Drive SFX folder): paper tear, pen scratch,
# rubber-stamp thud, pushpin click, clock tick, film-projector rattle. Deterministic (seeded), 48 kHz stereo wav.
import numpy as np,wave
SR=48000;R=np.random.RandomState(3)
def save(n,x):
    x=x/ (np.abs(x).max()+1e-9)*0.9;st=np.stack([x,np.roll(x,int(SR*0.0004))],1)
    w=wave.open(f'foley/{n}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
def env(n,a,d):t=np.arange(n)/SR;return np.minimum(t/a,1)*np.exp(-t/d)
def bp(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X[(f<lo)|(f>hi)]=0;return np.fft.irfft(X,len(x))
# paper tear: dense crackle bursts with a rising, then falling band
n=int(SR*0.75);x=np.zeros(n)
for i in range(1400):
    p=int(R.rand()**0.8*n*0.9);L=R.randint(20,260);x[p:p+L]+=R.randn(L)*np.hanning(L)*(0.3+R.rand())
x=bp(x,900,9000)*np.concatenate([np.linspace(0.3,1,int(n*0.6)),np.linspace(1,0,n-int(n*0.6))]);save('tear',x)
# pen scratch: noisy strokes with a writing rhythm
n=int(SR*0.6);t=np.arange(n)/SR;x=bp(R.randn(n),2500,9000)*(0.5+0.5*np.abs(np.sin(2*np.pi*7*t)))*env(n,0.02,0.5);save('pen',x)
# stamp: low thump + wooden knock + short rubber slap
n=int(SR*0.5);t=np.arange(n)/SR;x=np.sin(2*np.pi*(70+60*np.exp(-t*30))*t)*env(n,0.002,0.09)*1.2+bp(R.randn(n),300,2500)*env(n,0.001,0.025)*0.8
x+=np.sin(2*np.pi*420*t)*env(n,0.001,0.03)*0.3;save('stamp',x)
# pushpin: tiny click + small thud
n=int(SR*0.18);t=np.arange(n)/SR;x=bp(R.randn(n),3000,12000)*env(n,0.0005,0.006)+np.sin(2*np.pi*180*t)*env(n,0.001,0.03)*0.5;save('pin',x)
# clock tick
n=int(SR*0.12);t=np.arange(n)/SR;x=bp(R.randn(n),2000,8000)*env(n,0.0003,0.004)+np.sin(2*np.pi*2400*t)*env(n,0.0005,0.012)*0.4;save('tick',x)
# projector: 24 fps shutter rattle, 2 s
n=int(SR*2.0);t=np.arange(n)/SR;cl=np.zeros(n);
for k in range(int(2.0*24)):i=int(k/24*SR);L=int(SR*0.01);cl[i:i+L]+=R.randn(L)*np.hanning(L)
x=bp(cl,800,6000)+0.15*bp(R.randn(n),100,400);x*=np.minimum(1,np.minimum(t/0.2,(2.0-t)/0.4));save('projector',x)
print('ok')
