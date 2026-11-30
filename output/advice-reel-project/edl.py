# v5 EDL — Glow Text guide edition (see cut_plan.md). Output 30 fps (guide §16), source 23.976 fps.
# Segments carry video source + audio pieces; ("sil", d) is inserted silence.
import json
OUT_FPS, SRC_FPS = 30, 24000 / 1001
fr = lambda t: round(t * OUT_FPS)

SEGS = [  # name, kind, frames, video src start (or None), camera, audio pieces
    dict(name="inset",    kind="src",  n=16, vsrc=6576.35, cx=820,  anchor=(860, 400)),
    dict(name="question", kind="src",  n=38, vsrc=6577.28, cx=820,  anchor=(860, 400)),
    dict(name="card",     kind="card", n=60),                                            # Part I card: exactly 2.0 s
    dict(name="answer",   kind="src",  n=51, vsrc=6583.33, cx=1180, anchor=(1140, 300)),
    dict(name="laugh",    kind="src",  n=42, vsrc=6585.04, cx=820,  anchor=(860, 400)),
    dict(name="photo",    kind="src",  n=67, vsrc=6606.80, cx=1110, anchor=(1110, 360)), # Talese photo (still) from the raw
    dict(name="sticks",   kind="src",  n=81, vsrc=6653.02, cx=1200, anchor=(1220, 330)),
    dict(name="black",    kind="black", n=15),
]
f0 = 0
for s in SEGS:
    s["f0"], s["t0"], s["dur"] = f0, f0 / OUT_FPS, s["n"] / OUT_FPS; f0 += s["n"]
TOTAL = f0
d = {s["name"]: s for s in SEGS}
# audio pieces per segment (must sum to the segment duration)
q_end = 6577.28 + d["question"]["dur"]
AUDIO = [
    (6576.35, 6576.35 + d["inset"]["dur"]),
    (6577.28, q_end),
    (q_end, 6579.02), (6579.36, 6579.36 + d["card"]["dur"] - (6579.02 - q_end)),   # card: pause compressed to ~0.2 s
    (6583.33, 6583.33 + d["answer"]["dur"]),
    (6585.04, 6585.04 + d["laugh"]["dur"]),
    ("sil", 0.30), (6605.62, 6605.62 + d["photo"]["dur"] - 0.30),
    (6653.02, 6653.02 + d["sticks"]["dur"]),
    ("sil", d["black"]["dur"]),
]
assert abs(sum((p[1] if p[0] == "sil" else p[1] - p[0]) for p in AUDIO) - TOTAL / OUT_FPS) < 1e-6

def map_src(t):
    out = 0.0
    for p in AUDIO:
        if p[0] == "sil": out += p[1]; continue
        a, b = p
        if a - 1e-3 <= t <= b + 1e-3: return out + (t - a)
        out += b - a
    raise ValueError(t)

WORDS_SRC = [  # Whisper large-v3 on trimmed clips, onsets checked against the RMS envelope
    ("what's", 6577.29), ("the", 6577.46), ("best", 6577.56), ("piece", 6577.82), ("of", 6578.06), ("advice", 6578.28),
    ("you've", 6578.56), ("ever", 6579.54), ("received", 6579.72),
    ("don't", 6583.73), ("chase", 6584.02), ("pussy", 6584.28),
    ("famous", 6605.68), ("american", 6605.88), ("writer", 6606.12), ("gay", 6606.86), ("talese", 6607.03),
    ("the2", 6653.14), ("best2", 6653.22), ("advice2", 6653.38), ("he", 6653.74), ("gave", 6654.06), ("me", 6654.28),
    ("which", 6654.56), ("still", 6655.06), ("sticks", 6655.24), ("in", 6655.38), ("my", 6655.50), ("mind", 6655.56),
]
words = {w: map_src(t) for w, t in WORDS_SRC}
music = {"tempo": 1.08, "drop": words["don't"], "song_in": 13.421 - words["don't"] * 1.08}
json.dump(dict(fps=OUT_FPS, src_fps=SRC_FPS, total=TOTAL, segs=SEGS, audio=AUDIO, words=words, music=music,
               seg_t0={s["name"]: s["t0"] for s in SEGS}), open("edl.json", "w"), indent=1)
print("frames", TOTAL, "dur %.2f s" % (TOTAL / OUT_FPS))
print({s["name"]: (s["f0"], s["n"], round(s["t0"], 3)) for s in SEGS})
print({k: round(v, 3) for k, v in words.items()})
