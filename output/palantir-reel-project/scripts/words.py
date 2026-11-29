import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
segs,_ = m.transcribe(sys.argv[1], language="en", beam_size=5, word_timestamps=True, vad_filter=False,
   initial_prompt="Jack Neel podcast with Professor Jiang. Palantir, Substack, databases, psychological profile, YouTube.")
W=[]
for s in segs:
    for w in s.words: W.append({"w":w.word,"s":round(w.start,3),"e":round(w.end,3),"p":round(w.probability,2)})
json.dump(W,open(sys.argv[2],"w"),ensure_ascii=False)
print(len(W))
