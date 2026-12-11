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
