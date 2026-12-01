# Edit decision list -> graded, frame-accurate base video + per-piece audio, plus output-timeline word timings.
# usage: python3 build_base.py   (run inside the work dir: r1.mp4, r2.mp4, luts/, words.json)
import json, subprocess, os
FPS = 60000 / 1001
# (name, clip, in, out)  source seconds; pieces play in this order
EDL = [
    ('A',   2,   8.96, 14.50),   # چهار هزار دلار، پنج هزار دلار، سه هزار دلار پول می‌دید بدون گارانتی  (hook)
    ('B',   2,  16.55, 19.00),   # تعمیراتش خداتومن هزینه‌شه
    ('C1',  1,  38.05, 39.95),   # این افترمارکت چینیه
    ('C2',  1,  42.95, 45.56),   # این افترمارکت تایلندیه، پروفندر
    ('C3a', 1,  46.25, 46.60),   # این
    ('C3b', 1,  47.30, 47.96),   # استرالیاییه
    ('D1',  2,  19.28, 20.22),   # به جای این چیزا
    ('D2',  2,  22.00, 23.62),   # بیاید این رو بگیرید  (hero shock reveal)
    ('E1',  1,  20.00, 21.86),   # از اول سال به این‌ور
    ('E2',  1,  23.98, 25.64),   # توی توسعه‌ی این کمک‌فنر
    ('E3a', 1,  25.88, 26.58),   # مونوتیوب
    ('E3b', 1,  27.00, 29.45),   # افترمارکت، ولی ایرانی‌سازی
    ('E4',  1,  34.57, 35.79),   # کلاً ایرانیه
    ('I',   2,  97.14, 101.66),  # شما با این ولوم می‌تونید نرمی و سفتی کمک‌فنرتون رو تنظیم کنید  (+knob card)
    ('F',   2,  56.34, 57.12),   # هشت حالت
    ('G',   2,  60.28, 63.33),   # نیتروژن می‌خوره، گاز نیتروژن می‌خوره بهش
    ('J1',  2, 102.18, 105.00),  # دیگه این‌که این چه‌جوری ساخته شده…
    ('J2',  2, 105.78, 108.12),  # دیگه این برمی‌گرده به ما
    ('K',   2, 113.32, 118.38),  # اگه از این‌جور محتواها دوست دارید، لایک و سابسکرایب کنید
]
os.makedirs('pieces', exist_ok=True)
words = json.load(open('words.json'))
timeline, outwords, t_out = [], [], 0
for name, c, a, b in EDL:
    fi, fo = round(a * FPS), round(b * FPS); n = fo - fi; sa = fi / FPS; d = n / FPS
    den = 'afftdn=nf=-30:nr=14' if c == 1 else 'afftdn=nf=-36:nr=8'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{sa:.6f}', '-i', f'r{c}.mp4', '-frames:v', str(n),
                    '-vf', f'lut3d=luts/clip{c}.cube,format=yuv420p', '-r', '60000/1001', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast',
                    '-an', f'pieces/{name}.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{sa:.6f}', '-t', f'{d:.6f}', '-i', f'r{c}.mp4', '-vn',
                    '-af', f'aresample=48000,{den},afade=t=in:d=0.012,afade=t=out:st={d - 0.015:.4f}:d=0.015',
                    '-ac', '2', '-c:a', 'pcm_s16le', f'pieces/{name}.wav'], check=True)
    for w in words:
        if w['clip'] == c and w['s'] >= a - 0.02 and w['e'] <= b + 0.15:
            outwords.append(dict(w=w['w'], s=round(t_out + w['s'] - sa, 3), e=round(min(t_out + d, t_out + w['e'] - sa), 3), piece=name))
    timeline.append(dict(name=name, clip=c, src_in=round(sa, 4), frames=n, out_start=round(t_out, 4), dur=round(d, 4)))
    t_out += d
with open('pieces/list.txt', 'w') as f:
    for p in timeline: f.write(f"file '{p['name']}.mp4'\n")
with open('pieces/alist.txt', 'w') as f:
    for p in timeline: f.write(f"file '{p['name']}.wav'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'pieces/list.txt', '-c', 'copy', 'base.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'pieces/alist.txt', '-c', 'copy', 'base_voice.wav'], check=True)
json.dump(dict(fps=FPS, total=t_out, frames=sum(p['frames'] for p in timeline), timeline=timeline), open('timeline.json', 'w'), indent=1)
json.dump(outwords, open('outwords.json', 'w'), ensure_ascii=False, indent=0)
for p in timeline: print(f"{p['name']:4s} c{p['clip']} {p['out_start']:6.2f} +{p['dur']:.2f}")
print('total', round(t_out, 3), 'frames', sum(p['frames'] for p in timeline), 'words', len(outwords))
