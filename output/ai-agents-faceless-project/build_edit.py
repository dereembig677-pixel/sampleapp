"""Builds the edit from aligned words: removes retakes and over-long pauses, writes the edited voice
and the word timings mapped onto the edited timeline.
usage: python3 -I build_edit.py aligned.json source.m4a out_dir"""
import sys, json, subprocess, numpy as np

RETAKE_AFTER = {19, 45, 47, 50, 53, 81}   # line ids followed by a removed retake (see transcript.tsv gaps)
MAX_GAP, NEW_GAP, RETAKE_GAP = 0.85, 0.7, 0.45
SR = 44100

def main(aligned_p, src, outd):
    A = json.load(open(aligned_p))
    # clean line-initial words that absorbed silence or the previous line's tail
    prev_e = 0
    for a in A:
        w0 = a["words"][0]
        if w0["s"] < prev_e + 0.02: w0["s"] = prev_e + 0.02
        if w0["e"] - w0["s"] > 0.6 and len(w0["t"]) < 9: w0["s"] = w0["e"] - 0.5
        for w in a["words"]:
            if w["e"] <= w["s"]: w["e"] = w["s"] + 0.05
        prev_e = a["words"][-1]["e"]
    # energy envelope (10 ms hop) to snap every cut into real silence
    raw16 = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    m = np.frombuffer(raw16, dtype=np.float32)
    hop, win = 160, 480
    E = np.array([20 * np.log10(np.sqrt(np.mean(m[i:i + win] ** 2)) + 1e-9) for i in range(0, len(m) - win, hop)])
    sil = E < -45
    def runs(a, b):
        i0, i1 = max(0, int(a * 100)), min(len(sil), int(b * 100))
        out, st = [], None
        for i in range(i0, i1):
            if sil[i] and st is None: st = i
            if not sil[i] and st is not None: out.append((st / 100, i / 100)); st = None
        if st is not None: out.append((st / 100, i1 / 100))
        return [r for r in out if r[1] - r[0] >= 0.12]
    pieces = []
    cur_s = max(0, A[0]["words"][0]["s"] - 0.6)
    for i in range(len(A) - 1):
        e = A[i]["words"][-1]["e"]; s = A[i + 1]["words"][0]["s"]
        if A[i]["id"] in RETAKE_AFTER:
            ra = runs(e - 0.1, e + 1.2); rb = runs(s - 1.2, s + 0.1)
            a_end = (ra[0][0] + min(0.15, (ra[0][1] - ra[0][0]) * 0.6)) if ra else e + 0.12
            b_st = (rb[-1][1] - min(0.3, (rb[-1][1] - rb[-1][0]) * 0.6)) if rb else s - 0.2
            pieces.append([cur_s, a_end]); cur_s = b_st
        else:
            rr = runs(e - 0.1, s + 0.1)
            if not rr: continue
            rs, re_ = max(rr, key=lambda r: r[1] - r[0])
            if re_ - rs > MAX_GAP:
                ta = min(0.35, NEW_GAP / 2); pieces.append([cur_s, rs + ta]); cur_s = re_ - (NEW_GAP - ta)
    pieces.append([cur_s, A[-1]["words"][-1]["e"] + 0.8])
    # map word times
    edl, t = [], 0.0
    for ps, pe in pieces:
        edl.append({"src_s": round(ps, 3), "src_e": round(pe, 3), "dst_s": round(t, 3)}); t += pe - ps
    def mp(x):
        for p in edl:
            if p["src_s"] - 1e-6 <= x <= p["src_e"] + 1e-6: return x - p["src_s"] + p["dst_s"]
        best = min(edl, key=lambda p: min(abs(x - p["src_s"]), abs(x - p["src_e"])))
        return min(max(x, best["src_s"]), best["src_e"]) - best["src_s"] + best["dst_s"]
    lines = []
    for a in A:
        lines.append({"id": a["id"], "words": [{"t": w["t"], "s": round(mp(w["s"]), 3), "e": round(mp(w["e"]), 3)} for w in a["words"]]})
    # audio
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    au = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    out, fade = [], int(0.012 * SR)
    for ps, pe in pieces:
        seg = au[int(ps * SR):int(pe * SR)].copy()
        ramp = np.linspace(0, 1, fade)[:, None]
        seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
        out.append(seg)
    y = np.concatenate(out)
    y.astype(np.float32).tofile(f"{outd}/voice_edit.f32")
    json.dump({"duration": round(len(y) / SR, 3), "edl": edl, "lines": lines}, open(f"{outd}/edit.json", "w"), ensure_ascii=False, indent=0)
    removed = sum(1 for _ in pieces) - 1
    print(f"pieces={len(pieces)} cuts={removed} src={len(au)/SR:.1f}s -> edited={len(y)/SR:.1f}s")

if __name__ == "__main__":
    main(*sys.argv[1:4])
