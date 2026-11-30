# v6 EDL — the Glow Text guide edit plus 8 deliberate improvements (see DELIVERY.md):
# hook-first teaser, short inset, 1.3 s card, host-laugh ending, music -15 dB, 23.976 fps, bleep, readable captions.
import json
FPS = 24000 / 1001                      # deliver at source rate: no 3:2 judder
fr = lambda t: round(t * FPS)

SEGS = [
    dict(name="teaser",   kind="src",  dur=0.58, vsrc=6584.28, cx=1180, anchor=(1140, 300)),  # "p*ssy." first (bleeped)
    dict(name="question", kind="src",  dur=1.28, vsrc=6577.28, cx=820,  anchor=(860, 400)),
    dict(name="card",     kind="card", dur=1.34),                                               # "You've Ever / Received?"
    dict(name="answer",   kind="src",  dur=None, vsrc=6583.13, cx=1180, anchor=(1140, 300)),   # 0.6 s beat, then "Don't…"
    dict(name="laugh",    kind="src",  dur=1.40, vsrc=6585.04, cx=820,  anchor=(860, 400)),
    dict(name="photo",    kind="src",  dur=2.22, vsrc=6606.80, cx=1230, anchor=(1200, 330)),   # zoom toward his eyes
    dict(name="sticks",   kind="src",  dur=2.70, vsrc=6653.02, cx=1200, anchor=(1220, 330)),
    dict(name="reaction", kind="src",  dur=0.96, vsrc=6790.10, cx=900,  anchor=(900, 340)),    # host cracks up (1:53:10)
]
SEGS[3]["dur"] = 6585.037 - 6583.13 - 0.02           # up to the raw camera cut
f0 = 0
for s in SEGS:
    s["n"] = fr(s["dur"]); s["f0"], s["t0"], s["dur"] = f0, f0 / FPS, s["n"] / FPS; f0 += s["n"]
    if s["kind"] == "src": s["src_f0"] = fr(s["vsrc"])
TOTAL = f0
d = {s["name"]: s for s in SEGS}
q_end = 6577.28 + d["question"]["dur"]
AUDIO = [
    (6584.28, 6584.28 + d["teaser"]["dur"]),
    (6577.28, q_end),
    (q_end, 6579.00), (6579.42, 6579.42 + d["card"]["dur"] - (6579.00 - q_end)),   # pause squeezed to ~0.1 s
    (6583.13, 6583.13 + d["answer"]["dur"]),
    (6585.04, 6585.04 + d["laugh"]["dur"]),
    ("sil", 0.30), (6605.62, 6605.62 + d["photo"]["dur"] - 0.30),
    (6653.02, 6653.02 + d["sticks"]["dur"]),
    (6790.10, 6790.10 + d["reaction"]["dur"]),
]
assert abs(sum((p[1] if p[0] == "sil" else p[1] - p[0]) for p in AUDIO) - TOTAL / FPS) < 1e-6

def map_src(t, after=0.0):
    out = 0.0
    for p in AUDIO:
        if p[0] == "sil": out += p[1]; continue
        a, b = p
        if a - 1e-3 <= t <= b + 1e-3 and out + (t - a) >= after: return out + (t - a)
        out += b - a
    raise ValueError(t)

WORDS_SRC = [
    ("pussy0", 6584.28),
    ("what's", 6577.29), ("the", 6577.46), ("best", 6577.56), ("piece", 6577.82), ("of", 6578.06), ("advice", 6578.28),
    ("you've", 6578.56), ("ever", 6579.54), ("received", 6579.72),
    ("don't", 6583.73), ("chase", 6584.02), ("pussy", 6584.28),
    ("famous", 6605.68), ("american", 6605.88), ("writer", 6606.12), ("gay", 6606.86), ("talese", 6607.03),
    ("the2", 6653.14), ("best2", 6653.22), ("advice2", 6653.38), ("he", 6653.74), ("gave", 6654.06), ("me", 6654.28),
    ("which", 6654.56), ("still", 6655.06), ("sticks", 6655.24), ("in", 6655.38), ("my", 6655.50), ("mind", 6655.56),
]
words = {}
for w, t in WORDS_SRC:
    words[w] = map_src(t, after=0.0 if w == "pussy0" else d["question"]["t0"] - 0.01)
bleeps = [(words["pussy0"] + 0.08, words["pussy0"] + 0.56), (words["pussy"] + 0.08, words["pussy"] + 0.56)]   # keep the "p-"
music = {"tempo": 1.08, "drop": words["don't"], "song_in": 13.421 - words["don't"] * 1.08}
json.dump(dict(fps=FPS, src_fps=FPS, total=TOTAL, segs=SEGS, audio=AUDIO, words=words, music=music, bleeps=bleeps,
               seg_t0={s["name"]: s["t0"] for s in SEGS}), open("edl.json", "w"), indent=1)
print("frames", TOTAL, "dur %.2f s" % (TOTAL / FPS))
print({s["name"]: (s["f0"], s["n"], round(s["t0"], 3)) for s in SEGS})
print({k: round(v, 3) for k, v in words.items()}, bleeps)
