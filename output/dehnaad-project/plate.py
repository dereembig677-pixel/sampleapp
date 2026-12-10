# Clean plate of the speaker's own room (speaker removed), used behind the motion-graphics section.
import cv2, numpy as np
cap = cv2.VideoCapture('raw.mp4'); N = int(cap.get(7))
fr, ms = [], []
for n in range(0, N, 12):
    if 955 <= n <= 985: continue          # skip the raw light-leak frames
    cap.set(cv2.CAP_PROP_POS_FRAMES, n); ok, f = cap.read()
    if not ok: continue
    m = cv2.resize(cv2.imread(f'mask/{n:05d}.png', 0), (1080, 1920))
    ms.append(cv2.dilate((m > 40).astype(np.uint8), np.ones((61, 61), np.uint8)) > 0); fr.append(f)
fr = np.stack(fr); ms = np.stack(ms); plate = np.zeros((1920, 1080, 3), np.float32)
for y in range(0, 1920, 120):
    st = fr[:, y:y+120].astype(np.float32); st[ms[:, y:y+120]] = np.nan
    plate[y:y+120] = np.nanmedian(st, axis=0)
del fr
hole = np.isnan(plate[..., 0]).astype(np.uint8)
plate = np.nan_to_num(plate).astype(np.uint8)
print('hole %', hole.mean() * 100)
# fill the hole row by row: the wall and the sofa are smooth horizontal gradients
out = plate.astype(np.float32).copy(); xs = np.arange(1080)
for y in range(1920):
    v = hole[y] == 0
    if v.all(): continue
    if v.sum() < 20: out[y] = out[y - 1]; continue
    for ch in range(3): out[y, :, ch] = np.where(v, out[y, :, ch], np.interp(xs, xs[v], out[y, v, ch]))
hf = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 6)[..., None]
out = out * (1 - hf) + cv2.GaussianBlur(out, (0, 0), 5) * hf
cv2.imwrite('plate.png', out.astype(np.uint8)); cv2.imwrite('plate_hole.png', hole * 255)
