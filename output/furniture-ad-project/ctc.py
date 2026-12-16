import numpy as np, wave, torch, json, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
w=wave.open('src/a16.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
text="طراحی های خاص و کیفیتی که از نزدیک عاشقش میشی فقط یه هشدار کوچیک ممکنه بعد از دیدن مبلامون دیگه مبل قبلیت به چشمت نیاد ما اینجا با بیش از سی سال سابقه و کف قیمت بازار اومدیم که به خونت یه تغییر اساسی بدیم"
inp=proc(x,sampling_rate=16000,return_tensors='pt')
with torch.no_grad(): lp=torch.log_softmax(model(inp.input_values).logits,-1)[0]
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id
words=text.split(); sep=vocab.get('|')
toks=[];wid=[]
for i,wd in enumerate(words):
    for ch in wd:
        if ch in vocab: toks.append(vocab[ch]); wid.append(i)
        else: print('missing',ch,file=sys.stderr)

lp=lp.numpy(); T,V=lp.shape
# CTC viterbi over extended sequence
L=len(toks); ext=[blank]
for t_ in toks: ext+= [t_, blank]
S=len(ext); NEG=-1e18
dp=np.full((T,S),NEG); bp=np.zeros((T,S),np.int32)
dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
for t in range(1,T):
    for s_ in range(S):
        c=[(dp[t-1,s_],s_)]
        if s_>=1: c.append((dp[t-1,s_-1],s_-1))
        if s_>=2 and ext[s_]!=blank and ext[s_]!=ext[s_-2]: c.append((dp[t-1,s_-2],s_-2))
        v,b=max(c); dp[t,s_]=v+lp[t,ext[s_]]; bp[t,s_]=b
s_=S-1 if dp[T-1,S-1]>dp[T-1,S-2] else S-2
path=[0]*T
for t in range(T-1,-1,-1): path[t]=s_; s_=bp[t,s_]
fr=len(x)/16000/T
ws={}
for t,s_ in enumerate(path):
    if ext[s_]!=blank:
        i=wid[(s_-1)//2]; ws.setdefault(i,[t,t]); ws[i][1]=t
out=[(words[i],round(ws[i][0]*fr,3),round((ws[i][1]+1)*fr,3)) for i in sorted(ws)]
for o in out: print(o)
json.dump(out,open('words.json','w'),ensure_ascii=False)
