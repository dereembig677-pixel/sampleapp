import numpy as np, wave, json
w=wave.open('a48.wav'); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,2).mean(1)/32768
hop=sr//100; n=len(a)//hop; rms=20*np.log10(np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1))+1e-9)
segs=[(4.15,8.95),(11.70,12.42),(16.05,23.85),(92.40,97.98),(100.15,101.95),(103.10,105.55),(108.55,110.95),(111.70,113.25),(116.90,119.10),(126.85,127.85),(135.65,143.45),(154.85,159.10)]
TH=-40
def snap(t,rad=0.06):
    i=int(t*100); lo,hi=max(0,i-int(rad*100)),i+int(rad*100); j=lo+int(np.argmin(rms[lo:hi])); return j/100
pieces=[]
for s,e in segs:
    s,e=snap(s),snap(e)
    i0,i1=int(s*100),int(e*100); low=rms[i0:i1]<TH
    cur=s; k=0
    while k<len(low):
        if low[k]:
            j=k
            while j<len(low) and low[j]: j+=1
            if (j-k)>=40 and k>0 and j<len(low):  # internal pause >=0.4s
                ps=(i0+k)/100; pe=(i0+j)/100
                pieces.append((cur,ps+0.10)); cur=pe-0.10
            k=j
        else: k+=1
    pieces.append((cur,e))
tot=sum(e-s for s,e in pieces)
json.dump(pieces,open('pieces.json','w'))
print(len(pieces),'pieces, total %.2fs'%tot)
for p in pieces: print('%.2f-%.2f'%p)
