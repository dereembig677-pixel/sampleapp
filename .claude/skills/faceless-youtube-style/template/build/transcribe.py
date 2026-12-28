import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
prompt = "این ویدیو درباره‌ی کسب‌وکار، توسعه‌ی فردی، موفقیت، عادت‌ها، ذهنیت، پول، درآمد، کارآفرینی، انضباط، هدف و برند شخصی است."
for f in sys.argv[1:]:
    segs, info = m.transcribe(f, language="fa", initial_prompt=prompt, word_timestamps=True, vad_filter=True, beam_size=5)
    out = []
    for s in segs:
        out.append({"start": s.start, "end": s.end, "text": s.text, "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
        print(f"{s.start:7.2f}-{s.end:7.2f} {s.text}", flush=True)
    json.dump(out, open(f.rsplit('/',1)[-1] + ".json", "w"), ensure_ascii=False, indent=1)
