import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
prompt = "فرزام عابدینی، آموزش فیزیک دبیرستان، درست بیاموزیم، فیزیک در عمل، تحلیل آزمون ها، من اگر جای شما بودم، کنکور، تلگرام، وبسایت، دوره، ویدیو، پایه دهم، یازدهم، دوازدهم"
segs, info = m.transcribe(sys.argv[1], language="fa", initial_prompt=prompt, word_timestamps=True, vad_filter=True, beam_size=5)
out=[]
for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[{"w":w.word,"s":w.start,"e":w.end} for w in s.words]})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}", flush=True)
json.dump(out, open("transcript.json","w"), ensure_ascii=False, indent=1)
