# Sound design + mix for "Who Owns You?" v4. Usage: python3 mix.py <voice.wav> <sfx_dir> <out.wav>
import subprocess,sys,numpy as np
SR=48000;DUR=70.4
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
voice=load(sys.argv[1]);D=sys.argv[2]
N=int(DUR*SR);fx=np.zeros((N,2),np.float32)
def put(name,start,vol,fade_out=None,maxlen=None):
    a=load(name if name.startswith('foley/') else f'{D}/{name}')*vol
    if start<0:a=a[int(-start*SR):];start=0
    if maxlen:a=a[:int(maxlen*SR)]
    if fade_out:n=int(fade_out*SR);a[-n:]*=np.linspace(1,0,n)[:,None]
    i=int(start*SR);a=a[:max(0,N-i)];fx[i:i+len(a)]+=a
# v4 sound design follows the camera rig in index.html
whips=[1.75,13.7,16.7,30.5,36.25,40.45,53.45,66.9]          # whip pans (peak mid-move)
for c in whips:put('whoosh.mp3',c-0.45,0.34)
for c in [5.45,23.2,32.1,60.15]:                             # paper tears
    put('paper_flip.mp3',c-0.15,0.75);put('whoosh.mp3',c-0.5,0.12)
for c in [28.8,45.7]:put('whoosh.mp3',c-0.5,0.30)            # push-throughs
put('shutter.mp3',8.10,0.30);put('whoosh.mp3',8.75,0.26)    # polaroid flies in, camera pushes into it
for c in [0.0,1.62,2.42,5.46,8.15,12.8,14.68,15.28,16.15,16.74,21.70,22.30,
          38.96,43.18,44.0,49.62,50.40]:                 # paper scraps / slips / ribbons
    put('paper_flip.mp3',c-0.05,0.5)
for c in [15.95,16.15,16.35,28.95,29.15,29.35]:put('paper_flip.mp3',c,0.30,maxlen=0.25)   # flip-book
for c in [4.26,52.16,52.80]:put('paper_flip.mp3',c,0.18,maxlen=0.4)   # pen writing on paper / book
for c in [33.18,33.86,34.52,35.46]:put('foley/pin.wav',c-0.02,0.45)                      # pushpins
for c in [24.2,38.6,55.3,56.1,62.7,39.7,48.95]:put('whoosh.mp3',c-0.25,0.16)            # objects enter / hourglass turns
for c in [11.34,45.32,67.49]:put('boom_cinematic.mp3',c-0.05,0.30,fade_out=1.0,maxlen=1.6)  # stamps
for c in [63.3,64.7]:put('shutter.mp3',c,0.30)
put('boom_spooky.mp3',-0.2,0.38,fade_out=3,maxlen=5)
put('boom_cinematic.mp3',6.74,0.32,fade_out=2,maxlen=4)
put('hit1.mp3',14.14-2.45,0.42)
put('riser_hit.mp3',21.70-1.70,0.32)
put('boom_spooky.mp3',23.56-0.2,0.26,fade_out=2,maxlen=4)
put('downer.wav',38.6,0.30,fade_out=2.5,maxlen=7)
put('sd_elements.mp3',45.18-4.0,0.18,fade_out=1.5,maxlen=5.5)
put('riser_masterclass.mp3',52.2-8.05,0.18,fade_out=1.0,maxlen=8.3)
put('boom_cinematic.mp3',52.2,0.45,fade_out=2.5,maxlen=4.5)
put('boom_bright.mp3',54.58,0.22,fade_out=1.5,maxlen=3)
put('riser_hit.mp3',64.22-1.70,0.26)
# v6 synthesised foley (foley.py)
for c in [5.45,23.2,32.1,60.15]:put('foley/tear.wav',c-0.14,0.55)
for c in [4.26,4.62,12.9,27.05,52.16,52.80,53.2,58.5]:put('foley/pen.wav',c,0.22,maxlen=0.45)
for c in [0.0,11.34,14.14,45.32,67.49]:put('foley/stamp.wav',max(0,c-0.02),0.65)
for c in [63,64,65,66]:put('foley/tick.wav',c,0.35)
put('foley/projector.wav',16.75,0.16)
for c in [9.62,15.25,37.25]:put('paper_flip.mp3',c,0.4)
# music bed, ducked under the voice
bed=load(f'{D}/bed_lurking.mp3')[:N]*0.40
fi=int(1.0*SR);bed[:fi]*=np.linspace(0,1,fi)[:,None];fo=int(1.5*SR);bed[-fo:]*=np.linspace(1,0,fo)[:,None]
v=voice[:N];v=np.pad(v,((0,N-len(v)),(0,0)))
env=np.sqrt(np.convolve((v[:,0]**2),np.ones(4800)/4800,'same'))
duck=np.clip(1-env/0.05,0.35,1.0);duck=np.convolve(duck,np.ones(9600)/9600,'same')
mix=v+fx+bed*duck[:,None]
mix.astype(np.float32).tofile('/tmp/claude-0/s/761637860060/scratchpad/mix.f32')
print('peak',np.abs(mix).max())
