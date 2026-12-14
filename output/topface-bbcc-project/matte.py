# person matte with rembg (u2net_human_seg). usage: matte.py <video> <outdir> <f0> <f1>
import sys, os, cv2, numpy as np
from rembg import remove, new_session
from PIL import Image
V, O, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(O, exist_ok=True)
s = new_session('u2net_human_seg'); cap = cv2.VideoCapture(V); cap.set(1, F0)
for f in range(F0, F1):
    ok, fr = cap.read()
    if not ok: break
    small = cv2.resize(fr, (540, 960), interpolation=cv2.INTER_AREA)
    m = np.array(remove(Image.fromarray(small[..., ::-1]), session=s, only_mask=True))
    m = cv2.resize(m, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(f'{O}/{f:05d}.png', m)
