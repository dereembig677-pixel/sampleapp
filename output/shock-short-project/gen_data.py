# Builds data.js for gfx.html from the force-aligned output-timeline words (outwords.json).
# Subtitle phrases are defined by word ranges, so every phrase starts/ends on real aligned word times.
# usage: python3 gen_data.py <outwords.json> <data.js>
import json, sys
W = json.load(open(sys.argv[1]))
words = [w['w'] for w in W]
def find(seq, start=0):
    seq = seq.split()
    for i in range(start, len(words)):
        if [x.strip('،…') for x in words[i:i + len(seq)]] == [x.strip('،…') for x in seq]: return i, i + len(seq) - 1
    raise SystemExit('phrase not found: ' + ' '.join(seq))
# (text as displayed, aligned words to locate, highlighted words). Display text keeps correct spelling (ZWNJ etc.).
PH = [
    ('تعمیراتش', 'تعمیراتش', []),
    ('خدا تومن هزینه‌شه', 'خدا‌تومن هزینه‌شه', ['خدا', 'تومن']),
    ('به جای این چیزا،', 'به جای این چیزا،', []),
    ('بیاید این رو بگیرید', 'بیاید این رو بگیرید', ['این']),
    ('از اول سال به این‌ور', 'از اول سال به این‌ور', []),
    ('توی توسعه‌ی این کمک‌فنر', 'توی توسعه‌ی این کمک‌فنر', ['کمک‌فنر']),
    ('مونوتیوب افترمارکت،', 'مونوتیوب افترمارکت', []),
    ('ولی ایرانی‌سازی', 'ولی ایرانی‌سازی', ['ایرانی‌سازی']),
    ('شما با این ولوم', 'شما با این ولوم', ['ولوم']),
    ('می‌تونید نرمی و سفتی', 'می‌تونید نرمی و سفتی', ['نرمی', 'سفتی']),
    ('کمک‌فنرتون رو تنظیم کنید', 'کمک‌فنرتون رو تنظیم کنید', []),
    ('دیگه این‌که', 'دیگه این‌که', []),
    ('این چه‌جوری ساخته شده…', 'این چه‌جوری ساخته شده…', []),
    ('دیگه این برمی‌گرده', 'دیگه این برمی‌گرده', []),
    ('به ما', 'به ما', ['به', 'ما']),
    ('اگه از این‌جور محتواها', 'اگه از این‌جور محتواها', []),
    ('دوست دارید', 'دوست دارید', []),
    ('لایک و سابسکرایب کنید', 'لایک و سابسکرایب کنید', ['لایک', 'سابسکرایب']),
]
LEAD, TAIL, GAP = 0.05, 0.30, 0.40   # appear 3 frames early; hold after last word; gaps longer than this hide the pill
def map_times(disp, a, b):
    # one start time per DISPLAYED word; a displayed word that is part of a larger aligned word
    # (e.g. «خدا» «تومن» from the aligned «خدا‌تومن») takes that aligned word's time
    norm = lambda s: s.replace('\u200c', '').strip('،…')
    al = [(norm(W[i]['w']), W[i]['s']) for i in range(a, b + 1)]; k, rest, out = 0, '', []
    for d in disp.split():
        d = norm(d); txt, ts = al[min(k, len(al) - 1)]
        out.append(round(ts - LEAD, 3)); rest = (rest or txt)
        rest = rest[len(d):] if rest.startswith(d) else ''
        if not rest: k += 1
    return out
out, pos = [], 0
for disp, find_txt, hl in PH:
    a, b = find(find_txt, pos); pos = b + 1
    out.append(dict(t=disp, s=round(W[a]['s'] - LEAD, 3), e=round(W[b]['e'] + TAIL, 3), hl=hl,
                    ws=map_times(disp, a, b)))
for i in range(len(out) - 1):   # chain phrases that follow closely so the pill morphs instead of blinking
    if out[i + 1]['s'] - (out[i]['e'] - TAIL) < GAP: out[i]['e'] = out[i + 1]['s']; out[i]['chain'] = True
# the word times every hero graphic is keyed to
key = {f"{w['piece']}:{w['w']}": round(w['s'], 3) for w in W}
open(sys.argv[2], 'w').write('const SUBS=' + json.dumps(out, ensure_ascii=False) + ';\nconst KEY=' + json.dumps(key, ensure_ascii=False) + ';\n')
for p in out: print(f"{p['s']:6.2f}-{p['e']:6.2f} {'~' if p.get('chain') else ' '} {p['t']}")
