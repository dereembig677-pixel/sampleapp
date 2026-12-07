# Sound design + mix for "Who Owns You?" v2. Usage: python3 mix.py <voice.wav> <sfx_dir> <out.wav>
import subprocess,sys,numpy as np
SR=48000;DUR=69.1
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
voice=load(sys.argv[1]);D=sys.argv[2]
N=int(DUR*SR);fx=np.zeros((N,2),np.float32)
def put(name,start,vol,fade_out=None,maxlen=None):
    a=load(f'{D}/{name}')*vol
    if start<0:a=a[int(-start*SR):];start=0
    if maxlen:a=a[:int(maxlen*SR)]
    if fade_out:n=int(fade_out*SR);a[-n:]*=np.linspace(1,0,n)[:,None]
    i=int(start*SR);a=a[:max(0,N-i)];fx[i:i+len(a)]+=a
cuts=[1.75,5.45,9.38,13.7,16.7,23.2,28.8,30.5,32.1,36.25,40.45,45.7,53.45,60.15,66.9]
for c in cuts:put('whoosh.mp3',c-0.35,0.28)
for c in [0.0,1.62,8.15,9.70,10.10,11.90,16.15,19.0,20.45,21.62,22.25,33.14,33.82,34.48,35.42,38.9,43.1,44.05,49.55,50.35,52.1,54.38]:
    put('paper_flip.mp3',c-0.05,0.55)
for c in [63.3,64.7,67.2]:put('shutter.mp3',c,0.35)
put('boom_spooky.mp3',-0.2,0.38,fade_out=3,maxlen=5)
put('boom_cinematic.mp3',6.74,0.32,fade_out=2,maxlen=4)
put('hit1.mp3',14.08-2.45,0.42)
put('riser_hit.mp3',21.70-1.70,0.32)
put('boom_spooky.mp3',23.56-0.2,0.26,fade_out=2,maxlen=4)
put('downer.wav',38.6,0.30,fade_out=2.5,maxlen=7)
put('sd_elements.mp3',45.18-4.0,0.20,fade_out=1.5,maxlen=5.5)
put('riser_masterclass.mp3',52.2-8.05,0.18,fade_out=1.0,maxlen=8.3)
put('boom_cinematic.mp3',52.2,0.45,fade_out=2.5,maxlen=4.5)
put('boom_bright.mp3',54.58,0.22,fade_out=1.5,maxlen=3)
put('riser_hit.mp3',64.22-1.70,0.26)
put('boom_cinematic.mp3',67.35,0.35,fade_out=1.5,maxlen=1.75)
# music bed, ducked under the voice
bed=load(f'{D}/bed_lurking.mp3')[:N]*0.40
fi=int(1.0*SR);bed[:fi]*=np.linspace(0,1,fi)[:,None];fo=int(1.5*SR);bed[-fo:]*=np.linspace(1,0,fo)[:,None]
v=voice[:N];v=np.pad(v,((0,N-len(v)),(0,0)))
env=np.sqrt(np.convolve((v[:,0]**2),np.ones(4800)/4800,'same'))
duck=np.clip(1-env/0.05,0.35,1.0);duck=np.convolve(duck,np.ones(9600)/9600,'same')
mix=v+fx+bed*duck[:,None]
mix.astype(np.float32).tofile('/tmp/claude-0/s/761637860060/scratchpad/mix.f32')
print('peak',np.abs(mix).max())
