import torch,soundfile as sf,json,numpy as np
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
p=Wav2Vec2Processor.from_pretrained(M); m=Wav2Vec2ForCTC.from_pretrained(M).eval()
voc=p.tokenizer.get_vocab(); sep=voc.get("|")
txt=("سنگی که رایگان ارسال میکنن پای پروژه برشکاری سابز صفرتم که رایگانه "
"یه تخفیف ده درصدی هم بهت میدن ولی همه ی این آپشنا فقط تا شب یلدا قابل استفادست "
"کل ایرانم که بگردی همچین شرایط و قیمتی نمیتونی پیدا بکنی "
"اگه آدرس و اطلاعات کاملشو میخوای پایین کامنت بنویس یلدا").split()
a,sr=sf.read("voice16k.wav")
x=p(a,sampling_rate=sr,return_tensors="pt").input_values
with torch.no_grad(): lp=torch.log_softmax(m(x).logits,-1)
toks=[];wid=[]
for i,w in enumerate(txt):
  for c in w:
    if c in voc: toks.append(voc[c]); wid.append(i)
    else: print("missing",c)

L=lp[0].numpy(); T=L.shape[0]; B=p.tokenizer.pad_token_id
ext=[B]
for t in toks: ext+=[t,B]
S=len(ext); NEG=-1e18
D=np.full((T,S),NEG); bp=np.zeros((T,S),int)
D[0,0]=L[0,B]; D[0,1]=L[0,ext[1]]
for t in range(1,T):
  for s_ in range(S):
    c=[(D[t-1,s_],s_)]
    if s_>0: c.append((D[t-1,s_-1],s_-1))
    if s_>1 and ext[s_]!=B and ext[s_]!=ext[s_-2]: c.append((D[t-1,s_-2],s_-2))
    v,k=max(c); D[t,s_]=v+L[t,ext[s_]]; bp[t,s_]=k
s_=S-1 if D[T-1,S-1]>D[T-1,S-2] else S-2
path=[0]*T
for t in range(T-1,-1,-1): path[t]=s_; s_=bp[t,s_]
fr=a.shape[0]/sr/T
first={};last={}
for t,st in enumerate(path):
  if st%2==1:
    w=wid[st//2]; first.setdefault(w,t); last[w]=t
res=[]
for i,w in enumerate(txt):
  res.append(dict(w=w,s=round(first[i]*fr,3),e=round((last[i]+1)*fr,3)))
  print(f"{res[-1]['s']:6.2f} {res[-1]['e']:6.2f} {w}")
json.dump(res,open("aligned.json","w"),ensure_ascii=False)
