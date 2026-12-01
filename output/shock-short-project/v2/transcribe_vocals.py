import sys, json
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',compute_type='int8',cpu_threads=4)
P='رفقا، تعمیرگاه سفیرو، کمک‌فنر، مونوتیوب، افترمارکت، ایرانی‌سازی، چینی، تایلندی، استرالیایی، پروفندر، بامپ‌استاپ، نیتروژن، ولوم، سفتی و نرمی، گارانتی، ضمانت‌نامه، دلار، آفرود، ژاپنی، آمریکایی، آهن، فولاد، آلومینیوم، تراش، اوستا، ماشالله، دست‌خوش'
for f in sys.argv[1:]:
    segs,_=m.transcribe(f,language='fa',beam_size=8,vad_filter=True,vad_parameters=dict(min_silence_duration_ms=300),word_timestamps=True,initial_prompt=P,condition_on_previous_text=False)
    out=[]
    for s in segs:
        out.append({'start':s.start,'end':s.end,'text':s.text,'words':[{'w':w.word,'s':w.start,'e':w.end,'p':w.probability} for w in s.words]})
        print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}",flush=True)
    json.dump(out,open(f.replace('.wav','.json'),'w'),ensure_ascii=False,indent=1); print('DONE',f,flush=True)
