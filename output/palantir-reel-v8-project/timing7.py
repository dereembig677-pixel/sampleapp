import json,subprocess,numpy as np,wave,math
P=json.load(open('pieces.json')); A=json.load(open('aligned.json')); WH=json.load(open('wh.json'))
v=np.load('voice.npy').mean(1); sr=48000; h=sr//100; n=len(v)//h; r=20*np.log10(np.sqrt((v[:n*h].reshape(n,h)**2).mean(1))/32768+1e-9)
wh=[(w.lower().strip('.,?!'),t) for w,t in WH]; W=[]
for w in A:
    key=w['w'].lower().strip('.,?!'); key={'fifty':'50','ten':'10'}.get(key,key)
    c=[t for k,t in wh if k==key and abs(t-w['s'])<0.6]; t=min([w['s']]+c); i=int(t*100)
    if r[min(i,n-1)]<-45:
        j=i
        while j<min(n-1,i+45) and r[j]<-42: j+=1
        t=j/100
    W.append([w['w'],t])
for k in range(1,len(W)):
    if W[k][1]<W[k-1][1]+0.04: W[k][1]=W[k-1][1]+0.04
ps=[];o=0
for pc in P: s,e=pc[0],pc[1]; ps.append(o/30); o+=round(e*30)-round(s*30)
E=o/30; iu=[i for i,(w,_) in enumerate(W) if w=='You'][0]; eu=ps[15]; R2=eu+1.6
def e2o(e): return e/1.08 if e<eu else (eu/1.08+(e-eu)/1.04 if e<R2 else eu/1.08+1.6/1.04+(e-R2))
SE=e2o(E); BAR=60/117.4538*4; TOT=math.ceil((SE+1.8)/BAR)*BAR
if TOT-SE>2.7: TOT-=BAR
for nn,(a,b,sp) in enumerate([(0,eu,1.08),(eu,R2,1.04),(R2,E,1.0)]):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i','voice.wav','-af',f'atempo={sp}' if sp!=1.0 else 'anull','-ar','48000',f'vp{nn}.wav'])
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)
parts=[rd(f'vp{i}.wav') for i in range(3)]
for p in parts: p[:480]*=np.linspace(0,1,480)[:,None]; p[-480:]*=np.linspace(1,0,480)[:,None]
vv=np.concatenate(parts); out=np.zeros((int(round(TOT*48000)),2),np.float32); out[:len(vv)]=vv[:len(out)]
w=wave.open('voice_out.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(out.astype(np.int16).tobytes()); w.close()
WO=[[a,round(e2o(t),3)] for a,t in W]; PO=[round(e2o(p),3) for p in ps]+[round(SE,3)]
cfg={'eu':eu,'R2':R2,'SE':SE,'TOT':TOT}
open('words.js','w').write('const WORDS='+json.dumps(WO)+';\nconst CFG='+json.dumps({**cfg,'PO':PO})+';')
json.dump({'words':WO,'PO':PO,'cfg':cfg},open('timing_out.json','w'))
print('speech end %.2f total %.3f (%.1f bars) hold %.2f'%(SE,TOT,TOT/BAR,TOT-SE)); print('PO',PO)
for i,(a,t) in enumerate(WO): print(i,a,t,end=' | ')
