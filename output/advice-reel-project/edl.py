# Builds edl.json: frame-accurate segments (source -> output) and word onsets mapped to output time.
# Source: raw podcast (1920x1080, 24000/1001 fps). Q&A at 1:49:37 (6577 s).
import json
FPS = 24000 / 1001
CUT_GUEST_TO_HOST = 6585.037   # camera cut in the raw edit (scene detection)

def fr(t): return round(t * FPS)

# kind: 'src' = picture from source, 'card' = black text card (audio continues from the question)
SEGS = [
    dict(name="question",  kind="src",  src_in=6577.28, src_out=6578.573, cx=820,  anchor=(860, 400)),
    dict(name="card",      kind="card", dur=1.335),
    dict(name="answer",    kind="src",  src_in=6583.00, src_out=CUT_GUEST_TO_HOST - 0.01, cx=1180, anchor=(1140, 300)),
    dict(name="laugh",     kind="src",  src_in=CUT_GUEST_TO_HOST, src_out=6586.40, cx=820, anchor=(860, 400)),
    dict(name="source",    kind="src",  src_in=6605.62, src_out=6607.50, cx=1200, anchor=(1220, 330)),  # raw cuts to a Gay Talese photo at 6606.767
    dict(name="sticks",    kind="src",  src_in=6653.04, src_out=6657.65, cx=1200, anchor=(1220, 330)),
]
# Audio pieces (source seconds). The card hides a 0.44 s pause between "you've" and "ever received?".
pos = 0
for s in SEGS:
    n = fr(s["dur"]) if s["kind"] == "card" else fr(s["src_out"]) - fr(s["src_in"])
    s["f0"], s["n"] = pos, n
    s["t0"] = pos / FPS
    if s["kind"] == "src": s["src_f0"] = fr(s["src_in"])
    pos += n
TOTAL = pos
q, card = SEGS[0], SEGS[1]
a1_end = 6579.02
a1 = (6577.28, a1_end)
a2_dur = (q["n"] + card["n"]) / FPS - (a1_end - 6577.28)
AUDIO = [a1, (6579.46, 6579.46 + a2_dur)] + [(s["src_f0"] / FPS, (s["src_f0"] + s["n"]) / FPS) for s in SEGS[2:]]

def map_src(t):
    """source second -> output second"""
    out = 0.0
    for a, b in AUDIO:
        if a - 1e-3 <= t <= b + 1e-3: return out + (t - a)
        out += b - a
    raise ValueError(t)

WORDS_SRC = [  # word onsets: Whisper large-v3 on the trimmed clips, checked against the RMS envelope
    ("what's", 6577.29), ("the", 6577.46), ("best", 6577.56), ("piece", 6577.82), ("of", 6578.06), ("advice", 6578.28),
    ("you've", 6578.56), ("ever", 6579.54), ("received", 6579.72),
    ("don't", 6583.73), ("chase", 6584.02), ("pussy", 6584.28),
    ("famous", 6605.68), ("american", 6605.88), ("writer", 6606.12), ("gay", 6606.86), ("talese", 6607.03),
    ("the2", 6653.12), ("best2", 6653.22), ("advice2", 6653.38), ("he", 6653.74), ("gave", 6654.06), ("me", 6654.28),
    ("which", 6654.56), ("still", 6655.06), ("sticks", 6655.24), ("in", 6655.38), ("my", 6655.50), ("mind", 6655.56),
    ("don't2", 6656.38), ("chase2", 6656.70), ("pussy2", 6657.06),
]
words = {w: round(map_src(t), 3) for w, t in WORDS_SRC}
events = {"photo_cut": round(map_src(6606.767), 3), "card_in": round(card["t0"], 3), "card_out": round(SEGS[2]["t0"], 3)}
json.dump(dict(fps=FPS, total=TOTAL, segs=SEGS, audio=AUDIO, words=words, events=events,
               seg_t0={s["name"]: round(s["t0"], 3) for s in SEGS}), open("edl.json", "w"), indent=1)
print("frames", TOTAL, "dur %.2f s" % (TOTAL / FPS)); print(words); print(events); print({s["name"]: (s["f0"], s["n"]) for s in SEGS})
