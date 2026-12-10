# The user's music version with the corrected logo: their frames everywhere, except the two logo sections,
# which come from the corrected render (../dehnaad-project/comp) with their CapCut colour filter (look.npy) applied.
import cv2, os, numpy as np
C = np.load('look.npy'); RANGES = [(213, 298), (575, 895)]
def look(x):
    x = x.astype(np.float32) / 255; b, g, r = x[..., 0], x[..., 1], x[..., 2]
    F = np.stack([np.ones_like(b), b, g, r, b*b, g*g, r*r, b*g, b*r, g*r], -1); return np.clip(F @ C.astype(np.float32), 0, 1) * 255
os.makedirs('fixed', exist_ok=True); cap = cv2.VideoCapture('in/edited.mp4'); n = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if any(a <= n < b for a, b in RANGES): f = look(cv2.imread(f'../dehnaad-project/comp/{n:05d}.jpg'))
    cv2.imwrite(f'fixed/{n:05d}.jpg', np.clip(f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 100, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); n += 1
print('frames', n)
