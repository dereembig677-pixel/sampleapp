# Builds one 33^3 .cube LUT per source clip (white balance, shot matching, tone, hue-selective saturation)
# usage: python3 grade.py <outdir> [preview frames...]
import sys, os, numpy as np, cv2

P = {
    # wb: per-channel gains (R,G,B); sat: global; blue: extra factor on blues; black: lift; contrast: S-curve mix
    1: dict(wb=(0.975, 1.02, 0.99), sat=0.80, blue=0.86, red=0.92, black=0.020, contrast=0.16, gamma=1.00, expo=1.00),
    2: dict(wb=(0.955, 1.025, 1.00), sat=1.06, blue=0.90, red=0.97, black=-0.012, contrast=0.22, gamma=1.03, expo=1.01),
}

def smooth(x): return x * x * (3 - 2 * x)

def grade(rgb, p):
    x = np.clip(rgb * np.array(p['wb']) * p['expo'], 0, 1.2)
    # highlight roll-off (soft knee above 0.82), keeps fluorescent walls from clipping hard
    k, a = 0.82, 1.6; over = np.maximum(x - k, 0)
    x = np.where(x > k, k + (1 - k) * (1 - np.exp(-a * over / (1 - k))) / (1 - np.exp(-a * (1.2 - k) / (1 - k))), x)
    x = np.clip(x, 0, 1)
    x = x ** p['gamma']
    x = x * (1 - p['contrast']) + smooth(x) * p['contrast']
    x = p['black'] + x * (1 - max(p['black'], 0))
    x = np.clip(x, 0, 1)
    # saturation in HSV-ish space via luma mixing, hue-selective
    luma = (x @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    hsv = cv2.cvtColor((x.reshape(-1, 1, 3)).astype(np.float32), cv2.COLOR_RGB2HSV).reshape(x.shape)
    h = hsv[..., 0]  # 0..360
    def band(c, w): d = np.abs(((h - c + 180) % 360) - 180); return np.clip(1 - d / w, 0, 1)
    skin = band(25, 22)
    s = p['sat'] * (1 - band(215, 35) * (1 - p['blue'])) * (1 - band(355, 18) * (1 - p['red']))
    s = s * (1 - skin) + np.maximum(s, 0.97) * skin  # protect skin from desaturation
    x = luma + (x - luma) * s[..., None]
    return np.clip(x, 0, 1)

def write_cube(path, p, n=33):
    g = np.linspace(0, 1, n, dtype=np.float32)
    b, gg, r = np.meshgrid(g, g, g, indexing='ij')  # .cube: red fastest
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = grade(rgb.reshape(n * n, n, 3), p).reshape(-1, 3)
    with open(path, 'w') as f:
        f.write(f'TITLE "shock-short clip grade"\nLUT_3D_SIZE {n}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for v in out: f.write(f'{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n')

if __name__ == '__main__':
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    for c, p in P.items(): write_cube(f'{od}/clip{c}.cube', p)
    print('luts written')
