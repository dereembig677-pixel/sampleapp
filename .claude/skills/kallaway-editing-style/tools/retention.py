#!/usr/bin/env python3
"""Content-psychology plan from a transcript. retention.py words.json plan.json [--hook-end auto] ; retention.py check spec.json words.json
Finds the hook (first idea, must land inside 5-7 s), its type, proof line, pivot lines (face), chapters, and proposes ONE scene type per line,
never more than two graphics in a row. The output is a first draft for the human plan (feed it to engine/plan.py --suggest), not the final plan."""
import json, re, sys
LEX = {'pain': r"\b(lose|losing|loses|mistake\w*|wrong|fail\w*|stuck|struggl\w*|waste\w*|hate|problem|bad|kill\w*|ruin\w*|cheap)\b|اشتباه|خراب|مشکل|ضرر|هدر", 'fear': r"\b(before it'?s too late|danger\w*|never again|warning|stop|risk\w*|scary|die|dead)\b|خطر|دیر|هشدار|بترس", 'desire': r"\b(easiest|grow|money|best|fast\w*|secret|more|win|free|how to|addicted|rich|viral|double)\b|بهترین|راحت|پول|رشد|رایگان|سریع", 'question': r"\?|؟|\b(why|what if|how come)\b|چرا|چطور"}
PIVOT = r"(here'?s the (thing|key|good news|problem)|check this out|but wait|now here'?s|the (truth|problem) is|so what do you do|let me (show|explain)|think about it)|نکته|ولی|اما|حالا ببین|حقیقت"
ORD = r"\b(number (one|two|three|four|five|\d)|first(ly)?|second(ly)?|third(ly)?|step (one|two|three|\d)|finally)\b|^(اول|دوم|سوم|چهارم|پنجم|آخر|شماره)"
PROOF = r"\b(i (used|grew|made|did)|we (used|grew|made)|worked for|clients?|study|studies|years?|\d[\d,.]*%?)\b|نتیجه|تجربه|مشتری|درصد|سال"; CTA = r"\b(comment|follow|subscribe|link|send it|dm|download)\b|کامنت|فالو|لینک|دایرکت"; CONC = r"\b(so |that'?s why|which means|in short|fix these|now you know)|پس|خلاصه|یعنی"
OBJ = r"\b(phone|money|video|calendar|brain|clock|email|button|chart|graph|percent|\d+%?|people|users?|bed|book|gym|house|car|product)\b|پول|گوشی|ویدیو|ساعت|درصد|نفر"; UP = r"\b(up|grow\w*|rise\w*|more|increase\w*|down|drop\w*|less|falls?)\b|بیشتر|کمتر|رشد|افت|بالا|پایین"
def lines(W):
    L = [[0]]
    for i in range(1, len(W)):
        L.append([i]) if re.search(r'[.?!؟]$', W[i-1]['w']) or W[i]['s'] - W[i-1]['e'] > .5 or len(L[-1]) >= 20 or (len(L[-1]) >= 5 and re.search(r'[,،;:]$', W[i-1]['w'])) else L[-1].append(i)
    return L
def plan(W):
    L, out, chap, run = lines(W), [], 0, 0
    for n, l in enumerate(L):
        t = ' '.join(W[k]['w'] for k in l); lo = t.lower(); s, e = W[l[0]]['s'], W[l[-1]]['e']; r = {'words': [l[0], l[-1]], 'text': t, 's': s, 'e': round(e, 2)}
        if n == 0: ty = [k for k in ('question', 'fear', 'pain', 'desire') if re.search(LEX[k], lo)] or ['statement']; r.update(role='hook: ' + '/'.join(ty), scene='Captions + UI', idea='Frame 0 already moving. Put the exact words that make people stay on screen, plus the hook element drawn literally.')
        elif re.search(ORD, lo): chap += 1; r.update(role=f'chapter {chap}', scene='Captions + UI', idea=f'Same chapter UI as the others; item {chap} fills on the ordinal, title under it.')
        elif re.search(PIVOT, lo): r.update(role='pivot', scene='Captions only', idea='Back to the face: this is the rest. Key phrase big, nothing else.')
        elif re.search(CTA, lo) and n >= len(L) - 2: r.update(role='CTA', scene='Captions + UI', idea='CTA card with the one word or action.')
        elif re.search(CONC, lo) or n == len(L) - 1: r.update(role='conclusion', scene='Captions only', idea='Face + strongest phrase. The end should flow into the first line (loop).')
        elif n <= 2 and re.search(PROOF, lo): r.update(role='proof', scene='Full screen', idea='Show the proof: number counting, account, result.')
        elif re.search(UP, lo): r.update(role='change', scene='Full screen', idea='Graph or two bars that move on the verb.')
        elif re.search(OBJ, lo): m = re.search(OBJ, lo).group(0); r.update(role='object', scene='Half screen', idea=f'One object in the centre: {m}. It reacts on the verb.')
        else: r.update(role='value', scene='Full screen', idea='What picture would explain this with the sound off?')
        g = r['scene'] in ('Full screen', 'Half screen', 'B-roll'); run = run + 1 if g else 0
        if run == 3: r.update(scene='Captions only', idea='Third graphic in a row: rest on the face here. ' + r['idea']); run = 0
        out.append(r)
    return out
def report(W, P):
    d = W[-1]['e']; hook = P[0]; msg = [f"length {d:.1f} s, {len(P)} lines", f"hook ends at {hook['e']:.1f} s ({hook['role']})" + (' OK' if hook['e'] <= 5 else ' LATE: cut words before the point' if hook['e'] > 7 else ' borderline (5-7 s window)')]
    piv = next((p for p in P if p['role'] == 'pivot'), None); msg.append(f"face pivot at {piv['s']:.1f} s" if piv else 'no pivot line found: choose where the hook hands over to the body'); ch = [p for p in P if p['role'].startswith('chapter')]; msg.append(f"{len(ch)} chapters" + (': ' + ', '.join(f"{c['s']:.1f}" for c in ch) if ch else ' (add on-screen chapters if the body has parts)'))
    for a in P:
        if a['e'] - a['s'] > 3.5: msg.append(f"line at {a['s']:.1f} s lasts {a['e'] - a['s']:.1f} s: needs a second visual state inside it")
    face = sum(p['e'] - p['s'] for p in P if p['scene'].startswith('Captions')); msg.append(f"on the face {face / d:.0%} of the time"); return msg
if __name__ == '__main__':
    if sys.argv[1] == 'check':
        S = json.load(open(sys.argv[2]))['scenes']; W = json.load(open(sys.argv[3]))['words']; t = [0 if i == 0 else W[s['w']]['s'] for i, s in enumerate(S)] + [W[-1]['e']]; run = 0; bad = []; note = []
        for i, s in enumerate(S):
            face = s['type'] in ('aroll', 'kword', 'half') or s.get('split'); run = 0 if face else run + 1
            if run == 3: note.append(f"note: three graphics in a row at {t[i]:.1f} s, consider a face rest")
            ev = sorted([t[i], t[i+1]] + [W[p['w']]['s'] for p in s.get('pages', []) if 'w' in p] + [min(max(W[int(m)]['s'], t[i]), t[i+1]) for m in re.findall(r'"@(\d+)', json.dumps(s))]); g = max(b - a for a, b in zip(ev, ev[1:]))
            if g > 3: bad.append(f"scene {i} ({s['type']}): {g:.1f} s without a new state")
        face = sum(b - a for a, b, s in zip(t, t[1:], S) if s['type'] in ('aroll', 'kword', 'half') or s.get('split')); print(f'{len(S)} scenes, average {t[-1] / len(S):.1f} s, speaker visible {face / t[-1]:.0%}'); print('\n'.join(note + bad) or 'pacing OK') if note or bad else print('pacing OK'); raise SystemExit(bool(bad))
    D = json.load(open(sys.argv[1])); P = plan(D['words']); json.dump({'lines': P}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print('\n'.join(report(D['words'], P))); print('\n'.join(f"{p['s']:6.1f}  {p['role']:<16} {p['scene']:<14} {p['text']}" for p in P))
