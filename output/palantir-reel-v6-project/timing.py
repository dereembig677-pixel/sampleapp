import json,subprocess,numpy as np,wave
T=json.load(open('timing_edit.json')); W=T['words']; ps=T['ps']; E=T['E']; eu=T['eu']
W[34][1]=10.55; W[38][1]=12.55
R2=eu+1.6
def e2o(e): return e/1.08 if e<eu else (eu/1.08+(e-eu)/1.04 if e<R2 else eu/1.08+1.6/1.04+(e-R2))
SE=e2o(E); HOLD=2.05; TOT=round(SE+HOLD,3)
# voice with speed regions
for n,(a,b,sp) in enumerate([(0,eu,1.08),(eu,R2,1.04),(R2,E,1.0)]):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i','voice.wav','-af',f'atempo={sp}' if sp!=1.0 else 'anull','-ar','48000',f'vp{n}.wav'])
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)
parts=[rd(f'vp{n}.wav') for n in range(3)]; f=480
for p in parts: p[:f]*=np.linspace(0,1,f)[:,None]; p[-f:]*=np.linspace(1,0,f)[:,None]
v=np.concatenate(parts); out=np.zeros((int(TOT*48000),2),np.float32); out[:len(v)]=v[:len(out)]
w=wave.open('voice_out.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(out.astype(np.int16).tobytes()); w.close()
WO=[[w_,round(e2o(t),3)] for w_,t in W]; PO=[round(e2o(p),3) for p in ps]+[round(SE,3)]
cfg={'eu':eu,'R2':R2,'SE':SE,'TOT':TOT,'PO':PO}
open('words.js','w').write('const WORDS='+json.dumps(WO)+';\nconst CFG='+json.dumps(cfg)+';')
json.dump({'words':WO,'PO':PO,'cfg':cfg},open('timing_out.json','w'))
print('speech end',round(SE,2),'total',TOT,'voice len',len(v)/48000); print('piece starts out',PO)
