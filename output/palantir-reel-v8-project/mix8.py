import numpy as np, subprocess, wave, json
T=json.load(open('timing_out.json')); cfg=T['cfg']; W=T['words']; PO=T['PO']; ws=lambda i:W[i][1]
sr=48000; DUR=cfg['TOT']; N=int(round(DUR*sr)); SE=cfg['SE']
def load(p,ss=None):
    cmd=['ffmpeg','-v','quiet']+(['-ss',str(ss)] if ss is not None else [])+['-i',p,'-f','f32le','-ac','2','-ar',str(sr),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def env(x): h=sr//200; n=len(x)//h; return 20*np.log10(np.sqrt((x[:n*h].mean(1).reshape(n,h)**2).mean(1))+1e-9)
v=load('voice_out.wav'); voice=np.zeros((N,2),np.float32); voice[:min(N,len(v))]=v[:N]
sfx=np.zeros((N,2),np.float32)
U='up/sfx/'
def place(name,t,db,mode='onset'):
    x=load(U+name+'.wav'); e=env(x); off=(np.argmax(e) if mode=='peak' else int(np.argmax(e>e.max()-20)))/200
    x=x/(np.abs(x).max()+1e-9)*10**(db/20); s=int((t-off)*sr)
    if s<0: x=x[-s:]; s=0
    n=min(len(x),N-s); f=min(240,n); x[n-f:n]*=np.linspace(1,0,f)[:,None]; sfx[s:s+n]+=x[:n]
CARD=11.30-0.08
EV=[('b_ahmad_14',0.02,-22),('b_ahmad_09',ws(6)-0.02,-27),('b_ahmad_12',ws(14)-0.02,-22),('b_ahmad_11',PO[3],-26,'peak'),
    ('b_ahmad_13',CARD,-24),('a_editom_02',CARD+0.42,-30),('b_ahmad_10',ws(48)-0.02,-26),
    ('b_ahmad_17',PO[15],-26,'peak'),('b_ahmad_09',ws(87)-0.02,-28),('b_ahmad_14',ws(110)-0.02,-22),('b_ahmad_12',SE+0.45,-26)]
EV+=[('b_ahmad_00',ws(i)-0.06,-30) for i in (50,55,59,65,70)]
for e in EV: place(*e)
mus=load('s2.wav',27.07)[:N]; r=np.sqrt((mus**2).mean()); mus*=10**(-27/20)/(r+1e-9)
ve=np.repeat(env(voice),sr//200); ve=np.pad(ve,(0,max(0,N-len(ve))),constant_values=-90)[:N]
g=np.where(ve>-38,10**(-7/20),1.0); k=int(0.25*sr); g=np.convolve(np.pad(g,(k,k),'edge'),np.ones(k)/k,'same')[k:k+N]
mus*=g[:,None]; a=int(0.03*sr); mus[:a]*=np.linspace(0,1,a)[:,None]; b=int(0.04*sr); mus[-b:]*=np.linspace(1,0,b)[:,None]
for name,arr in [('mix_raw.wav',voice+sfx+mus),('nomusic_raw.wav',voice+sfx),('stem_sfx.wav',sfx),('stem_voice.wav',voice)]:
    w=wave.open(name,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(arr,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(len(EV),'sfx events')
