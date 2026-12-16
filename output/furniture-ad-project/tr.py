import sys
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
segs, info = m.transcribe(sys.argv[1], language="fa", word_timestamps=True, beam_size=5,
    initial_prompt="تبلیغ فروشگاه مبلمان. مبل، مبل کلاسیک، مبل راحتی، صندلی، سرویس، شوروم، تخفیف، قیمت، کیفیت، طراحی.")
for s in segs:
    print(f"[{s.start:.2f}-{s.end:.2f}] {s.text}")
    for w in s.words: print(f"   {w.start:.2f}-{w.end:.2f} {w.word} ({w.probability:.2f})")
