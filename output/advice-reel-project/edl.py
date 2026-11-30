# v4 EDL: frame-accurate video segments + audio pieces, every cut after the drop placed on the song's beat grid.
# Source: raw podcast (1920x1080, 24000/1001 fps). Q&A at 1:49:37 (6577 s).
import json
import numpy as np
FPS = 24000 / 1001
TEMPO = 1.08                      # music sped up 8% (atempo, pitch kept)
DROP_SONG = 13.421                # first beat of the drop in the song (librosa beat track)
SB = np.array(json.load(open("song_beats.json"))["beats"])
P = float(np.median(np.diff(SB[:60]))) / TEMPO            # output beat period (~0.387 s)
fr = lambda t: round(t * FPS)
ft = lambda f: f / FPS

DONT = 6583.73                    # spoken "don't" (answer) -> the drop
RAW_CUT_HOST = 6585.037           # raw camera cut guest -> host laugh
PHOTO_CUT = 6606.767              # raw cut to the Gay Talese photo

Q_F, CARD_F = 31, 32              # question shot and black card (frames)
card_out = ft(Q_F + CARD_F)
s3 = DONT - 2 * P                 # answer starts 2 beats before the drop (silent beat on the guest)
D = card_out + (DONT - s3)        # drop time in output
beat = lambda k: D + k * P        # output beat grid after the drop (k = 0 is the drop)

T_laugh = beat(3)                 # J-cut to the host laugh (host picture leads its audio by ~0.15 s)
T4 = beat(7); s4 = 6605.62        # "famous American writer, Gay Talese"
T5 = beat(12)                     # photo -> guest
PUSSY2 = 6657.06
s5 = PUSSY2 - 11 * P              # final "p*ssy" lands exactly on beat 23
T6 = beat(25)                     # guest -> host laughing (1:53:10)
s6 = 6790.10
END = beat(29)                    # hold the laugh 4 beats

F = {k: fr(v) for k, v in dict(card_out=card_out, laugh=T_laugh, T4=T4, T5=T5, T6=T6, END=END).items()}
SEGS = [
    dict(name="question", kind="src", f0=0, n=Q_F, src_in=6577.28, cx=820, anchor=(860, 400)),
    dict(name="card", kind="card", f0=Q_F, n=CARD_F),
    dict(name="answer", kind="src", f0=F["card_out"], n=F["laugh"] - F["card_out"], src_in=s3, cx=1180, anchor=(1140, 300)),
    dict(name="laugh", kind="src", f0=F["laugh"], n=F["T4"] - F["laugh"], src_in=RAW_CUT_HOST + 0.002, cx=820, anchor=(860, 400)),
    dict(name="source", kind="src", f0=F["T4"], n=F["T5"] - F["T4"], src_in=s4, cx=1200, anchor=(1220, 330)),
    dict(name="sticks", kind="src", f0=F["T5"], n=F["T6"] - F["T5"], src_in=s5, cx=1200, anchor=(1220, 330)),
    dict(name="reaction", kind="src", f0=F["T6"], n=F["END"] - F["T6"], src_in=s6, cx=900, anchor=(900, 340)),
]
for s in SEGS:
    s["t0"] = ft(s["f0"])
    if s["kind"] == "src": s["src_f0"] = fr(s["src_in"])
TOTAL = F["END"]
assert SEGS[3]["src_f0"] + SEGS[3]["n"] - 1 < fr(6586.622), ("laugh runs into the next raw cut", SEGS[3]["src_f0"] + SEGS[3]["n"] - 1, fr(6586.622))

# audio pieces in output order (the card hides the host's 0.44 s pause between "you've" and "ever")
a1 = (6577.28, 6579.02)
AUDIO = [a1, (6579.46, 6579.46 + card_out - (a1[1] - a1[0])),
         (s3, s3 + ft(F["T4"]) - card_out),                 # answer + laugh (continuous)
         (s4, s4 + ft(F["T5"] - F["T4"])),
         (s5, s5 + ft(F["T6"] - F["T5"])),
         (s6, s6 + ft(F["END"] - F["T6"]))]

def map_src(t):
    out = 0.0
    for a, b in AUDIO:
        if a - 1e-3 <= t <= b + 1e-3: return out + (t - a)
        out += b - a
    raise ValueError(t)

WORDS_SRC = [  # Whisper large-v3 on trimmed clips, onsets checked against the RMS envelope
    ("what's", 6577.29), ("the", 6577.46), ("best", 6577.56), ("piece", 6577.82), ("of", 6578.06), ("advice", 6578.28),
    ("you've", 6578.56), ("ever", 6579.54), ("received", 6579.72),
    ("don't", DONT), ("chase", 6584.02), ("pussy", 6584.28),
    ("famous", 6605.68), ("american", 6605.88), ("writer", 6606.12), ("gay", 6606.86), ("talese", 6607.03),
    ("the2", 6653.12), ("best2", 6653.22), ("advice2", 6653.38), ("he", 6653.74), ("gave", 6654.06), ("me", 6654.28),
    ("which", 6654.56), ("still", 6655.06), ("sticks", 6655.24), ("in", 6655.38), ("my", 6655.50), ("mind", 6655.56),
    ("don't2", 6656.38), ("chase2", 6656.70), ("pussy2", PUSSY2),
]
words = {w: map_src(t) for w, t in WORDS_SRC}
events = {"photo_cut": map_src(PHOTO_CUT), "card_in": ft(Q_F), "card_out": card_out, "drop": D}
# beat-snapped camera punches (output time, zoom amount)
punches = {"answer": [(beat(2), 0.10)], "sticks": [(beat(18), 0.05), (beat(23), 0.06)]}
music = {"tempo": TEMPO, "song_in": DROP_SONG - D * TEMPO, "drop": D}
json.dump(dict(fps=FPS, total=TOTAL, segs=SEGS, audio=AUDIO, words=words, events=events, punches=punches, music=music,
               beat_period=P, beats=[beat(k) for k in range(-8, 32)],
               seg_t0={s["name"]: s["t0"] for s in SEGS}), open("edl.json", "w"), indent=1)
print("frames", TOTAL, "dur %.2f s" % (TOTAL / FPS), "P %.4f" % P, "drop %.3f" % D)
print({s["name"]: (s["f0"], s["n"], round(s["t0"], 3)) for s in SEGS})
print({k: round(v, 3) for k, v in words.items() if k in ("pussy", "sticks", "pussy2", "don't", "don't2")}, {k: round(v, 3) for k, v in events.items()})
print("audio", [(round(a, 3), round(b, 3)) for a, b in AUDIO], "song_in %.3f" % music["song_in"])
print("cut-to-beat error (ms):", {n: round((ft(F[n]) - t) * 1000, 1) for n, t in dict(laugh=T_laugh, T4=T4, T5=T5, T6=T6, END=END).items()},
      "photo vs beat10 (ms): %.1f" % ((map_src(PHOTO_CUT) - beat(10)) * 1000), "pussy2 vs beat23 (ms): %.1f" % ((words['pussy2'] - beat(23)) * 1000))
