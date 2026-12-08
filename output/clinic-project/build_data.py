# Builds timeline.json (v2): cuts, smooth camera, subtitles, graphic cues. All output times in seconds.
# Subtitle times come from CTC character alignment (wav2vec2-large-xlsr-53-persian) of the Azerbaijani
# speech, which is written in Persian script - far tighter than Whisper's word times.
import json
FPS = 30
SEGS = [("1", 0.00, 12.02), ("1", 12.70, 23.95), ("2", 0.00, 26.00)]
TAIL = 0.8                      # hold the last frame (with camera still moving) so the CTA punch can land
off, t, segs = [], 0.0, []
for c, a, b in SEGS:
    segs.append({"clip": c, "in": a, "out": b, "start": round(t, 4)}); off.append(t - a); t += b - a
TOTAL = round(t + TAIL, 3)
def o1(x): return round(x + (off[0] if x < 12.3 else off[1]), 3)
def o2(x): return round(x + off[2], 3)

# safe zone (Instagram Reels, organic): x 60-960, y 250-1580
# camera keyframes [t, zoom, cx, cy] - smoothstep between neighbours; two keys at one time = cut
CAM = [
    [0.00, 1.55, 525, 875], [1.55, 1.63, 525, 875],            # slow push on the squeeze
    [2.30, 1.00, 540, 800],                                      # smooth pull-out: the girl in brown walks in
    [6.50, 1.08, 540, 720], [12.00, 1.00, 540, 720],
    [o1(12.70), 1.18, 540, 0], [16.20, 1.14, 540, 0],          # front shot framed lower (zoom anchored at the top)
    [o1(22.30), 1.18, 540, 0], [o1(22.83), 1.20, 540, 0],      # room above her head for the card / counter
    [o2(0.00) - 0.001, 1.20, 540, 0],
    [o2(0.00), 1.00, 540, 700], [o2(3.90), 1.05, 520, 720],
    [o2(4.40), 1.14, 430, 760], [o2(5.40), 1.14, 430, 760],      # lean in on the finger tap
    [o2(7.40), 1.00, 540, 700], [o2(9.80), 1.04, 540, 680],
    [o2(13.20), 1.12, 540, 640], [o2(14.40), 1.04, 540, 660],   # back from the full screen
    [o2(17.10), 1.00, 540, 650], [o2(20.60), 1.08, 540, 640],
    [o2(21.30), 1.14, 540, 700], [o2(23.60), 1.14, 540, 700],   # giant word behind the head
    [o2(24.40), 1.18, 540, 640], [o2(25.47), 1.18, 540, 640],
    [o2(25.59), 1.25, 540, 630],                                  # punch on "don't touch"
    [o2(25.95), 1.21, 540, 640], [TOTAL, 1.24, 540, 640],
]

K = lambda s: (s, 1)
N = lambda s: (s, 0)
# (clip, start, end, tokens, designed)  designed: 1 = keyword block, 4 = keyword block + impact
SUB = [
 ("1", 1.44, 3.32, [N("دخترم"), K("نترکونش!")], 1, [1.44, 2.52]),
 ("1", 3.78, 5.42, [N("بعداً میان می‌گن")], 0),
 ("1", 5.48, 6.58, [K("فیشیال"), N("چیه دیگه؟")], 0),
 ("1", 6.60, 7.62, [N("همون"), K("تخلیه‌ست")], 0),
 ("1", 7.64, 8.82, [N("که ما داخل خونه انجام می‌دیمش")], 0),
 ("1", 8.86, 10.23, [N("و یکم"), K("بدتر"), N("می‌شه صورتمون")], 0),
 ("1", 10.25, 12.00, [N("و جوشامون"), K("تموم نمی‌شه")], 0),
 ("1", 12.79, 14.67, [N("عزیزم، مگه شما داخل خونه")], 0),
 ("1", 14.71, 15.95, [N("قبل از"), K("تخلیه")], 0),
 ("1", 16.11, 17.50, [K("لایه‌برداری"), N("می‌کنید؟")], 0),
 ("1", 17.61, 19.35, [N("مگه"), K("بعد از تخلیه")], 0),
 ("1", 19.57, 21.02, [N("با"), K("اسید و دستگاه")], 0),
 ("1", 21.05, 22.72, [K("ریشه‌ی"), N("اونا رو می‌سوزونید؟")], 0),
 ("1", 22.83, 23.95, [K("۱۰۰ درصد"), N("که نه!")], 0),
 ("2", 0.36, 1.28, [N("وقتی که شما داخل خونه")], 0),
 ("2", 1.30, 3.60, [K("خودتون"), N("تخلیه رو انجام می‌دید")], 0),
 ("2", 3.68, 5.60, [N("این جوش از اینجا"), K("باز می‌شه")], 0),
 ("2", 5.78, 6.86, [N("و اون ناحیه‌های دیگه")], 0),
 ("2", 6.90, 8.58, [N("که"), K("جوش ندارید")], 0),
 ("2", 8.60, 9.70, [N("به اونجا"), K("سرایت"), N("می‌کنه")], 0),
 ("2", 9.90, 11.02, [N("وقتی که اینا رو")], 0),
 ("2", 11.04, 12.18, [N("نمی‌تونید"), K("ریشه‌کن"), N("بکنید")], 0),
 ("2", 12.22, 14.35, [N("بعد از"), K("مدت‌ها"), N("می‌بینید")], 0),
 ("2", 14.48, 15.95, [K("یک جوش"), N("تبدیل شده")], 0),
 ("2", 16.02, 17.20, [N("به"), K("کلی جوش"), N("روی صورتتون")], 1),
 ("2", 17.46, 18.40, [N("پس خواهشم اینه")], 0),
 ("2", 18.44, 19.44, [N("که"), K("فکر نکنید")], 0),
 ("2", 19.48, 20.87, [N("فیشیال یک چیز خیلی"), ("ساده", 3), N("است")], 0),
 ("2", 20.89, 22.45, [N("اتفاقاً یک چیز خیلی"), K("تخصصی")], 0),
 ("2", 22.55, 23.66, [N("و یک مبحث"), K("حرفه‌ای")], 0),
 ("2", 23.73, 25.00, [N("داخل خونه"), K("به هیچ عنوان")], 0),
 ("2", 25.07, 26.00 + TAIL, [N("جوش‌هاتون رو"), K("دست نزنید!")], 4),
]
subs = []
for row in SUB:
    c, a, b, toks, d = row[:5]
    f = o1 if c == "1" else o2
    sub = {"a": f(a), "b": min(f(b) if b <= 26 else o2(b), TOTAL), "t": [list(x) for x in toks], "d": d}
    if len(row) > 5: sub["ts"] = [f(x) for x in row[5]]          # per-word start times
    subs.append(sub)

G = {
 # source-coordinate effects (drawn on the clip frame before the camera move); times are CLIP times
 "pimple": {"clip": "1", "a": 0.0, "b": 2.06,
            "track": [[0, 522, 882], [0.5, 518, 878], [1.0, 526, 876], [1.4, 536, 873], [1.6, 525, 873],
                      [1.8, 532, 872], [2.06, 527, 874]]},
 "anger": {"clip": "1", "a": 2.02, "b": 3.30,
           "track": [[2.0, 88, 675], [2.1, 175, 700], [2.2, 250, 725], [2.3, 288, 738], [2.4, 375, 725],
                     [2.5, 400, 725], [2.6, 400, 725], [2.8, 412, 725], [3.0, 400, 712], [3.3, 300, 700]]},
 "ring": {"clip": "2", "a": 4.38, "hold": 5.18, "b": 5.48,
          "track": [[4.38, 392, 770], [4.6, 400, 777], [4.8, 406, 773], [5.0, 420, 783], [5.2, 408, 770],
                    [5.48, 410, 762]]},
 # output-time graphics
 "check": {"in": o1(12.79), "rows": [o1(16.11), o1(18.49), o1(19.57)], "out": o1(22.45)},
 "counter": {"a": o1(22.83), "roll": 0.6, "b": o1(23.95)},
 "spread": {"in": o2(3.68), "burst": o2(4.78), "spread": o2(8.60), "out": o2(9.62),
            "in2": o2(14.48), "multiply": o2(16.02), "out2": o2(17.20)},
 "full": {"in": o2(9.85), "root": o2(11.34), "time": o2(12.22), "out": o2(13.20)},
 "strike": o2(20.25),
 "giant": [[o2(21.50), o2(22.60), "تخصصی"], [o2(22.62), o2(23.66), "حرفه‌ای"]],
 "punch": o2(25.47),
}
json.dump({"fps": FPS, "total": TOTAL, "segs": segs, "tail": TAIL, "cam": CAM, "subs": subs, "g": G},
          open("timeline.json", "w"), ensure_ascii=False, indent=1)
print("total", TOTAL, "frames", round(TOTAL * FPS), "| clip2 offset", off[2], "| full", G["full"], "| punch", G["punch"])
