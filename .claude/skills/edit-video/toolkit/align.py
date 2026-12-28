# python3 align.py audio_16k_mono.wav segs.json words.json     segs.json = [[start, end, "corrected text"], ...] (rough times are enough, +-0.3 s)
# With no arguments it runs the original Dehnaad job below. Spell numbers out in the text (or add them to `spoken`).
import sys, json, numpy as np, torch, scipy.io.wavfile as w
CLI=sys.argv[1:4] if len(sys.argv)>3 else None
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
S='/tmp/claude-0/s/175998105372/scratchpad/'
M='jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
vocab=proc.tokenizer.get_vocab(); blank=proc.tokenizer.pad_token_id
sr,a=w.read(CLI[0] if CLI else S+'src/raw16k.wav'); a=a.astype(np.float32)/32768
# corrected segments (start,end,text) - times from whisper, text corrected
segs=[(0.0,1.76,"حقوق‌های ما کی واریز می‌شه؟"),
(1.76,3.74,"اضافه‌کاری من حساب شده؟"),
(3.74,6.34,"من این ماه فقط یه روز مرخصی رفتم، درسته؟"),
(6.34,10.44,"من حسابدارم، پاسخگوی ۲۴ ساعته که نیستم!"),
(10.44,14.40,"با نرم‌افزار حقوق و دستمزد دهناد، کارمندان می‌تونن به‌راحتی"),
(14.40,17.44,"از طریق کارتابل‌شون، کارکردهاشونو ببینن"),
(17.44,23.48,"کارکردهایی از قبیل اضافه‌کاری، حقوق و دستمزد و حتی بیمه و مالیاتی که براشون رد شده"),
(23.48,29.0,"و دیگه نیاز ندارن که بابت هر کدوم از این مسائل به سمت حسابدار برن و از حسابدار درخواست کنن"),
(29.0,33.8,"اینم بهتون بگم، دیگه آخر ماه قرار نیست کلی سؤال از حسابدار پرسیده بشه"),
(33.8,36.70,"برای اطلاعات بیشتر عدد ۱ رو کامنت کن")]
if CLI: segs=[tuple(x) for x in json.load(open(CLI[1]))]
spoken={'۲۴':'بیست و چهار','۱':'یک'}
def norm(word):
    t=spoken.get(word.strip('،؟!'),word)
    t=t.replace('\u200c','').replace('ك','ک').replace('ي','ی').replace('ؤ','و').replace('ئ','ی').replace('أ','ا').replace('آ','آ')
    return ''.join(ch for ch in t if ch in vocab or ch==' ')
out=[]
for s,e,text in segs:
    s0=max(0,s-0.25); e0=min(len(a)/sr,e+0.25)
    x=a[int(s0*sr):int(e0*sr)]
    iv=proc(x,sampling_rate=16000,return_tensors='pt').input_values
    with torch.no_grad(): lp=torch.log_softmax(model(iv).logits[0],-1).numpy()
    T=lp.shape[0]; fd=(e0-s0)/T
    words=text.split()
    toks=[];wid=[]
    for i,wd in enumerate(words):
        n=norm(wd).replace(' ','|')
        for ch in n:
            toks.append(vocab[ch]); wid.append(i)
        if i<len(words)-1: toks.append(vocab['|']); wid.append(-1)
    L=len(toks); ext=[blank]
    for t in toks: ext+= [t,blank]
    N=len(ext); NEG=-1e9
    dp=np.full((T,N),NEG); bp=np.zeros((T,N),int)
    dp[0,0]=lp[0,ext[0]]; dp[0,1]=lp[0,ext[1]]
    for t in range(1,T):
        for j in range(N):
            c=[(dp[t-1,j],j)]
            if j>0: c.append((dp[t-1,j-1],j-1))
            if j>1 and ext[j]!=blank and ext[j]!=ext[j-2]: c.append((dp[t-1,j-2],j-2))
            v,k=max(c); dp[t,j]=v+lp[t,ext[j]]; bp[t,j]=k
    j=N-1 if dp[T-1,N-1]>dp[T-1,N-2] else N-2
    path=[0]*T
    for t in range(T-1,-1,-1):
        path[t]=j; j=bp[t,j]
    ws={}
    for t,j in enumerate(path):
        if j%2==1:
            i=wid[(j-1)//2]
            if i>=0:
                ws.setdefault(i,[t,t]); ws[i][1]=t
    for i,wd in enumerate(words):
        if i in ws: out.append(dict(w=wd,s=round(s0+ws[i][0]*fd,3),e=round(s0+(ws[i][1]+1)*fd,3)))
        else: out.append(dict(w=wd,s=None,e=None))
json.dump(out,open(CLI[2] if CLI else S+'work/words.json','w'),ensure_ascii=False,indent=0)
for o in out: print(o['w'],o['s'],o['e'])
