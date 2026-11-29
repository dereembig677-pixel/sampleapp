import numpy as np, subprocess, wave
sr=48000; DUR=31.0; N=int(DUR*sr)
def load(path):
    raw=subprocess.run(['ffmpeg','-v','quiet','-i',path,'-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def env(x): h=sr//200; n=len(x)//h; return 20*np.log10(np.sqrt((x[:n*h].mean(1).reshape(n,h)**2).mean(1))+1e-9)
v=np.load('voice.npy')/32768.0
voice=np.zeros((N,2),np.float32); voice[:len(v)]=v[:N]
sfx=np.zeros((N,2),np.float32)
def place(id,t,db,mode='onset',maxlen=None):
    x=load(f'../fsfx/{id}.mp3')
    if maxlen: x=x[:int(maxlen*sr)]; f=int(0.08*sr); x[-f:]*=np.linspace(1,0,f)[:,None]
    e=env(x); off=(np.argmax(e) if mode=='peak' else int(np.argmax(e>e.max()-20)))/200
    x=x/(np.abs(x).max()+1e-9)*10**(db/20); s=int((t-off)*sr)
    if s<0: x=x[-s:]; s=0
    n=min(len(x),N-s); sfx[s:s+n]+=x[:n]
P=[(428073,0.0,-13,'onset',2.5),(157245,2.52,-11,'onset',1.6),(60013,2.50,-17,'peak',None),
   (72191,3.03,-15,'peak',None),(202530,5.23,-22,'onset',None),(253168,5.25,-20,'onset',None),
   (431588,6.36,-12,'onset',None),(2314,6.38,-24,'onset',0.35),(60013,7.03,-16,'peak',None),
   (632763,9.27,-15,'peak',None),(416777,9.30,-21,'onset',1.0),(685256,12.10,-17,'peak',None),
   (856173,12.15,-10,'onset',2.2),(243400,13.50,-16,'peak',None),(102130,14.55,-11,'onset',None),(157245,14.55,-15,'onset',1.2),
   (632763,24.10,-15,'peak',None),(428073,24.66,-17,'onset',1.6),(202530,25.10,-21,'onset',None),(367997,25.25,-20,'onset',None),(60013,29.60,-16,'peak',None)]
P+=[(253168,9.29+i*0.115,-25,'onset',None) for i in range(10)]
for i,t in enumerate([15.13,16.73,18.77,21.0,22.2]):
    P.append(([60013,72191,346373][i%3],t,-15,'peak',None)); P.append((253168,t+0.1,-21,'onset',None))
for p in P: place(*p)
mus=load('../music/m188.mp3')[int(20.0*sr):int(20.0*sr)+N]; mus=mus/np.abs(mus).max()*10**(-12/20)
# duck music under the voice (sidechain-style, smoothed)
ve=np.repeat(env(voice),sr//200)[:N]; ve=np.pad(ve,(0,N-len(ve)),constant_values=-90)
g=np.where(ve>-38,10**(-9/20),1.0); k=int(0.12*sr); g=np.convolve(np.pad(g,(k,k),'edge'),np.ones(k)/k,'same')[k:k+N]
mus*=g[:,None]; f=int(0.12*sr); mus[:f]*=np.linspace(0,1,f)[:,None]; mus[-f:]*=np.linspace(1,0,f)[:,None]
mix=voice*1.0+sfx+mus
np.clip(mix,-1,1,out=mix)
for name,arr in [('mix_raw.wav',mix),('stem_voice.wav',voice),('stem_sfx.wav',sfx),('stem_music.wav',mus)]:
    w=wave.open(name,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(arr,-1,1)*32767).astype(np.int16).tobytes()); w.close()
