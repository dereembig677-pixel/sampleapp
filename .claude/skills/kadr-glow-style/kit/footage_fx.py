"""Kadr glow style - footage treatments. img = BGR uint8 frame, k = frame index since the cut (25 fps values, scale k for other rates)."""
import cv2, numpy as np
def _f(x): return np.clip(x, 0, 255).astype(np.uint8)
def _dir_blur(img, n, axis):
    n = max(1, int(n)) | 1
    if n < 3: return img
    return cv2.blur(img, (1, n) if axis == 'y' else (n, 1))
def bottom_fade(img, start=.62, end=.965):
    """Always on: frame sinks to black toward the bottom, so the chest is the stage."""
    h = img.shape[0]; y = np.arange(h) / h; a = 1 - np.clip((y - start) / (end - start), 0, 1) ** 1.3
    return _f(img * a[:, None, None])
def question_grade(img, amount=1.0):
    """Question shots: about half exposure, slightly desaturated. Ramp amount 0->1 over 7 frames."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[..., None].astype(float); d = (g * .12 + img * .88) * .52
    return _f(img * (1 - amount) + d * amount)
def negative_flash(img, k):
    """Answer -> question cut, 4 frames: 0 tinted+soft, 1 negative (nearly white), 2 flat grey, 3 clean soft."""
    if k == 0: return _f(cv2.GaussianBlur(img, (0, 0), 5)[..., [2, 0, 1]] * .8)
    if k == 1:                                            # invert lightness only, hues stay (red-brown face, pale teal wall)
        b = cv2.GaussianBlur(img, (0, 0), 4).astype(float); y = b.mean(2, keepdims=True); f = np.interp(np.arange(img.shape[0]) / img.shape[0], [0, .5, .8, 1], [.6, .72, .98, 1])[:, None, None]
        return _f(((b - y) * 1.3 + 255 - y * 1.9) * f)
    if k == 2: return _f(cv2.GaussianBlur(img, (0, 0), 4) * .35 + 62)
    if k == 3: return cv2.GaussianBlur(img, (0, 0), 2.5)
    return img
def glitch_flash(img, k):
    """First question -> answer cut, 7 frames: mosaic B&W x2, negative mosaic, edge lines, flat grey, B&W, half colour."""
    h, w = img.shape[:2]; g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); bgr = lambda x: cv2.cvtColor(_f(x), cv2.COLOR_GRAY2BGR)
    m = cv2.resize(cv2.resize(g, (32, 57), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)
    if k in (0, 1): return bgr(m * .9)
    if k == 2: return bgr(255 - m * .45)
    if k == 3: return bgr(cv2.convertScaleAbs(cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), 2), cv2.CV_64F, ksize=5), alpha=.45))
    if k == 4: return bgr(g * .12 + 68)
    if k == 5: return bgr(g)
    if k == 6: return _f(img * .45 + bgr(g) * .55)
    return img
def exposure_pop(img, k, axis='x'):
    """Question -> answer cut: x2 exposure + motion blur, both gone after 8 frames."""
    if k > 8: return img
    e = [1.55, 1.9, 2.0, 1.7, 1.42, 1.22, 1.08, 1.02, 1][k]; n = [46, 26, 20, 26, 20, 14, 9, 5, 0][k] * img.shape[1] / 720
    return _f(_dir_blur(img, n, axis).astype(float) * e)
def impact(img, k, axis='y'):
    """The recommendation lands: whole composite (text included) smears vertically and drops, 8 frames. Apply AFTER compositing text."""
    if k > 7: return img
    n = [56, 60, 44, 30, 22, 14, 8, 4][k] * img.shape[1] / 720; dy = [-26, -34, -10, 12, 16, 9, 4, 1][k] * img.shape[1] / 720
    M = np.float32([[1, 0, 0], [0, 1, dy]]); return _dir_blur(cv2.warpAffine(img, M, img.shape[1::-1], borderMode=cv2.BORDER_REPLICATE), n, axis)
def light_leak(img, k, n=16):
    """Hook and CTA: defocus + yellow/green leak from the bottom corners, eases out over n frames."""
    if k >= n: return img
    a = [.6, .95, 1.0, .85, .72, .66, .6, .54, .48, .42, .35, .28, .2, .13, .07, .03][min(15, int(k * 16 / n))]; h, w = img.shape[:2]
    b = cv2.GaussianBlur(img, (0, 0), .1 + 13 * a * w / 720).astype(float); hot = cv2.GaussianBlur(np.maximum(b - 70, 0), (0, 0), 24 * w / 720)
    o = b * (1 + np.array([-.15, .45, .55]) * a) + hot * np.array([.3, 1.4, 1.9]) * a + np.array([0, 20, 13]) * a
    y, x = np.mgrid[0:h, 0:w]; e = np.exp(-((h - y) / (h * .055)) ** 2) * (np.exp(-(x / (w * .28)) ** 2) + .8 * np.exp(-((w - x) / (w * .28)) ** 2)); return _f(o + e[..., None] * np.array([10, 90, 170]) * a)
def hook_strobe(img, matte, k):
    """First 8 frames: only the front subject (matte 0..1) flips to negative on even frames."""
    if k > 6 or k % 2: return img
    m = cv2.GaussianBlur(matte.astype(np.float32), (0, 0), 2)[..., None]; return _f(img * (1 - m) + (255 - img.astype(float)) * m)
