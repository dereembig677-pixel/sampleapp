"""Face boxes with YuNet (models/yunet.onnx, MIT). faces(bgr) -> [(x, y, w, h, score, nose_x, nose_y)] in input pixels."""
import os, cv2
_M = {}
def faces(im, width=480, thr=.6):
    k = width / im.shape[1]; s = cv2.resize(im, None, fx=k, fy=k); sz = (s.shape[1], s.shape[0])
    d = _M.get(sz) or _M.setdefault(sz, cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', 'yunet.onnx'), '', sz, thr))
    r = d.detect(s)[1]
    return [] if r is None else sorted(((f[0] / k, f[1] / k, f[2] / k, f[3] / k, float(f[14]), f[8] / k, f[9] / k) for f in r), key=lambda f: -f[2])
