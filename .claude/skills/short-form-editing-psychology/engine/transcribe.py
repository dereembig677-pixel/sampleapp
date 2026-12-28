#!/usr/bin/env python3
"""Word-level transcript. transcribe.py in.(mp4|wav) out.json [--lang en|fa] [--model small.en|large-v3-turbo] [--hint "Names, jargon"]
Check every name and number by ear/eye afterwards: whisper mishears brand names. For Persian use a large model; if the user's
edit-video toolkit has a forced aligner, use that for final word times."""
import argparse, json
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--lang', default='en'); ap.add_argument('--model'); ap.add_argument('--hint', default='')
a = ap.parse_args()
from faster_whisper import WhisperModel
m = WhisperModel(a.model or ('small.en' if a.lang == 'en' else 'large-v3-turbo'), device='cpu', compute_type='int8', cpu_threads=4)
segs, _ = m.transcribe(a.src, language=a.lang, word_timestamps=True, initial_prompt=a.hint or None, condition_on_previous_text=False)
W = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3), 'p': round(w.probability, 2)} for s in segs for w in s.words]
for i in range(1, len(W)):  # times must never run backwards
    W[i]['s'] = max(W[i]['s'], W[i-1]['s'] + .02); W[i]['e'] = max(W[i]['e'], W[i]['s'] + .04)
json.dump({'lang': a.lang, 'words': W}, open(a.out, 'w'), ensure_ascii=False, indent=0)
print(' '.join(f"{i}:{w['w']}" for i, w in enumerate(W)))
low = [w['w'] for w in W if w['p'] < .5]
if low: print('\nCHECK (low confidence):', ', '.join(low))
