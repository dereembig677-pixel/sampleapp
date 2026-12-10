# Fit the colour filter the user applied in CapCut (our v4 frame -> their frame), 2nd-order polynomial per channel.
import cv2, json, numpy as np
def frames(p, ns):
    c = cv2.VideoCapture(p); out = {}
    for n in ns: c.set(1, n); out[n] = c.read()[1]
    return out
ns = list(range(5, 1180, 23)); ns = [n for n in ns if not (205 <= n <= 305 or 570 <= n <= 900)]
A, B = frames('../dehnaad-reel-v4.mp4', ns), frames('in/edited.mp4', ns)
def feats(x):
    x = x.reshape(-1, 3).astype(np.float64) / 255; b, g, r = x.T
    return np.stack([np.ones_like(b), b, g, r, b*b, g*g, r*r, b*g, b*r, g*r], 1)
rng = np.random.default_rng(0); X, Y = [], []
for n in ns:
    a, b = cv2.resize(A[n], (270, 480)), cv2.resize(B[n], (270, 480)); idx = rng.choice(270 * 480, 4000, replace=False)
    X.append(feats(a)[idx]); Y.append(b.reshape(-1, 3)[idx].astype(np.float64) / 255)
X, Y = np.vstack(X), np.vstack(Y); C, *_ = np.linalg.lstsq(X, Y, rcond=None)
err = np.abs(X @ C - Y).mean(0) * 255; base = np.abs(X[:, 1:4] - Y).mean(0) * 255
print('mean abs error per channel after fit', err.round(2), ' (no fit:', base.round(2), ')')
np.save('look.npy', C)
