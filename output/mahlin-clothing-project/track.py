# Face track (YuNet) for every frame + MODNet person matte for chosen ranges.
import cv2, numpy as np, json, sys, os, onnxruntime as ort
SRC, MODELS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(f"{OUT}/matte", exist_ok=True)
MATTE_RANGES = [(0, 7.25), (15.8, 19.4), (27.85, 33.7), (36.4, 39.1)]
det = cv2.FaceDetectorYN.create(f"{MODELS}/yunet.onnx", "", (540, 960), 0.6, 0.3, 50)
sess = ort.InferenceSession(f"{MODELS}/modnet.onnx", providers=["CPUExecutionProvider"])
iname = sess.get_inputs()[0].name
cap = cv2.VideoCapture(SRC); fps = 30; track = []; n = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    t = n / fps
    small = cv2.resize(fr, (540, 960))
    _, faces = det.detect(small)
    if faces is not None and len(faces):
        f = max(faces, key=lambda r: r[2] * r[3]) * 2  # back to 1080x1920
        track.append([n, float(f[0] + f[2] / 2), float(f[1] + f[3] / 2), float(f[2]), float(f[3]), float(faces[0][14])])
    else:
        track.append([n, None, None, None, None, 0])
    if any(a <= t <= b for a, b in MATTE_RANGES):
        x = cv2.resize(fr, (512, 896))[:, :, ::-1].astype(np.float32) / 127.5 - 1
        m = sess.run(None, {iname: x.transpose(2, 0, 1)[None]})[0][0, 0]
        cv2.imwrite(f"{OUT}/matte/{n:05d}.png", (np.clip(m, 0, 1) * 255).astype(np.uint8))
    n += 1
json.dump(track, open(f"{OUT}/track_raw.json", "w"))
print("frames", n)
