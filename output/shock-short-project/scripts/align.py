# CTC forced alignment of corrected Persian transcript (wav2vec2 Persian), outputs words.json
import json, wave, numpy as np, torch, sys
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
SR=16000
AUD={}
for k in (1,2):
    w=wave.open(f'a{k}.wav'); AUD[k]=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id; SEP=vocab['|']
# word entries: "display=align" (display '-' hidden). align text may contain spaces (several spoken words)
SEGS=[(2,8.40,14.20,"میرید چهار هزار دلار، پنج=پین هزار دلار، سه هزار دلار پول می‌دید=میدید بدون گارانتی=گارانتیه"),
 (2,16.40,18.90,"تعمیراتش خدا‌تومن=خدا+تومن هزینه‌شه=هزینه+شه"),
 (1,37.70,39.85,"این افترمارکت=افتر+مارکت چینیه"),
 (1,42.70,45.50,"این افترمارکت=افتر+مارکت تایلندیه پروفندر"),
 (1,45.80,47.90,"این استرالیاییه"),
 (2,18.85,23.50,"به جای این چیزا، بیاید=بیایید این رو بگیرید"),
 (1,19.90,21.80,"از اول سال به این‌ور=این+ور"),
 (1,23.60,25.75,"توی توسعه‌ی=توسعه این کمک‌فنر=کمک+فنر"),
 (1,25.90,29.60,"مونوتیوب=منوتیوب افترمارکت=افتر+مارکت ولی ایرانی‌سازی=ایرانی+سازی"),
 (1,33.70,35.70,"کلاً=کلا ایرانیه"),
 (2,96.60,101.60,"شما با این ولوم می‌تونید=میتونید نرمی و سفتی کمک‌فنرتون=کمک+فنرتون رو تنظیم کنید"),
 (2,56.10,57.05,"هشت حالت"),
 (2,60.20,63.25,"نیتروژن می‌خوره،=میخوره گاز نیتروژن می‌خوره=میخوره بهش"),
 (2,101.90,108.10,"دیگه این‌که=این+که این چه‌جوری=چجوری ساخته شده… دیگه این برمی‌گرده=بر+میگرده به ما"),
 (2,112.60,117.75,"اگه از این‌جور=اینجور محتواها دوست دارید لایک و سابسکرایب کنید")]
def norm(s):
    s=s.replace('‌','').replace('ي','ی').replace('ك','ک')
    return ''.join(ch for ch in s if ch in vocab or ch==' ')
out=[]
for si,(c,a,b,text) in enumerate(SEGS):
    audio=AUD[c]; seg=audio[int(a*SR):int(b*SR)]
    inp=proc(seg,sampling_rate=SR,return_tensors='pt').input_values
    with torch.no_grad(): lp=torch.log_softmax(model(inp).logits[0],-1).numpy()
    T=lp.shape[0]; fdur=(len(seg)/SR)/T
    entries=[]
    for tok in text.split(' '):
        disp,al=(tok.split('=',1) if '=' in tok else (tok,tok))
        al=norm(al.replace('+',' ').replace('!','').replace('؟','').replace('.','').replace('…','').replace('،',''))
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
        if i in first: out.append({'w':d,'s':round(a+first[i]*fdur,3),'e':round(a+(last[i]+1)*fdur,3),'seg':si,'clip':c})
    print(f'seg{si} c{c} {a}-{b}: '+' | '.join(f"{x['w']} {x['s']:.2f}-{x['e']:.2f}" for x in out if x['seg']==si),flush=True)
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=0)
