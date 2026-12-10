# CTC forced alignment of corrected Persian transcript (wav2vec2 Persian), outputs words.json
import json, wave, numpy as np, torch, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
w=wave.open(sys.argv[1]); audio=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; SR=16000
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; SEP=vocab['|']
# word entries: "display=align" (display '-' hidden). align text may contain spaces (several spoken words)
SEGS=[(0.0,4.5,"اگه=اگه سر و کارت=کارت با قوانین مالیاتیه=مالیاتیه این پست برای توئه=تویه"),
 (4.6,9.95,"می‌دونی=میدونی فرق هوش مصنوعی مالیاتی دهناد=دهناد اپ=اپ با بقیه‌ی=بقیه هوش مصنوعی‌ها=مصنوعیا چیه؟"),
 (9.85,14.8,"بقیه‌ی=بقیه هوش مصنوعی‌ها=مصنوعیا یه خلاصه‌ای=خلاصه+ای از همه‌ی=همه سایت‌ها=سایتا رو برای شما میارن"),
 (14.65,18.8,"و اصلاً=اصلا پایه‌ش=پایش اصلاً=اصلا درست و غلط بودنش برای شما مشخص نیست"),
 (18.85,25.0,"ولی هوش مصنوعی مالیاتی دهناد=دهناد اپ=اپ مستقیم به قوانین و بخشنامه‌های=بخشنامه+های مالیاتی وصله"),
 (24.85,29.85,"یعنی زمانی که شما داخلش سرچ انجام می‌دین=میدین اصلِ=اصل قوانین مالیاتی رو براتون میاره"),
 (29.7,32.2,"نه خلاصه و تفسیری از اون رو"),
 (32.15,35.25,"فقط تا یه ماه رایگانه و بعد یه ماه پولی میشه"),
 (35.2,39.5,"اگه لینک مستقیمشو می‌خوای=میخوای کلمه‌ی=کلمه اپ=اپ رو برام زیر کامنت کن")]
def norm(s):
    s=s.replace('‌','').replace('ي','ی').replace('ك','ک')
    return ''.join(ch for ch in s if ch in vocab or ch==' ')
out=[]
for a,b,text in SEGS:
    seg=audio[int(a*SR):int(b*SR)]
    inp=proc(seg,sampling_rate=SR,return_tensors='pt').input_values
    with torch.no_grad(): lp=torch.log_softmax(model(inp).logits[0],-1).numpy()
    T=lp.shape[0]; fdur=(len(seg)/SR)/T
    entries=[]
    for tok in text.split(' '):
        disp,al=(tok.split('=',1) if '=' in tok else (tok,tok))
        al=norm(al.replace('+',' ').replace('!','').replace('؟','').replace('.','').replace('۳۵',''))
        entries.append((disp,al.split()))
    # token sequence with word index per char
    toks=[];widx=[]
    for i,(d,parts) in enumerate(entries):
        for j,p in enumerate(parts):
            if toks: toks.append(SEP);widx.append(-1)
            for ch in p: toks.append(vocab[ch]);widx.append(i)
    # CTC viterbi
    L=len(toks); S=2*L+1; ext=[blank if s%2==0 else toks[s//2] for s in range(S)]
    NEG=-1e9; dp=np.full((T,S),NEG); bp=np.zeros((T,S),np.int32)
    dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
    for t in range(1,T):
        for s in range(S):
            c=[(dp[t-1,s],s)]
            if s>0: c.append((dp[t-1,s-1],s-1))
            if s>1 and ext[s]!=blank and ext[s]!=ext[s-2]: c.append((dp[t-1,s-2],s-2))
            v,k=max(c); dp[t,s]=v+lp[t,ext[s]]; bp[t,s]=k
    s=S-1 if dp[T-1,S-1]>dp[T-1,S-2] else S-2; path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
    first={};last={}
    for t,s in enumerate(path):
        if s%2==1:
            wi=widx[s//2]
            if wi>=0: first.setdefault(wi,t); last[wi]=t
    for i,(d,parts) in enumerate(entries):
        if i in first: out.append({'w':d,'s':round(a+first[i]*fdur,3),'e':round(a+(last[i]+1)*fdur,3),'seg':len([x for x in SEGS if x[0]<=a])-1})
    print(f'seg {a}-{b}: '+' | '.join(f"{x['w']} {x['s']:.2f}" for x in out if x['seg']==len([x for x in SEGS if x[0]<=a])-1),flush=True)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
