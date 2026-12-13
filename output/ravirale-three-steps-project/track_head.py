# usage: python3 track_head.py <raw.mp4> <out.json>  — per output frame (30 fps) face box in 4K source coords (OpenCV Haar, smoothed)
import sys, json, subprocess, numpy as np, cv2
raw, out = sys.argv[1], sys.argv[2]
cas = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
W, H = 1080, 1920   # detect on half-res frames
p = subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-vf',f'fps=30,scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'], stdout=subprocess.PIPE)
boxes = []; last = None
while True:
    b = p.stdout.read(W*H)
    if len(b) < W*H: break
    g = np.frombuffer(b, np.uint8).reshape(H, W)
    roi = g[500:1400, 200:900]
    f = cas.detectMultiScale(roi, 1.08, 5, minSize=(90, 90))
    if len(f):
        x, y, w, h = max(f, key=lambda r: r[2]*r[3]); cur = [(x+200)*2, (y+500)*2, w*2, h*2]
        if last is not None and abs(cur[0]-last[0]) > 200: cur = last   # reject jumps
        last = cur
    boxes.append(last)
# fill gaps, smooth
first = next(b for b in boxes if b is not None); boxes = [b if b is not None else None for b in boxes]
prev = first
for i, b in enumerate(boxes):
    if b is None: boxes[i] = prev
    prev = boxes[i]
a = np.array(boxes, float); k = 7
sm = np.array([np.convolve(np.pad(a[:, j], k//2, mode='edge'), np.ones(k)/k, mode='valid') for j in range(4)]).T
json.dump(sm.round(1).tolist(), open(out, 'w'))
print(len(sm), 'frames; face x,y,w,h ranges:', sm.min(0).round(), sm.max(0).round())
