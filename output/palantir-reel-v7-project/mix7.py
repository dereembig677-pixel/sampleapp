import numpy as np, subprocess, wave
sr=48000; DUR=34.73706257268815; N=int(DUR*sr)
def load(p,ss=None):
    cmd=['ffmpeg','-v','quiet']+(['-ss',str(ss)] if ss is not None else [])+['-i',p,'-f','f32le','-ac','2','-ar',str(sr),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lufs_gain(x,target):  # crude RMS-based level match
    r=np.sqrt((x**2).mean()); return 10**(target/20)/(r+1e-9)
def env(x): h=sr//200; n=len(x)//h; return 20*np.log10(np.sqrt((x[:n*h].mean(1).reshape(n,h)**2).mean(1))+1e-9)
v=load('voice_out.wav'); voice=np.zeros((N,2),np.float32); voice[:min(N,len(v))]=v[:N]
sfx=np.zeros((N,2),np.float32)
def place(id,t,db,mode='peak'):
    x=load(f'../fsfx/{id}.mp3'); e=env(x); off=(np.argmax(e) if mode=='peak' else int(np.argmax(e>e.max()-20)))/200
    x=x/(np.abs(x).max()+1e-9)*10**(db/20); s=int((t-off)*sr)
    if s<0: x=x[-s:]; s=0
    n=min(len(x),N-s); sfx[s:s+n]+=x[:n]
for id,t,db,m in [(428073,0.02,-26,'onset'),(202230,0.05,-32,'onset'),(243400,10.97,-27,'peak'),(202230,33.0,-33,'onset')]: place(id,t,db,m)
mus=load('s2.wav',27.07)[:N]; mus*=lufs_gain(mus,-27)
ve=np.repeat(env(voice),sr//200); ve=np.pad(ve,(0,max(0,N-len(ve))),constant_values=-90)[:N]
g=np.where(ve>-38,10**(-7/20),1.0); k=int(0.25*sr); g=np.convolve(np.pad(g,(k,k),'edge'),np.ones(k)/k,'same')[k:k+N]
mus*=g[:,None]; a=int(0.03*sr); mus[:a]*=np.linspace(0,1,a)[:,None]; b=int(0.04*sr); mus[-b:]*=np.linspace(1,0,b)[:,None]
mix=voice+sfx+mus; np.clip(mix,-1,1,out=mix)
for name,arr in [('mix_raw.wav',mix),('stem_voice.wav',voice),('stem_music.wav',mus),('stem_sfx.wav',sfx)]:
    w=wave.open(name,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(arr,-1,1)*32767).astype(np.int16).tobytes()); w.close()
