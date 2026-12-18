import sys, json, subprocess, numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
wav, txt, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw=subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).copy()
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
with torch.inference_mode():
    lp=torch.log_softmax(model(torch.tensor(proc(x,sampling_rate=16000,return_tensors='pt').input_values[0])[None]).logits[0],-1).numpy()
T=lp.shape[0]; fps=T/(len(x)/16000)
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; sp=vocab.get('|')
lines=[l.strip() for l in open(txt) if l.strip()]
words=[]; 
for li,l in enumerate(lines):
    for w in l.split(): words.append((li,w))
def norm(w): return [c for c in w.replace('\u200c','') if c in vocab]
tok=[]; widx=[]
for i,(li,w) in enumerate(words):
    cs=norm(w)
    for c in cs: tok.append(vocab[c]); widx.append(i)
    if sp is not None and i<len(words)-1: tok.append(sp); widx.append(-1)
missing=[(w,c) for _,w in words for c in w.replace('\u200c','') if c not in vocab]
if missing: print('chars not in vocab:',set(c for _,c in missing))
# CTC Viterbi over extended sequence
S=[blank]; 
for t_ in tok: S+= [t_,blank]
L=len(S); NEG=-1e9
dp=np.full((T,L),NEG); bp=np.zeros((T,L),int)
dp[0,0]=lp[0,S[0]]; dp[0,1]=lp[0,S[1]]
for t in range(1,T):
    for s in range(L):
        c=[(dp[t-1,s],s)]
        if s>0: c.append((dp[t-1,s-1],s-1))
        if s>1 and S[s]!=blank and S[s]!=S[s-2]: c.append((dp[t-1,s-2],s-2))
        v,b=max(c); dp[t,s]=v+lp[t,S[s]]; bp[t,s]=b
s=L-1 if dp[-1,L-1]>dp[-1,L-2] else L-2
path=[0]*T
for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
tstart={};tend={}
for t,s in enumerate(path):
    if s%2==1:
        k=(s-1)//2; wi=widx[k]
        if wi>=0: tstart.setdefault(wi,t); tend[wi]=t+1
res=[dict(line=li,word=w,start=round(tstart[i]/fps,3),end=round(tend[i]/fps,3)) for i,(li,w) in enumerate(words)]
json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
for r in res: print(f"{r['start']:6.2f}-{r['end']:6.2f} L{r['line']} {r['word']}")
