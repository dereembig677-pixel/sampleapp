import torch, numpy as np, json, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
import scipy.io.wavfile as W; sr,wav=W.read(sys.argv[1]); wav=wav.astype("float32")/32768
lines=json.load(open(sys.argv[2]))  # [{"a":start,"b":end,"words":[...]}]
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; sep=vocab.get('|')
out=[]
for L in lines:
    a,b=L['a'],L['b']; seg=wav[int(a*sr):int(b*sr)]
    with torch.no_grad():
        lp=torch.log_softmax(model(proc(seg,sampling_rate=sr,return_tensors='pt').input_values).logits[0],-1).numpy()
    toks=[];wid=[]
    for i,w in enumerate(L['words']):
        for ch in w.replace('‌',''):
            if ch in vocab: toks.append(vocab[ch]); wid.append(i)
        if i<len(L['words'])-1 and sep is not None: toks.append(sep); wid.append(-1)
    T=lp.shape[0]; S=2*len(toks)+1; ext=[blank if s%2==0 else toks[s//2] for s in range(S)]
    D=np.full((T,S),-1e9); bp=np.zeros((T,S),int)
    D[0,0]=lp[0,blank]; D[0,1]=lp[0,ext[1]]
    for t in range(1,T):
        for s in range(S):
            c=[(D[t-1,s],s)]
            if s>0: c.append((D[t-1,s-1],s-1))
            if s>1 and ext[s]!=blank and ext[s]!=ext[s-2]: c.append((D[t-1,s-2],s-2))
            v,p=max(c); D[t,s]=v+lp[t,ext[s]]; bp[t,s]=p
    s=S-1 if D[T-1,S-1]>D[T-1,S-2] else S-2; path=[]
    for t in range(T-1,-1,-1): path.append((t,s)); s=bp[t,s]
    path=path[::-1]; fr=(b-a)/T
    ws={}
    for t,s in path:
        if s%2==1 and wid[s//2]>=0:
            i=wid[s//2]; ws.setdefault(i,[t,t]); ws[i][1]=t
    for i,w in enumerate(L['display']):
        st,en=ws.get(i,[None,None])
        out.append(dict(w=w,s=round(a+st*fr,3) if st is not None else None,e=round(a+(en+1)*fr,3) if en is not None else None,line=L['id']))
    print(L['id'],' '.join(f"{o['w']}@{o['s']}" for o in out if o['line']==L['id']),flush=True)
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
