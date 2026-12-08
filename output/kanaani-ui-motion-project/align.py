# CTC forced alignment (wav2vec2 Persian). Output phrases.json: [{a,b,spk,w:[[disp,s,e],...]}]
import json, wave, numpy as np, torch, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
w=wave.open(sys.argv[1]); audio=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; SR=16000
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; SEP=vocab['|']
SEGS=[(0.0,5.45,"من رتبه کنکورم ۲۹۰۰=دو+هزار+و+نهصد / ریاضی شد / خوب بوده / بزرگ‌ترین لطمه‌ای=لطمه+ای که"),
(5.4,10.45,"اون موقع / تو مثلاً=مثلا ۱۸=هجده سالگی / فکر می‌کردم=میکردم خوردم / انتخاب رشته داغونم بود"),
(10.4,13.0,"چرا؟=چرا / چونکه من / مثل این احمقا"),
(13.3,16.45,"گفتم که / من می‌رم=میرم / برق الکترونیک می‌خونم=میخونم"),
(16.4,19.95,"که یه روز / کمپانی و / کارخونه خودمو بزنم / گوشی تولید کنم"),
(19.95,24.45,"یه بچه ۱۷=هفده ۱۸=هجده ساله / مثلاً=مثلا شما در نظر بگیرید / ۱۰=ده سال پیش دیگه"),
(24.6,27.0,"و من می‌گفتم=میگفتم که / اینو دوستش دارم"),
(27.2,29.2,"و اون مشاور…=مشاور"),
(29.6,35.5,"عزیزی که / این کارو کرد / الان که / بنده‌خدا=بنده+خدا رو اصلاً=اصلا / اسمشم یادم نیست"),
(35.6,41.95,"یک کلمه / به من نمی‌گفتش=نمیگفتش / که آقا / مثلاً=مثلا می‌خوای=میخوای بری / اینو بخونی / که چی بشه؟=بشه / که من بهش بگم / کارخونه می‌خوام=میخوام بزنم"),
(41.95,47.45,"بعد بگه / بابا احمق / تو تولید / مثلاً=مثلا موبایل / یه چیزای=چیز دیگه‌ست=هایته / مگه برق الکترونیک / مگه می‌خواد؟!=میخواد"),
(47.45,51.0,"بعد می‌گفتم=میگفتم / عه مثلاً=مثلا / این چیزا رو می‌خواد؟=میخواد"),
(51.0,57.45,"یعنی یه ذره / اگه بهم بینش می‌داد=میداد / من با ۲۹۰۰=دو+هزار+و+نهصد / به جای اینکه برم / برق دانشگاه قم / که یه دانشگاه تفکیکیه=تفکیکه"),
(57.45,64.0,"که ما / ۱۲=دوازده سال پسر / تو مدرسه دیدیم / ۴=چهار سال هم / قرار بود بریم / پسر تو دانشگاه ببینیم"),
(64.0,72.42,"به جای اونجا / یه مدیریت می‌زدم=میزدم / دانشگاه تهران / نمیاوردم؟=نمیاوردم / دانشگاه علامه / نمیاوردم؟=نمیاوردم / حالا علامه نه / بهشتی نمیاوردم؟=نمیاوردم / خدایی یه مدیریت / میاوردم دیگه")]
def norm(s):
    s=s.replace('‌','').replace('ي','ی').replace('ك','ک').replace('أ','ا')
    return ''.join(ch for ch in s if ch in vocab or ch==' ')
out=[]
for a,b,text in SEGS:
    seg=audio[int(a*SR):int(b*SR)]
    inp=proc(seg,sampling_rate=SR,return_tensors='pt').input_values
    with torch.no_grad(): lp=torch.log_softmax(model(inp).logits[0],-1).numpy()
    T=lp.shape[0]; fdur=(len(seg)/SR)/T
    entries=[]; ph=0
    for tok in text.split(' '):
        if tok=='/': ph+=1; continue
        disp,al=(tok.split('=',1) if '=' in tok else (tok,tok))
        entries.append((disp,norm(al.replace('+',' ')).split(),ph))
    toks=[];widx=[]
    for i,(d,parts,_) in enumerate(entries):
        for p in parts:
            if toks: toks.append(SEP);widx.append(-1)
            for ch in p: toks.append(vocab[ch]);widx.append(i)
    L=len(toks); S=2*L+1; ext=np.array([blank if s%2==0 else toks[s//2] for s in range(S)])
    NEG=-1e9; dp=np.full((T,S),NEG); bp=np.zeros((T,S),np.int32)
    dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
    allow2=np.array([s>1 and ext[s]!=blank and ext[s]!=ext[s-2] for s in range(S)])
    for t in range(1,T):
        p0=dp[t-1]; p1=np.concatenate([[NEG],p0[:-1]]); p2=np.concatenate([[NEG,NEG],p0[:-2]]); p2=np.where(allow2,p2,NEG)
        st=np.stack([p0,p1,p2]); k=st.argmax(0); dp[t]=st.max(0)+lp[t,ext]; bp[t]=np.arange(S)-k
    s=S-1 if dp[T-1,S-1]>dp[T-1,S-2] else S-2; path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
    first={};last={}
    for t,s in enumerate(path):
        if s%2==1:
            wi=widx[s//2]
            if wi>=0: first.setdefault(wi,t); last[wi]=t
    phr={}
    for i,(d,parts,p) in enumerate(entries):
        phr.setdefault(p,[]).append([d,round(a+first[i]*fdur,3),round(a+(last[i]+1)*fdur,3)])
    for p in sorted(phr):
        ws=phr[p]; out.append({'a':ws[0][1],'b':ws[-1][2],'w':ws})
        print(f"{ws[0][1]:6.2f}-{ws[-1][2]:6.2f} "+' '.join(x[0] for x in ws),flush=True)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
