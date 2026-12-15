import torch, json, numpy as np
from scipy.io import wavfile
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
sr,wav=wavfile.read('raw/raw.wav'); wav=wav.astype(np.float32)/32768; assert sr==16000
segs=[(0,4.4,"میخوام خودمون رو لو بدم ما سه مدل مشتری توی راویرال داریم"),
(4.1,9.1,"اولی میگه من خودم بلدم محتوا بسازم فقط استودیو و تجهیزات میخوام"),
(29.9,34.95,"دومی میگه تخصص دارم ولی ایده سناریو و تیم تولید ندارم"),
(38.3,43.4,"سومی میگه دنبال رشد جدی پیجمم میخوام رکورد بزنم"),
(43.1,48.0,"برای هر سه نفر پکیج اختصاصی داریم تو کدوم یکی از این سه نفری"),
(47.8,52.8,"عدد یک دو یا سه رو برامون بفرست تا پکیج مناسب خودتو ببینی")]
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id
sep=vocab.get('|')
out=[]
for a,b,txt in segs:
    x=wav[int(a*sr):int(b*sr)]
    iv=proc(x,sampling_rate=sr,return_tensors='pt').input_values
    with torch.no_grad(): lp=torch.log_softmax(model(iv).logits,-1)
    words=txt.split()
    toks=[]; wid=[]
    for i,w in enumerate(words):
        for ch in w:
            if ch in vocab: toks.append(vocab[ch]); wid.append(i)
            else: print('missing',ch)
        if i<len(words)-1 and sep is not None: toks.append(sep); wid.append(-1)
    L=lp[0].numpy(); T=L.shape[0]; fr=(b-a)/T
    ext=[blank]; 
    for t in toks: ext+= [t,blank]
    S=len(ext); NEG=-1e18
    D=np.full((T,S),NEG); bp=np.zeros((T,S),int)
    D[0,0]=L[0,ext[0]]; D[0,1]=L[0,ext[1]]
    for t in range(1,T):
        for s_ in range(S):
            c=[(D[t-1,s_],s_)]
            if s_>0: c.append((D[t-1,s_-1],s_-1))
            if s_>1 and ext[s_]!=blank and ext[s_]!=ext[s_-2]: c.append((D[t-1,s_-2],s_-2))
            v,p=max(c); D[t,s_]=v+L[t,ext[s_]]; bp[t,s_]=p
    s_=S-1 if D[T-1,S-1]>D[T-1,S-2] else S-2
    path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s_; s_=bp[t,s_]
    class Sp: pass
    spans=[]; tokspan={}
    for t,st in enumerate(path):
        if st%2==1:
            k=(st-1)//2
            if k not in tokspan: tokspan[k]=[t,t+1]
            else: tokspan[k][1]=t+1
    ws={}
    for k,(t0,t1) in sorted(tokspan.items()):
        w=wid[k]
        if w<0: continue
        s,e=a+t0*fr,a+t1*fr
        if w not in ws: ws[w]=[s,e]
        else: ws[w][1]=e
    for i,w in enumerate(words):
        out.append({"w":w,"s":round(ws[i][0],3),"e":round(ws[i][1],3)})
        print(f"{w} {ws[i][0]:.2f}-{ws[i][1]:.2f}")
json.dump(out,open('aligned.json','w'),ensure_ascii=False,indent=0)
