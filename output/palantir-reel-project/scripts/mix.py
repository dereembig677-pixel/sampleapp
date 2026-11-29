import numpy as np, subprocess, json, wave
sr=48000; DUR=38.3; N=int(DUR*sr)
def load(path):
    raw=subprocess.run(['ffmpeg','-v','quiet','-i',path,'-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
v=np.load('voice.npy')/32768.0
mix=np.zeros((N,2),np.float32); mix[:len(v)]+=v*1.0
def env_db(x):
    h=sr//100; n=len(x)//h; return 20*np.log10(np.sqrt((x[:n*h].mean(1).reshape(n,h)**2).mean(1))+1e-9)
def place(id,t,db,mode='onset',maxlen=None,fadeout=0.15):
    x=load(f'sfxdl/{id}.mp3')
    if maxlen: x=x[:int(maxlen*sr)]; f=int(fadeout*sr); x[-f:]*=np.linspace(1,0,f)[:,None]
    e=env_db(x)
    off=(np.argmax(e) if mode=='peak' else int(np.argmax(e>e.max()-25)))/100
    x=x/ (np.abs(x).max()+1e-9) * 10**(db/20)
    s=int((t-off)*sr)
    if s<0: x=x[-s:]; s=0
    n=min(len(x),N-s); mix[s:s+n]+=x[:n]
SFX=[(772,1.00,-24,'onset',1.0),(1464,3.90,-22,'peak',None),(1492,5.73,-18,'peak',None)]
SFX+=[(3005,5.88+i*0.17,-28,'onset',None) for i in range(6)]
SFX+=[(166,7.80,-20,'peak',None),(772,8.30,-18,'onset',1.2),(168,8.92,-20,'peak',None),(788,10.68,-17,'onset',2.5),
      (3120,14.30,-24,'onset',None),(772,15.98,-22,'onset',1.0),(1492,16.62,-19,'peak',None)]
SFX+=[(3005,t,-24,'onset',None) for t in [16.78,18.90,21.22,23.61,25.14]]
SFX+=[(1464,26.93,-21,'peak',None),(166,28.13,-20,'peak',None),(3120,29.55,-24,'onset',None),(1486,32.40,-24,'peak',2.0),(168,33.77,-21,'peak',None),(788,36.44,-18,'onset',2.0)]
for s in SFX: place(*s)
# ambience bed, ducked under speech
bed=load('sfxdl/1177.mp3')[int(3*sr):int(3*sr)+N]; bed=bed/np.abs(bed).max()*10**(-30/20)
ve=np.repeat(env_db(np.pad(v,((0,N-len(v)),(0,0)))),sr//100)[:N]; duck=np.where(ve>-40,0.55,1.0)
duck=np.convolve(np.pad(duck,(0,N)),np.ones(4800)/4800,"same")[:N,None]
fi=np.linspace(0,1,sr)[:,None]; bed[:sr]*=fi; bed[-sr:]*=fi[::-1]
mix[:len(bed)]+=bed*duck[:len(bed)]
# end fade with picture
f0=int(37.75*sr); mix[f0:]*=np.linspace(1,0,N-f0)[:,None]
np.clip(mix,-1,1,out=mix)
w=wave.open('mix_raw.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
