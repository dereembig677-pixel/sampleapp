import torch, json, soundfile as sf, numpy as np
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
wav,sr=sf.read('/tmp/claude-0/s/928949435062/scratchpad/ph/a.wav'); wav=wav.astype(np.float32)
words="فکر کردی دم‌تکون دادنم الکیه نه من با دمم بهت علامت می‌دم اگه شل و آزاد باشه یعنی آرومم و اگه سفت و رو به بالا باشه یعنی احساس خطر می‌کنم و به اطرافم اعتماد ندارم".split()
vocab=proc.tokenizer.get_vocab()
print([c for c in set("".join(words)) if c not in vocab])
with torch.no_grad():
    lp=torch.log_softmax(model(torch.tensor(wav)[None]).logits,-1)
dl=vocab.get('|',vocab.get(' '))
toks=[];wid=[]
for i,w in enumerate(words):
    for c in w.replace('‌',''):
        if c in vocab: toks.append(vocab[c]); wid.append(i)
blank=proc.tokenizer.pad_token_id

lp=lp[0].numpy(); T=lp.shape[0]
ext=[blank]
for t in toks: ext+= [t,blank]
S=len(ext); NEG=-1e18
D=np.full((T,S),NEG); B=np.zeros((T,S),int)
D[0,0]=lp[0,ext[0]]; D[0,1]=lp[0,ext[1]]
for t in range(1,T):
    for s_ in range(S):
        c=[(D[t-1,s_],s_)]
        if s_>0: c.append((D[t-1,s_-1],s_-1))
        if s_>1 and ext[s_]!=blank and ext[s_]!=ext[s_-2]: c.append((D[t-1,s_-2],s_-2))
        v,p=max(c); D[t,s_]=v+lp[t,ext[s_]]; B[t,s_]=p
s_=S-1 if D[T-1,S-1]>D[T-1,S-2] else S-2
path=[0]*T
for t in range(T-1,-1,-1):
    path[t]=s_; s_=B[t,s_]
fr=wav.shape[0]/sr/T
tf={}
for t,st in enumerate(path):
    if st%2==1: tf.setdefault((st-1)//2,[]).append(t)
out=[]
for i,w in enumerate(words):
    idx=[k for k,x in enumerate(wid) if x==i]
    s0=min(tf[idx[0]])*fr; e0=(max(tf[idx[-1]])+1)*fr
    out.append({"w":w,"s":round(s0,3),"e":round(e0,3)}); print(round(s0,2),round(e0,2),w)
json.dump(out,open('/tmp/claude-0/s/928949435062/scratchpad/work/words.json','w'),ensure_ascii=False)
