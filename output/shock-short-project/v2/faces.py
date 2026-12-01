# Face boxes for every frame (detected every STEP frames, held in between), used to keep text off faces and for QC.
# usage: python3 faces.py <model.tflite> <video> <out.json>
import sys, json, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
STEP = 4
det = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
    base_options=BaseOptions(model_asset_path=sys.argv[1]), min_detection_confidence=0.45))
cap = cv2.VideoCapture(sys.argv[2]); n = 0; out = {}
while True:
    ok, f = cap.read()
    if not ok: break
    if n % STEP == 0:
        h, w = f.shape[:2]; s = 0.5
        img = cv2.cvtColor(cv2.resize(f, (int(w * s), int(h * s))), cv2.COLOR_BGR2RGB)
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=img))
        boxes = []
        for d in r.detections:
            b = d.bounding_box
            if d.categories[0].score < 0.45: continue
            # expand to cover hair/forehead/chin
            x, y, bw, bh = b.origin_x / s, b.origin_y / s, b.width / s, b.height / s
            boxes.append([round(x - 0.25 * bw), round(y - 0.45 * bh), round(bw * 1.5), round(bh * 1.75), round(d.categories[0].score, 2)])
        out[n] = boxes
    n += 1
json.dump(dict(step=STEP, frames=n, boxes=out), open(sys.argv[3], 'w'))
print(sys.argv[2], n, 'frames;', sum(1 for v in out.values() if v), 'sampled frames with faces')
