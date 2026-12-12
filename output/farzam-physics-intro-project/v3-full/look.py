# Retouch + colour grade + sharpening for the Farzam footage (applied under the graphics).
import cv2, numpy as np, os
J = os.path.dirname(os.path.abspath(__file__)); MV = J + "/../job/mattes"; ML = J + "/../job/mattes_l"
OW, OH = 1920, 1080
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = (1 - 0.13 * np.clip(((xx - OW / 2) / (OW * 0.62)) ** 2 + ((yy - OH * 0.45) / (OH * 0.72)) ** 2, 0, 1) ** 1.4)[..., None]

def _ld(d, i):
    while not os.path.exists(f"{d}/m{i:05d}.png") and i > 0: i -= 1
    return cv2.imread(f"{d}/m{i:05d}.png", 0).astype(np.float32) / 255

def person(t):
    """soft person matte, full frame"""
    k = t * 15; k0 = int(k); f = k - k0
    full = np.zeros((OH, OW), np.float32)
    if t < 12.7:
        m = _ld(ML, k0) * (1 - f) + _ld(ML, k0 + 1) * f
        full[:, 400:1700] = cv2.resize(m, (1300, 1080))
    else:
        m = _ld(MV, k0) * (1 - f) + _ld(MV, k0 + 1) * f
        full[:, 731:1339] = cv2.resize(m, (608, 1080))
    return np.clip((full - 0.3) / 0.5, 0, 1)

X0, X1, Y0 = 560, 1520, 120          # speaker region (retouch only works here)
def skin_mask(img8, pm):
    c = img8[Y0:, X0:X1]
    ycc = cv2.cvtColor(c, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    Y, Cr, Cb = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    s = (np.clip((Cr - 133) / 8, 0, 1) * np.clip((176 - Cr) / 8, 0, 1) *
         np.clip((Cb - 77) / 8, 0, 1) * np.clip((130 - Cb) / 8, 0, 1) * np.clip((Y - 45) / 25, 0, 1))
    s *= pm[Y0:, X0:X1]
    s = cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(s, (0, 0), 4)

def retouch(img8, pm):
    """frequency-separation style skin smoothing: even out blotches, keep pores/edges, soft fill light"""
    c = img8[Y0:, X0:X1]
    s = skin_mask(img8, pm)[..., None]
    f = c.astype(np.float32) / 255
    # remove only the mid-frequency band (blotches, uneven tone); keep fine texture and large shape
    lo = cv2.GaussianBlur(f, (0, 0), 3.0)
    fine = f - cv2.GaussianBlur(f, (0, 0), 0.9)
    ret = lo + fine * 0.95
    ret = ret * 1.02 + 0.004                                     # gentle fill light on skin
    out = img8.astype(np.float32) / 255
    out[Y0:, X0:X1] = f * (1 - 0.6 * s) + ret * (0.6 * s)
    full = np.zeros((OH, OW), np.float32); full[Y0:, X0:X1] = s[..., 0]
    return out, full

def grade(x, skin):
    # gentle filmic S-curve with a soft highlight roll-off (keeps the bright screen from clipping)
    s = x * x * (3 - 2 * x)
    y = x + 0.16 * (s - x)
    y = np.where(y > 0.86, 0.86 + (y - 0.86) * 0.78, y)
    y = 0.012 + y * 0.985                                        # tiny black lift: deep, not crushed
    # colour: cool-clean screen, warm skin, slightly teal shadows (orange/teal harmony with the site)
    lum = (0.114 * y[..., 0] + 0.587 * y[..., 1] + 0.299 * y[..., 2])[..., None]
    sh = np.clip(1 - lum / 0.45, 0, 1) ** 2
    y = y + sh * np.array([0.012, 0.004, -0.008], np.float32)    # B,G,R shadows -> teal
    y = y * np.array([1.018, 1.0, 0.972], np.float32)                      # take a little warmth out (B up, R down)
    sat = 1.06 - 0.08 * skin[..., None]                          # richer colours, skin left natural
    y = lum + (y - lum) * sat
    return np.clip(y * VIG, 0, 1)

def sharpen(y, skin):
    b = cv2.GaussianBlur(y, (0, 0), 0.9)
    d = y - b
    d = np.clip(d, -0.05, 0.05)                                  # no halos
    return np.clip(y + d * (0.55 * (1 - 0.8 * skin))[..., None], 0, 1)

# crop: keep only the monitor + speaker (no wall/bezel margins), 16:9, scaled back to 1920x1080
CX, CY, CW, CH = 84, 11, 1766, 993
def crop(a):
    return cv2.resize(a[CY:CY + CH, CX:CX + CW], (OW, OH), interpolation=cv2.INTER_CUBIC)

def look(src8, t):
    pm = person(t)
    out, skin = retouch(src8, pm)
    g = crop(grade(out, skin)); sk = crop(skin)
    return sharpen(g, sk)
