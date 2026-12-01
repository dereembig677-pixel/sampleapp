# Object tracks for callouts (OpenCV CSRT on half-res frames). Output: {name: {clip, f0, pts:[[cx,cy,w,h],...]}} full-res px.
# usage: python3 track.py <r1.mp4> <r2.mp4> <out.json>
import sys, json, cv2
FPS = 60000 / 1001
TRACKS = {  # name: (clip, start s, end s, init bbox x,y,w,h at start, full-res)
    'shock_c1': (1, 23.45, 29.40, (400, 230, 110, 150)),
    'knob_c2':  (2, 54.90, 58.90, (220, 900, 320, 230)),
}
CAM = set()   # static objects: follow the camera's motion (LK features + RANSAC similarity), immune to drift
def cam_track(path, f0, f1, bb):
    import numpy as np
    cap = cv2.VideoCapture(path); cap.set(1, f0); ok, fr = cap.read()
    prev = cv2.cvtColor(cv2.resize(fr, None, fx=S, fy=S), cv2.COLOR_BGR2GRAY)
    M = np.eye(3); cx, cy = bb[0] + bb[2] / 2, bb[1] + bb[3] / 2; pts = [[cx, cy, bb[2], bb[3]]]
    for n in range(f0 + 1, f1 + 1):
        ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(fr, None, fx=S, fy=S), cv2.COLOR_BGR2GRAY)
        p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 8)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
        A, inl = cv2.estimateAffinePartial2D(p0[st == 1], p1[st == 1], method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if A is not None: M = np.vstack([A, [0, 0, 1]]) @ M
        p = M @ np.array([cx * S, cy * S, 1.0]); sc = np.sqrt(abs(np.linalg.det(M[:2, :2])))
        pts.append([round(p[0] / S, 1), round(p[1] / S, 1), round(bb[2] * sc), round(bb[3] * sc)]); prev = g
    return pts
S = 0.5; out = {}
for name, (clip, a, b, bb) in TRACKS.items():
    if name in CAM:
        pts = cam_track(sys.argv[clip], round(a * FPS), round(b * FPS), bb)
        out[name] = dict(clip=clip, f0=round(a * FPS), pts=pts); print(name, 'camera-motion track', len(pts), 'end', pts[-1][:2]); continue
    cap = cv2.VideoCapture(sys.argv[clip]); f0 = round(a * FPS); f1 = round(b * FPS); cap.set(1, f0)
    ok, fr = cap.read(); fr = cv2.resize(fr, None, fx=S, fy=S)
    tr = cv2.TrackerCSRT.create(); tr.init(fr, tuple(int(v * S) for v in bb))
    pts = [[bb[0] + bb[2] / 2, bb[1] + bb[3] / 2, bb[2], bb[3]]]; lost = 0
    for n in range(f0 + 1, f1 + 1):
        ok, fr = cap.read()
        if not ok: break
        ok, r = tr.update(cv2.resize(fr, None, fx=S, fy=S))
        if ok: x, y, w, h = [v / S for v in r]; pts.append([round(x + w / 2, 1), round(y + h / 2, 1), round(w), round(h)])
        else: pts.append(pts[-1]); lost += 1
    # light temporal smoothing (centred 9-frame mean) so callouts glide instead of jitter
    sm = []
    for i in range(len(pts)):
        win = pts[max(0, i - 4):i + 5]; sm.append([round(sum(p[k] for p in win) / len(win), 1) for k in range(4)])
    out[name] = dict(clip=clip, f0=f0, pts=sm)
    print(name, 'frames', len(sm), 'lost', lost, 'start', sm[0][:2], 'end', sm[-1][:2])
json.dump(out, open(sys.argv[3], 'w'))
