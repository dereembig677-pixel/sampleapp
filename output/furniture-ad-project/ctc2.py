import numpy as np, wave, torch, json, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
w=wave.open(sys.argv[1]); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
a,b=float(sys.argv[2]),float(sys.argv[3]); x=x[int(a*16000):int(b*16000)]
with torch.no_grad(): lp=torch.log_softmax(model(proc(x,sampling_rate=16000,return_tensors='pt').input_values).logits,-1)[0].numpy()
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; T=lp.shape[0]; fr=len(x)/16000/T
def align(text):
    words=text.split(); toks=[];wid=[]
    for i,wd in enumerate(words):
        for ch in wd.replace('\u200c',''):
            if ch in vocab: toks.append(vocab[ch]); wid.append(i)
    ext=[blank]
    for t_ in toks: ext+=[t_,blank]
    S=len(ext); dp=np.full((T,S),-1e18); bp=np.zeros((T,S),np.int32)
    dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
    for t in range(1,T):
        p=dp[t-1]; c0=p; c1=np.concatenate([[-1e18],p[:-1]]); c2=np.concatenate([[-1e18,-1e18],p[:-2]])
        ok2=np.array([s>=2 and ext[s]!=blank and ext[s]!=ext[s-2] for s in range(S)]); c2=np.where(ok2,c2,-1e18)
        st=np.stack([c0,c1,c2]); arg=st.argmax(0); dp[t]=st.max(0)+lp[t,ext]; bp[t]=np.arange(S)-arg
    s_=S-1 if dp[T-1,S-1]>dp[T-1,S-2] else S-2; score=dp[T-1,s_]; path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s_; s_=bp[t,s_]
    ws={}
    for t,s_ in enumerate(path):
        if ext[s_]!=blank: i=wid[(s_-1)//2]; ws.setdefault(i,[t,t]); ws[i][1]=t
    return score,[(words[i],round(a+ws[i][0]*fr,3),round(a+(ws[i][1]+1)*fr,3)) for i in sorted(ws)]
res={}
for text in sys.argv[4:]:
    sc,out=align(text); print(round(float(sc),1),text); res[text]=out
json.dump(res,open('ctc2_out.json','w'),ensure_ascii=False)
