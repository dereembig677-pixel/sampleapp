import torch, json, numpy as np, subprocess
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M="jonatasgrosman/wav2vec2-large-xlsr-53-persian"
proc=Wav2Vec2Processor.from_pretrained(M); model=Wav2Vec2ForCTC.from_pretrained(M).eval()
vocab=proc.tokenizer.get_vocab(); sep=vocab.get("|"); blank=proc.tokenizer.pad_token_id
full=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","src/a16.wav","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,dtype=np.float32)
SEG=[(16.7,25.3,"طراحها سعی کردن ماشین رو طراحی کنن که تو زمان خودش بیشتر شبیه یک کراساوور کانسپت باشه تا معمولی و واقعا همینجوریه"),
(25.1,36.4,"چانگان یونیتی اولین محصول خانواده یونی خودرویه که در زمان عرضه کمتر از هفت ماه تونست بیش از شصت و هشت هزار دستگاه ازش تولید بشه"),
(36.2,45.5,"یه موتور یک و نیم لیتری توربو داره صد و هشتاد اسب بخار قدرت سیصد نیوتن متر گشتاور و یه جعبه دنده هفت سرعته دو کلاچه تر داره"),
(45.6,51.7,"این ماشین دو هزار و بیست و شش وارداتیه و کیفیتش واقعا خوبه شما باید از نزدیک ببینیدش"),
(53.2,58.7,"این فضای داخل کابین یونیتی مونه دو تا مانیتور ده اینچه به هم پیوسته دارید"),
(58.5,67.3,"سقف پانورامای یه تیکه دارید صندلیهاش اسپورت برقی گرم کن سرد کن هم دارن رادار جلو بین خطوط رو دارید"),
(67.1,75.1,"توی این ماشین دوربین سیصد و شصت درجه رو هم دارید از اینجا میتونید مود رانندگیتون رو روی اکو نرمال و اسپورت بذارید"),
(74.9,79.75,"یه فرمون ته تخت خوشدست هم داره این ماشین خیلی باحاله"),
(80.9,88.1,"این لیور دنده رو نگاه کن چقدر باحاله این ماشین علاوه بر سیستم صوتی که هشت تا بلندگو داره پارک هوشمند هم داره"),
(87.9,94.0,"یعنی شما با ریموت که اینجاست میتونید ماشین رو پارک کنید دیگه چی میخواید از این بهتر"),
(100.0,103.8,"رینگای ماشین بیست اینچه تایر کانتیننتال داره ماشین دیفرانسیل جلوه"),
(103.7,108.6,"خدمات و گارانتی این ماشین توسط شرکت آریان موتور داره انجام میشه"),
(108.5,115.75,"و مجموعه تجارت خودرو خسروانی هم و تیکه هم یه تعمیرگاه خیلی بزرگ داره برای خدمات به این ماشین"),
(115.6,123.6,"بازم میگم این شرایط فروش اقساطی مختص مجموعه تجارت خودرو خسروانیه برای کسب اطلاعات بیشتر"),
(123.6,127.3,"کپشن رو مطالعه کنید نظرتون درموردش چیه")]
def align(a,b,text):
    wav=full[int(a*16000):int(b*16000)]; words=text.split()
    with torch.no_grad(): em=torch.log_softmax(model(proc(wav,sampling_rate=16000,return_tensors="pt").input_values).logits,-1)[0].numpy()
    toks=[];wid=[]
    for i,w in enumerate(words):
        for c in w:
            if c in vocab: toks.append(vocab[c]); wid.append(i)
        if i<len(words)-1: toks.append(sep); wid.append(-1)
    ext=[blank]
    for t in toks: ext+=[t,blank]
    ext=np.array(ext); T,S=em.shape[0],len(ext)
    allow2=np.zeros(S,bool); allow2[2:]=(ext[2:]!=blank)&(ext[2:]!=ext[:-2])
    dp=np.full(S,-1e18); dp[0]=em[0,ext[0]]; dp[1]=em[0,ext[1]]; bp=np.zeros((T,S),np.int32)
    idx=np.arange(S)
    for t in range(1,T):
        c0=dp; c1=np.concatenate([[-1e18],dp[:-1]]); c2=np.where(allow2,np.concatenate([[-1e18,-1e18],dp[:-2]]),-1e18)
        st=np.stack([c0,c1,c2]); k=st.argmax(0); dp=st.max(0)+em[t,ext]; bp[t]=idx-k
    s=S-1 if dp[S-1]>dp[S-2] else S-2; path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s; s=bp[t,s]
    fr=len(wav)/16000/T; sp={}
    for t,s in enumerate(path):
        if s%2==1:
            w=wid[(s-1)//2]
            if w>=0: sp.setdefault(w,[t*fr,(t+1)*fr]); sp[w][1]=(t+1)*fr
    return [[words[i],round(a+sp[i][0],3),round(a+sp[i][1],3)] for i in range(len(words)) if i in sp]
out=[]
for a,b,t in SEG:
    r=align(a,b,t); out+=r; print(" ".join(f"{w}({s:.2f})" for w,s,e in r))
json.dump(out,open("words_ctc.json","w"),ensure_ascii=False)
