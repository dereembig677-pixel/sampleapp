# car cut-out (rembg + crop) and tyre marks -> alpha layer
import numpy as np, cv2, sys
from PIL import Image
from rembg import remove
car = Image.open('assets/car-source.jpg').convert('RGB')
cut = remove(car, alpha_matting=True, alpha_matting_foreground_threshold=240, alpha_matting_background_threshold=15)
a = np.array(cut)
# kill faint halo/shadow residue: keep only pixels that differ from the yellow ground or are strongly opaque
rgb = a[..., :3].astype(int); bg = np.array([243, 184, 28])
diff = np.abs(rgb - bg).sum(-1)
al = a[..., 3].astype(float)
al = np.where((al < 140) & (diff < 70), 0, al)
a[..., 3] = al.astype(np.uint8)
ys, xs = np.where(a[..., 3] > 30)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
print('car bbox', x0, x1, y0, y1)
Image.fromarray(a[y0:y1 + 1, x0:x1 + 1]).save('assets/car.png')
# marks: darkness vs ground colour -> alpha, colour = dark ochre
m = np.array(Image.open('assets/marks-source.png').convert('RGB')).astype(float)
ground = np.median(m[:300].reshape(-1, 3), 0)
lum = lambda c: c @ np.array([.299, .587, .114])
d = np.clip((lum(ground) - lum(m)) / 110.0, 0, 1)
d = cv2.GaussianBlur(d, (0, 0), .6)
out = np.zeros(m.shape[:2] + (4,), np.uint8); out[..., 0] = 96; out[..., 1] = 58; out[..., 2] = 4
out[..., 3] = (np.clip(d * 1.15, 0, 1) * 255).astype(np.uint8)
Image.fromarray(out).resize((1080, 1920), Image.LANCZOS).save('assets/marks.png')
print('ground', ground)
