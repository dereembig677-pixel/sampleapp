# Builds data2.js for gfx2.html: output-timeline words, subtitle phrases, face boxes and object tracks.
# Timeline: clip 1 complete, then clip 2 complete, overlapping by OV frames for the line-wipe transition.
# usage: python3 gen2.py <words.json> <faces1.json> <faces2.json> <tracks.json> <out data2.js>
import json, sys
FPS = 60000 / 1001; N1, N2, OV = 3159, 7621, 24
T2 = (N1 - OV) / FPS                       # clip-2 time 0 in output seconds
TOTAL = N1 + N2 - OV
words = json.load(open(sys.argv[1]))
def ot(clip, t): return t if clip == 1 else t + T2
# tokens by segment (hidden ones kept so hero cues can reference exact positions)
SEG = {}
for w in words: SEG.setdefault(w['seg'], []).append(dict(w=w['w'], s=round(ot(w['clip'], w['s']), 3), e=round(ot(w['clip'], w['e']), 3), hidden=w['hidden']))
# ---- subtitle phrases: 1-3 words, break at punctuation / pauses / length ----
PUNCT = ('،', '!', '؟', '…', '.')
# manual chunk sizes where meaning needs it (segment index -> word counts per phrase, visible words only)
OVERRIDE = {4: [3, 4], 12: [2], 19: [4], 23: [2, 2, 4], 35: [2, 4], 46: [2, 4], 20: [2, 3, 2, 3, 4, 2], 21: [1, 3, 3, 3, 2, 2], 22: [3, 1, 3], 45: [4, 4, 4], 50: [4, 2, 4]}
def balanced(n):
    if n <= 3: return [n]
    k = -(-n // 3); base, extra = divmod(n, k); return [base + (1 if i < extra else 0) for i in range(k)]
phr = []
for si in sorted(SEG):
    toks = [t for t in SEG[si] if not t['hidden']]
    if si in OVERRIDE:
        sizes = OVERRIDE[si]; assert sum(sizes) == len(toks), (si, len(toks), [t['w'] for t in toks])
        groups, i = [], 0
        for n in sizes: groups.append(toks[i:i + n]); i += n
    else:
        clauses, cur = [], []
        for i, t in enumerate(toks):
            cur.append(t); nxt = toks[i + 1] if i + 1 < len(toks) else None
            if nxt is None or t['w'].endswith(PUNCT) or nxt['s'] - t['e'] > 0.45: clauses.append(cur); cur = []
        groups = []
        for c in clauses:
            i = 0
            for n in balanced(len(c)): groups.append(c[i:i + n]); i += n
    for g in groups: phr.append(dict(seg=si, ws=[dict(w=x['w'], s=x['s'], e=x['e']) for x in g]))
LEAD, TAIL = 0.05, 0.28
for i, p in enumerate(phr):
    p['s'] = round(p['ws'][0]['s'] - LEAD, 3)
    e = p['ws'][-1]['e'] + TAIL
    if i + 1 < len(phr): e = min(e, phr[i + 1]['ws'][0]['s'] - LEAD)
    p['e'] = round(e, 3)
# ---- faces: every 4th output frame, boxes in output px ----
F1, F2 = json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
def faces_at(F, n):
    k = (n // F['step']) * F['step']; return [b[:4] for b in F['boxes'].get(str(k), [])]
FACES = []
for n in range(0, TOTAL, 4):
    bx = []
    if n < N1: bx += faces_at(F1, n)
    if n >= N1 - OV: bx += faces_at(F2, n - (N1 - OV))
    FACES.append(bx)
# ---- tracks to output frames ----
TR = json.load(open(sys.argv[4])); tracks = {}
for k, v in TR.items():
    f0 = v['f0'] + (0 if v['clip'] == 1 else N1 - OV)
    tracks[k] = dict(f0=f0, pts=[[round(c) for c in p] for p in v['pts']])
seg = {si: [[t['w'], t['s'], t['e']] for t in SEG[si]] for si in SEG}
js = dict(FPS=FPS, T2=T2, TOTAL=TOTAL, N1=N1, OV=OV, PH=phr, SEG=seg, FACES=FACES, TRACKS=tracks)
open(sys.argv[5], 'w').write('const D=' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('phrases', len(phr), 'total s', round(TOTAL / FPS, 3), 'T2', round(T2, 3))
for p in phr: print(f"{p['s']:7.2f}-{p['e']:7.2f} s{p['seg']:2d} " + ' '.join(w['w'] for w in p['ws']))
