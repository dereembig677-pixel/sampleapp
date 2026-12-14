from faster_whisper import WhisperModel
import json
m=WhisperModel("large-v3",device="cpu",compute_type="int8")
segs,_=m.transcribe("src/a16.wav",language="fa",beam_size=5,word_timestamps=True,vad_filter=False,
 initial_prompt="تجارت خودرو خسروانی، نمایشگاه خودرو، شاسی‌بلند، اسب بخار، نیوتن‌متر گشتاور، هشت سیلندر، توربو، هیبرید، فاصله محورها، میلی‌متر، رینگ، کاپ‌هولدر، چرم، سانروف، پانوراما، قسط، اقساط، نظرتون درموردش چیه")
out=[]
with open("transcript.txt","w") as f:
  for s in segs:
    f.write(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}\n")
    out.append({"s":s.start,"e":s.end,"t":s.text.strip(),"w":[[w.word.strip(),w.start,w.end] for w in s.words]})
json.dump(out,open("whisper.json","w"),ensure_ascii=False)
