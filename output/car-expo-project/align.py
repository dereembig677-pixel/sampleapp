import torch, json, sys, numpy as np, subprocess
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
wav=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,dtype=np.float32)
words=sys.argv[2].split()
with torch.no_grad(): em=torch.log_softmax(model(proc(wav,sampling_rate=16000,return_tensors="pt").input_values).logits,-1)[0].numpy()
vocab=proc.tokenizer.get_vocab(); sep=vocab.get("|"); blank=proc.tokenizer.pad_token_id
toks=[];wid=[]
for i,w in enumerate(words):
  for c in w:
    if c in vocab: toks.append(vocab[c]); wid.append(i)
    else: print("skip",c)
  if i<len(words)-1: toks.append(sep); wid.append(-1)
# CTC viterbi over extended seq
ext=[blank]
for t in toks: ext+= [t,blank]
T,S=em.shape[0],len(ext)
dp=np.full((T,S),-1e18); bp=np.zeros((T,S),int)
dp[0,0]=em[0,ext[0]]; dp[0,1]=em[0,ext[1]]
for t in range(1,T):
  for s in range(S):
    c=[(dp[t-1,s],s)]
    if s>0: c.append((dp[t-1,s-1],s-1))
    if s>1 and ext[s]!=blank and ext[s]!=ext[s-2]: c.append((dp[t-1,s-2],s-2))
    v,b=max(c); dp[t,s]=v+em[t,ext[s]]; bp[t,s]=b
s=S-1 if dp[-1,S-1]>dp[-1,S-2] else S-2
path=[0]*T
for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
fr=len(wav)/16000/T; spans={}
for t,s in enumerate(path):
  if s%2==1:
    w=wid[(s-1)//2]
    if w>=0: spans.setdefault(w,[t*fr,(t+1)*fr]); spans[w][1]=(t+1)*fr
out=[{"w":words[i],"s":round(spans[i][0],3),"e":round(spans[i][1],3)} for i in range(len(words))]
json.dump(out,open("words.json","w"),ensure_ascii=False,indent=0)
for o in out: print(o["w"],o["s"],o["e"])
