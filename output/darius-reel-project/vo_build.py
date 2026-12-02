import json,subprocess,sys,numpy as np
from faster_whisper import WhisperModel
SRC="dl/raw/audio/Miami Circle Park 4.m4a"
# piece: (name, src_start, src_end, gap_after)
V30=[("p1",2.46,5.21,0.10),("p2",8.26,9.96,0.25),("p3b",37.12,41.97,0.12),("p4a",44.45,47.20,0.05),
     ("p4b",49.40,52.10,0.25),("p6",201.52,205.67,0.10),("p7a",256.85,258.02,0.0),("p7",269.80,271.80,0.25),("p8",286.06,290.46,0.8)]
V15=[("p1",2.46,5.21,0.10),("p2",8.26,9.96,0.20),("p6",201.52,205.67,0.20),("p8",286.06,290.46,0.8)]
def build(spec,out):
    sr=48000;parts=[];t=0;meta=[]
    for n,a,b,g in spec:
        y=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-to',str(b),'-i',SRC,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
        f=int(0.012*sr);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f)
        meta.append((n,t,len(y)/sr));parts+= [y,np.zeros(int(g*sr),np.float32)];t+=len(y)/sr+g
    y=np.concatenate(parts);y.tofile(out+'.f32')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i',out+'.f32',out+'.wav'])
    m=WhisperModel('small',device='cpu',compute_type='int8')
    segs,_=m.transcribe(out+'.wav',language='en',word_timestamps=True,initial_prompt="Alex Hormozi, Shark Tank, YouTube, trendsetter")
    words=[(w.word.strip(),round(w.start,3),round(w.end,3)) for s in segs for w in s.words]
    json.dump({'dur':len(y)/sr,'pieces':meta,'words':words},open(out+'.json','w'),indent=0)
    print(out,round(len(y)/sr,2));print(' '.join(f'{w}@{s:.2f}' for w,s,e in words))
build(V30,'ed/v30/vo');build(V15,'ed/v15/vo') if __import__('os').makedirs('ed/v15',exist_ok=True) is None else None
