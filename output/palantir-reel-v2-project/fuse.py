import json,numpy as np
P=json.load(open('pieces.json')); A=json.load(open('aligned.json')); Wsrc=json.load(open('/home/user/work/words.json'))
off=[];o=0
for s,e in P:
    A0,B0=round(s*30)/30,round(e*30)/30; off.append((A0,B0,o)); o+=B0-A0
def m(t):
    for a,b,oo in off:
        if a<=t<b: return oo+t-a
src=sorted([(w['w'].strip().lower().strip('.,?!'),m(w['s'])) for w in Wsrc if m(w['s']) is not None],key=lambda x:x[1])
v=np.load('voice.npy').mean(1); sr=48000; h=sr//100; n=len(v)//h; r=20*np.log10(np.sqrt((v[:n*h].reshape(n,h)**2).mean(1))/32768+1e-9)
out=[]
for w in A:
    key=w['w'].lower().strip('.,?!'); c=[t for k,t in src if k==key and abs(t-w['s'])<0.6]
    t=min([w['s']]+c); i=int(t*100)
    if r[min(i,n-1)]<-45:
        j=i
        while j<min(n-1,i+45) and r[j]<-42: j+=1
        t=j/100
    out.append([w['w'],round(t,2)])
for k in range(1,len(out)):
    if out[k][1]<out[k-1][1]+0.04: out[k][1]=round(out[k-1][1]+0.04,2)
open('words.js','w').write('const WORDS='+json.dumps(out)+';')
print(' '.join(f"{k}:{w}[{t}]" for k,(w,t) in enumerate(out)))
bounds=[];o=0
for s,e in P: bounds.append(round(o/30,2)); o+=round(e*30)-round(s*30)
print('piece out starts',bounds,'end',o/30)
