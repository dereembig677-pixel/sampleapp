# Virtual camera for the Tabriz menswear hook: output frame -> (source frame, zoom, centre).
# Wide push -> fast punch-in on the man at «لباس» (1.10 s) -> hold -> pull back to wide at «از کجا» (3.09 s)
# -> last source frame held to 5.0 s while the push continues.
import json, math
FPS = 30; NSRC = 129; DUR = 5.0; NOUT = int(DUR * FPS); W, H = 1080, 1920
CLOSE_C = (0.713, 0.395)
expo = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p)
def wide1(t): return 1.0 + 0.04 * t / 1.10, (0.5, 0.5)
def close(t): return 1.62 + 0.06 * (t - 1.10) / 1.99, CLOSE_C
def wide2(t): return 1.02 + 0.05 * (t - 3.09) / 1.91, (0.5, 0.5)
def mix(a, b, p):
    (za, ca), (zb, cb) = a, b
    return math.exp(math.log(za) + (math.log(zb) - math.log(za)) * p), (ca[0] + (cb[0] - ca[0]) * p, ca[1] + (cb[1] - ca[1]) * p)
def cam(t):
    if t < 1.10: return wide1(t)
    if t < 1.34: return mix(wide1(t), close(t), expo((t - 1.10) / 0.24))
    if t < 3.09: return close(t)
    if t < 3.40: return mix(close(t), wide2(t), expo((t - 3.09) / 0.31))
    return wide2(t)
def src_frame(t): return min(int(round(t * FPS)), NSRC - 1)
def matrix(z, c):
    cw, ch = W / z, H / z
    x0 = min(max(c[0] * W - cw / 2, 0), W - cw); y0 = min(max(c[1] * H - ch / 2, 0), H - ch)
    return z, x0, y0                       # out = (src - (x0, y0)) * z
if __name__ == '__main__':
    bt = {int(k): v for k, v in json.load(open('button_track.json')).items()}
    anchor = {}
    for n in range(NOUT):
        t = n / FPS; z, x0, y0 = matrix(*cam(t)); s = src_frame(t)
        if s in bt: anchor[str(n)] = [round((bt[s][0] - x0) * z, 1), round((bt[s][1] - y0) * z, 1)]
    json.dump(anchor, open('anchor.json', 'w'))
    for n in (33, 40, 45, 60, 90): print(n, cam(n / FPS), anchor.get(str(n)))
