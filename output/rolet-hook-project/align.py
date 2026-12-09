import torch, json, sys, soundfile as sf, numpy as np
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
mid="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(mid); model=Wav2Vec2ForCTC.from_pretrained(mid).eval()
wav,sr=sf.read(sys.argv[1]); wav=torch.tensor(wav,dtype=torch.float32)
words="تو هم وقتی رولت درست میکنی رولتات میشکنه امروز با هم یه رولت گلدار درست میکنیم که خیلی راحته نمیشکنه و خیلی هم خوشمزه است".split()
vocab=proc.tokenizer.get_vocab()
with torch.no_grad():
  em=torch.log_softmax(model(proc(wav,sampling_rate=16000,return_tensors="pt").input_values).logits,-1)[0]
sep=vocab.get("|")
toks=[];spans=[]
for i,w in enumerate(words):
  s=len(toks); toks+= [vocab[c] for c in w if c in vocab]; spans.append((s,len(toks)))
  if i<len(words)-1: toks.append(sep)
def forced_align(E,toks,blank):
  E=E.numpy();T=E.shape[0];ext=[blank]
  for t in toks: ext+=[t,blank]
  S=len(ext);NEG=-1e18;D=np.full((T,S),NEG);B=np.zeros((T,S),int)
  D[0,0]=E[0,blank];D[0,1]=E[0,ext[1]]
  for t in range(1,T):
    for s in range(S):
      c=[(D[t-1,s],s)]
      if s>0:c.append((D[t-1,s-1],s-1))
      if s>1 and ext[s]!=blank and ext[s]!=ext[s-2]:c.append((D[t-1,s-2],s-2))
      v,p=max(c);D[t,s]=v+E[t,ext[s]];B[t,s]=p
  s=S-1 if D[T-1,S-1]>D[T-1,S-2] else S-2;path=[]
  for t in range(T-1,-1,-1):path.append(ext[s]);s=B[t,s]
  return path[::-1]
al=forced_align(em,toks,vocab["<pad>"]); fr=wav.shape[0]/16000/em.shape[0]
# map token index -> frames
ti=-1;prev=vocab["<pad>"];tokframes={}
for f,t in enumerate(al):
  if t!=vocab["<pad>"] and (t!=prev or prev==vocab["<pad>"]): ti+=1
  if t!=vocab["<pad>"]: tokframes.setdefault(ti,[]).append(f)
  prev=t
out=[]
for w,(a,b) in zip(words,spans):
  fs=sum([tokframes.get(k,[]) for k in range(a,b)],[])
  out.append([round(min(fs)*fr,3),round((max(fs)+1)*fr,3),w]); print(out[-1])
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False)
