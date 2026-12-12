# CTC forced alignment of corrected Persian transcript (wav2vec2 Persian), outputs words.json
import json, wave, numpy as np, torch, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
w=wave.open(sys.argv[1]); audio=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; SR=16000
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; SEP=vocab['|']
# word entries: "display=align" (display '-' hidden). align text may contain spaces (several spoken words)
SEGS=[(0.0,4.85,"حسابدار، سرپرست حسابداری و مدیر مالی چه تفاوتی با هم دارن؟"),
 (4.8,6.05,"سرپرست حسابداری"),
 (6.0,10.25,"سرپرست حسابداری روی عملکرد حسابدارا نظارت می‌کنه=میکنه"),
 (10.15,13.4,"سیستم حسابداری رو نظارت و بررسی می‌کنه=میکنه"),
 (13.3,18.35,"و وظایف رو بین بقیه حسابدارا تقسیم و به هر کدوم از اونا ارجاع می‌ده=میده"),
 (18.25,23.45,"در واقع مطمئن می‌شه=میشه کارهای=کارهای حسابداری طبق اصول و درست داره انجام می‌شه=میشه"),
 (23.35,26.8,"یعنی اطلاعات مالی رو منظم و دقیق ثبت می‌کنه=میکنه"),
 (26.75,27.6,"حسابدار"),
 (27.5,35.45,"حسابدار مسئول ثبت و بررسی کلیه اسناد مالی، مغایرت بانکی و مغایرت‌گیری=مغایرت+گیری -=و طرف حساب‌هاست=حساب+ها+است"),
 (35.35,36.35,"مدیر مالی"),
 (36.25,40.3,"مدیر مالی نگاه کلی به وضعیت مالی مجموعه داره"),
 (40.2,44.9,"گزارش‌های=گزارش+های مالی رو تجزیه تحلیل می‌کنه،=میکنه نقدینگی رو مدیریت می‌کنه=میکنه"),
 (44.8,51.0,"و تحلیل گزارش‌های=گزارش+های مالی رو برای تصمیم‌گیری=تصمیم+گیری به اعضای هیئت=هیات مدیره ارائه می‌ده=میده"),
 (50.9,55.4,"برای آموزش نکات کاربردی بیشتر، پیج ما رو حتماً=حتما فالو داشته باشید")]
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
        al=norm(al.replace('+',' ').replace('!','').replace('؟','').replace('.','').replace('،',''))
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
