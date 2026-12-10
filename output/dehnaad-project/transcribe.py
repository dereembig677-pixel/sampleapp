import whisper, json, sys
m = whisper.load_model("large-v3")
r = m.transcribe(sys.argv[1], language="fa", word_timestamps=True,
    initial_prompt="دهناد، اپلیکیشن دهناد، آموزش، کسب و کار، سرمایه گذاری، بورس، درآمد")
json.dump(r, open("whisper.json","w"), ensure_ascii=False, indent=1)
for s in r["segments"]: print(f'{s["start"]:6.2f}-{s["end"]:6.2f} {s["text"]}')
