import json, sys, numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
import wave; _w=wave.open(sys.argv[1]); sr=_w.getframerate(); wav=np.frombuffer(_w.readframes(_w.getnframes()),dtype=np.int16).astype(np.float32)/32768
segs=json.load(open(sys.argv[2]))  # [{"start","end","text"}] window + corrected text
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; sep=vocab.get("|")
def norm(w):
    w=w.replace("‌","").replace("ي","ی").replace("ك","ک")
    return "".join(c for c in w if c in vocab)
out=[]
for sg in segs:
    a=max(0,int((sg["start"]-0.25)*sr)); b=min(len(wav),int((sg["end"]+0.25)*sr))
    x=proc(wav[a:b],sampling_rate=sr,return_tensors="pt").input_values
    with torch.no_grad(): lp=torch.log_softmax(model(x).logits[0],-1).numpy()
    T=lp.shape[0]; fs=(b-a)/sr/T
    words=sg["text"].split(); toks=[]; wid=[]
    for i,w in enumerate(words):
        n=norm(w)
        for c in n: toks.append(vocab[c]); wid.append(i)
        if i<len(words)-1 and sep is not None: toks.append(sep); wid.append(-1)
    # CTC trellis over extended sequence with blanks
    ext=[blank]; ew=[-1]
    for t_,w_ in zip(toks,wid): ext+= [t_,blank]; ew+=[w_,-1]
    S_=len(ext); NEG=-1e9
    D=np.full((T,S_),NEG); bp=np.zeros((T,S_),dtype=np.int32)
    D[0,0]=lp[0,ext[0]]; D[0,1]=lp[0,ext[1]]
    for t in range(1,T):
        for s in range(S_):
            c=[(D[t-1,s],s)]
            if s>0: c.append((D[t-1,s-1],s-1))
            if s>1 and ext[s]!=blank and ext[s]!=ext[s-2]: c.append((D[t-1,s-2],s-2))
            v,k=max(c); D[t,s]=v+lp[t,ext[s]]; bp[t,s]=k
    s=S_-1 if D[T-1,S_-1]>D[T-1,S_-2] else S_-2
    path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
    ws={}
    for t,s in enumerate(path):
        w=ew[s]
        if w>=0 and ext[s]!=blank:
            ws.setdefault(w,[t,t]); ws[w][1]=t
    res=[]
    for i,w in enumerate(words):
        if i in ws: res.append([round(a/sr+ws[i][0]*fs,3),round(a/sr+(ws[i][1]+1)*fs,3),w])
        else: res.append([None,None,w])
    out.append({"text":sg["text"],"words":res})
    print(" ".join(f"{w[2]}[{w[0]}-{w[1]}]" for w in res),flush=True)
json.dump(out,open(sys.argv[3],"w"),ensure_ascii=False,indent=1)
