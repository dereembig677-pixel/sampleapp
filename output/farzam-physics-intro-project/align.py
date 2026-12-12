import json, numpy as np, torch, re
from scipy.io import wavfile
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
sr,wav=wavfile.read("raw/a16.wav"); wav=wav.astype(np.float32)/32768; assert sr==16000
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id
wd=proc.tokenizer.word_delimiter_token; sp=vocab.get(wd)
def norm(w):
    w=w.replace("‌","").replace("ي","ی").replace("ك","ک")
    return "".join(c for c in w if c in vocab)
def viterbi(lp,tokens):
    T=lp.shape[0]; S=2*len(tokens)+1
    ext=[blank if i%2==0 else tokens[i//2] for i in range(S)]
    dp=np.full((T,S),-1e18); bp=np.zeros((T,S),dtype=np.int32)
    dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
    for t in range(1,T):
        for s in range(S):
            c=[(dp[t-1,s],s)]
            if s>0: c.append((dp[t-1,s-1],s-1))
            if s>1 and ext[s]!=blank and ext[s]!=ext[s-2]: c.append((dp[t-1,s-2],s-2))
            v,b=max(c); dp[t,s]=v+lp[t,ext[s]]; bp[t,s]=b
    s=S-1 if dp[T-1,S-1]>dp[T-1,S-2] else S-2
    path=[0]*T
    for t in range(T-1,-1,-1):
        path[t]=s; s=bp[t,s]
    return path
out=[]
for line in open("text.txt",encoding="utf8"):
    a,b,txt=line.strip().split("|"); a=float(a)-0.15; b=float(b)+0.15
    a=max(a,0); seg=wav[int(a*sr):int(b*sr)]
    with torch.no_grad():
        iv=proc(seg,sampling_rate=sr,return_tensors="pt").input_values
        lp=torch.log_softmax(model(iv).logits[0],-1).numpy()
    words=txt.split()
    toks=[]; owner=[]
    for wi,w in enumerate(words):
        n=norm(w)
        for ch in n: toks.append(vocab[ch]); owner.append(wi)
    path=viterbi(lp,toks)
    fdur=(len(seg)/sr)/lp.shape[0]
    ws={}
    for t,s in enumerate(path):
        if s%2==1:
            wi=owner[s//2]; ws.setdefault(wi,[t,t]); ws[wi][1]=t
    for wi,w in enumerate(words):
        if wi in ws: out.append({"w":w,"s":round(a+ws[wi][0]*fdur,3),"e":round(a+(ws[wi][1]+1)*fdur,3)})
    print(a, len(words), len(ws), flush=True)
json.dump(out,open("words.json","w"),ensure_ascii=False,indent=0)
