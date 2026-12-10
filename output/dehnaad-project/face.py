# per-frame face box (raw 1080x1920 coords) with Haar cascade, smoothed; mouth box derived from face box
import cv2, json, numpy as np, os
cc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
N = len(os.listdir('src')); boxes = []
for i in range(N):
    g = cv2.cvtColor(cv2.imread(f'src/{i:05d}.png'), cv2.COLOR_BGR2GRAY)
    f = cc.detectMultiScale(g, 1.08, 5, minSize=(60, 60))
    boxes.append([float(v) * 2 for v in max(f, key=lambda r: r[2] * r[3])] if len(f) else None)
# fill gaps + smooth
last = next(b for b in boxes if b)
for i, b in enumerate(boxes):
    if b is None: boxes[i] = last
    else: last = b
a = np.array(boxes); k = np.ones(7) / 7
s = np.stack([np.convolve(np.pad(a[:, j], 3, mode='edge'), k, 'valid') for j in range(4)], 1)
out = [{'face': [round(v, 1) for v in r], 'mouth': [round(r[0] + r[2] * 0.22, 1), round(r[1] + r[3] * 0.62, 1), round(r[2] * 0.56, 1), round(r[3] * 0.34, 1)]} for r in s]
json.dump(out, open('faces.json', 'w')); print(N, 'frames; sample', out[0], out[600])
