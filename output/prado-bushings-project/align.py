import json, wave, numpy as np, torch, sys
sys.path.insert(0,'.')
from segs import SEGS
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval(); torch.set_num_threads(4)
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; SEP=vocab['|']; SR=16000
def norm(s):
    s=s.replace('‌','').replace('ي','ی').replace('ك','ک').replace('ِ','')
    return ''.join(ch for ch in s if ch in vocab or ch==' ')
out={}
for clip,segs in SEGS.items():
    w=wave.open(f'../audio/{clip}.wav'); audio=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    res=[]
    for si,(a,b,text) in enumerate(segs):
        seg=audio[int(a*SR):int(b*SR)]
        inp=proc(seg,sampling_rate=SR,return_tensors='pt').input_values
        with torch.no_grad(): lp=torch.log_softmax(model(inp).logits[0],-1).numpy()
        T=lp.shape[0]; fdur=(len(seg)/SR)/T
        entries=[]
        for tok in text.split(' '):
            disp,al=(tok.split('=',1) if '=' in tok else (tok,tok))
            al=norm(al.replace('+',' ').replace('؟','')); entries.append((disp,al.split()))
        toks=[];widx=[]
        for i,(d,parts) in enumerate(entries):
            for p in parts:
                if toks: toks.append(SEP);widx.append(-1)
                for ch in p: toks.append(vocab[ch]);widx.append(i)
        L=len(toks); S=2*L+1; ext=[blank if s%2==0 else toks[s//2] for s in range(S)]
        dp=np.full((T,S),-1e9); bp=np.zeros((T,S),np.int32); dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
        ext=np.array(ext); skip=np.zeros(S,bool)
        for s in range(2,S):
            skip[s]= ext[s]!=blank and ext[s]!=ext[s-2]
        for t in range(1,T):
            p0=dp[t-1]; p1=np.concatenate([[-1e9],p0[:-1]]); p2=np.concatenate([[-1e9,-1e9],p0[:-2]]); p2=np.where(skip,p2,-1e9)
            st=np.stack([p0,p1,p2]); k=st.argmax(0); dp[t]=st.max(0)+lp[t,ext]; bp[t]=np.arange(S)-k
        s=S-1 if dp[T-1,S-1]>dp[T-1,S-2] else S-2; path=[0]*T
        for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
        first={};last={}
        for t,s in enumerate(path):
            if s%2==1 and widx[s//2]>=0: wi=widx[s//2]; first.setdefault(wi,t); last[wi]=t
        for i,(d,parts) in enumerate(entries):
            if i in first: res.append({'w':d,'s':round(a+first[i]*fdur,3),'e':round(a+(last[i]+1)*fdur,3),'seg':si})
        print(clip,si,' | '.join(f"{x['w']} {x['s']:.2f}-{x['e']:.2f}" for x in res if x['seg']==si),flush=True)
    out[clip]=res
json.dump(out,open('words.json','w'),ensure_ascii=False,indent=0)
