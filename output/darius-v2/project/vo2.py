"""Build VO for a version from pieces (file, start, end, gap). python3 ed/vo2.py <ver>"""
import json, subprocess, sys, os, numpy as np
from faster_whisper import WhisperModel
M2 = "dl/raw/audio/Miami Circle Park 2.m4a"; M4 = "dl/raw/audio/Miami Circle Park 4.m4a"; M9 = "dl/raw/audio/Miami Circle Park 9.m4a"
SPECS = {
 "a_copied": [(M4,2.46,5.21,.10),(M4,8.26,9.96,.25),(M4,37.12,41.97,.12),(M4,44.45,47.20,.05),(M4,49.40,52.10,.25),
              (M4,201.52,205.67,.10),(M4,256.85,258.02,0),(M4,269.80,271.80,.25),(M4,286.06,290.46,.8)],
 "b_story":  [(M2,3.85,7.82,.15),(M2,42.85,47.32,.12),(M2,132.60,135.92,.10),(M2,137.18,139.80,.15),
              (M2,167.78,171.25,.20),(M2,372.95,375.95,.15),(M2,384.60,387.85,.12),(M2,393.80,395.65,.7)],
 "c_ai":     [(M4,97.15,99.20,.25),(M4,101.35,105.00,.12),(M4,116.10,118.60,.08),(M4,119.60,123.40,.25),
              (M4,137.85,142.95,.10),(M4,142.90,147.55,.20),(M4,165.60,170.75,.8)],
 "d_trend":  [(M9,75.10,78.35,.25),(M9,87.05,91.45,.15),(M9,92.75,98.10,.25),(M4,242.35,247.55,.20),
              (M4,256.85,258.80,.0),(M4,269.80,271.85,.30),(M9,228.85,231.55,.9)],
}
def build(ver):
    out = f"ed/{ver}"; os.makedirs(out, exist_ok=True); sr = 48000; parts = []; t = 0
    for f, a, b, g in SPECS[ver]:
        y = np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-to',str(b),'-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],
                                         capture_output=True).stdout, np.float32).copy()
        k = int(0.012*sr); y[:k] *= np.linspace(0,1,k); y[-k:] *= np.linspace(1,0,k)
        parts += [y, np.zeros(int(g*sr), np.float32)]
    y = np.concatenate(parts); y.tofile(out+'/vo.f32')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i',out+'/vo.f32',out+'/vo.wav'])
    m = WhisperModel('small', device='cpu', compute_type='int8')
    segs, _ = m.transcribe(out+'/vo.wav', language='en', word_timestamps=True,
                           initial_prompt="Alex Hormozi, Shark Tank, YouTube, trendsetter, 1v10, AI, gap year, 2023, $1,000")
    words = [(w.word.strip(), round(w.start,3), round(w.end,3)) for s in segs for w in s.words]
    json.dump({'dur': len(y)/sr, 'words': words}, open(out+'/vo.json','w'), indent=0)
    print(ver, round(len(y)/sr,2)); print(' '.join(f'{w}@{s:.2f}' for w,s,e in words))
for v in sys.argv[1:]: build(v)
