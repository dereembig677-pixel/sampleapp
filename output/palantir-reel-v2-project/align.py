import numpy as np, torch, json, wave, re
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
text=open('transcript.txt').read().strip()
words=text.split()
proc=Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-large-960h-lv60-self"); model=Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-large-960h-lv60-self").eval()
w=wave.open('v16.wav'); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
with torch.no_grad():
    em=torch.log_softmax(model(proc(a,sampling_rate=16000,return_tensors="pt").input_values).logits[0],-1).numpy()
vocab=proc.tokenizer.get_vocab(); blank=vocab['<pad>']
norm=[re.sub(r"[^A-Z']","",x.upper().replace('-','')) for x in words]
tokens=[]; wid=[]
for i,nw in enumerate(norm):
    if i>0: tokens.append(vocab['|']); wid.append(-1)
    for ch in nw: tokens.append(vocab[ch]); wid.append(i)
T,N=len(em),len(tokens)
tr=np.full((T+1,N+1),-1e18); tr[0,0]=0
for t in range(T):
    tr[t+1,0]=tr[t,0]+em[t,blank]
    stay=tr[t,1:]+em[t,blank]; move=tr[t,:-1]+em[t,tokens]
    tr[t+1,1:]=np.maximum(stay,move)
# backtrack
t,j=T,N; path=[]
while j>0:
    stay=tr[t-1,j]+em[t-1,blank]; move=tr[t-1,j-1]+em[t-1,tokens[j-1]]
    if move>stay: path.append((j-1,t-1)); j-=1
    t-=1
path=path[::-1]; ratio=len(a)/16000/T
res=[]
for i,wd in enumerate(words):
    ts=[t for j,t in path if wid[j]==i]
    res.append({"w":wd,"s":round(ts[0]*ratio,3),"e":round((ts[-1]+1)*ratio,3)})
json.dump(res,open('aligned.json','w'))
print(' '.join(f"{r['w']}[{r['s']:.2f}]" for r in res))
