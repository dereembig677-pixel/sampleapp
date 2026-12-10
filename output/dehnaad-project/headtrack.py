# Sub-pixel head track (raw coordinates) for the opening: LK optical flow on head features, similarity fit per frame.
import cv2, json, numpy as np
N = 100
F = json.load(open('faces.json'))
cap = cv2.VideoCapture('raw.mp4'); frames = []
for n in range(N):
    ok, f = cap.read(); frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
def feats(g, n):
    x, y, w, h = F[n]['face']; m = np.zeros_like(g)
    cv2.rectangle(m, (int(x - 0.25 * w), int(y - 0.45 * h)), (int(x + 1.25 * w), int(y + 1.05 * h)), 255, -1)   # face + hair + scarf
    return cv2.goodFeaturesToTrack(g, 400, 0.005, 6, mask=m)
x, y, w, h = F[0]['face']; c = np.array([x + w / 2, y + h / 2]); s = 1.0
out = [{'x': float(c[0]), 'y': float(c[1]), 's': 1.0}]
p0 = feats(frames[0], 0)
for n in range(1, N):
    p1, st, _ = cv2.calcOpticalFlowPyrLK(frames[n - 1], frames[n], p0, None, winSize=(31, 31), maxLevel=4)
    pb, st2, _ = cv2.calcOpticalFlowPyrLK(frames[n], frames[n - 1], p1, None, winSize=(31, 31), maxLevel=4)
    good = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm((pb - p0).reshape(-1, 2), axis=1) < 0.5)
    M, inl = cv2.estimateAffinePartial2D(p0[good], p1[good], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    c = M[:, :2] @ c + M[:, 2]; s *= float(np.hypot(M[0, 0], M[1, 0]))
    out.append({'x': float(c[0]), 'y': float(c[1]), 's': s})
    p0 = p1[good][inl[:, 0] == 1].reshape(-1, 1, 2)
    if len(p0) < 120: p0 = feats(frames[n], n)
# fuse: optical flow for frame-to-frame motion, face detection (heavily low-passed) to remove slow drift
a = np.array([[o['x'], o['y'], o['s']] for o in out])
hc = np.array([[f['face'][0] + f['face'][2] / 2, f['face'][1] + f['face'][3] / 2, f['face'][2]] for f in F[:N]])
def gsmooth(v, sig):
    r = int(3 * sig); k = cv2.getGaussianKernel(2 * r + 1, sig)[:, 0]; p = np.pad(v, (r, r), mode='edge'); return np.convolve(p, k, 'valid')
fx = a[:, 0] + gsmooth(hc[:, 0] - a[:, 0], 10); fy = a[:, 1] + gsmooth(hc[:, 1] - a[:, 1], 10)
fs = a[:, 2] * np.exp(gsmooth(np.log(hc[:, 2] / hc[0, 2]) - np.log(a[:, 2]), 12))
sm = np.stack([gsmooth(fx, 1.2), gsmooth(fy, 1.2), gsmooth(fs, 1.5)], 1)
json.dump([{'x': round(v[0], 2), 'y': round(v[1], 2), 's': round(v[2], 5)} for v in sm], open('headtrack.json', 'w'))
print('range x %.1f y %.1f s %.3f..%.3f' % (np.ptp(sm[:, 0]), np.ptp(sm[:, 1]), sm[:, 2].min(), sm[:, 2].max()))
