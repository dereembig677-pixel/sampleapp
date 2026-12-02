import numpy as np, cv2, os, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
M = os.path.expanduser("~/models")
_fd = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
    base_options=BaseOptions(model_asset_path=f"{M}/blaze_face_short_range.tflite"), min_detection_confidence=0.45))
_seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=f"{M}/selfie_multiclass.tflite"), output_category_mask=True))
def faces(bgr):
    """face boxes (x0,y0,x1,y1) in frame px, padded; from detector + face-skin/hair segmentation"""
    H, W = bgr.shape[:2]; rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    out = []
    im = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
    for d in _fd.detect(im).detections:
        b = d.bounding_box; out.append([b.origin_x, b.origin_y - 0.35 * b.height, b.origin_x + b.width, b.origin_y + b.height * 1.15])
    cm = _seg.segment(im).category_mask.numpy_view()  # 0 bg,1 hair,2 body-skin,3 face-skin,4 clothes,5 others
    fm = ((cm == 3) | (cm == 1)).astype(np.uint8)
    fm = cv2.resize(fm, (W, H), interpolation=cv2.INTER_NEAREST)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fm)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a > W * H * 0.0006 and h > H * 0.012: out.append([x, y, x + w, y + h])
    # pad 4% of width
    p = W * 0.035
    return [[max(0, a - p), max(0, b - p), min(W, c + p), min(H, d + p)] for a, b, c, d in out]
_rs = None
def person_matte(bgr):
    global _rs
    from rembg import new_session, remove
    if _rs is None: _rs = new_session("u2net_human_seg")
    from PIL import Image
    a = remove(Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)), session=_rs, only_mask=True)
    return np.array(a).astype(np.float32) / 255.0
def head_matte(bgr):
    """soft mask of heads (face skin + hair) for text-behind-head"""
    H, W = bgr.shape[:2]
    im = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
    cm = _seg.segment(im).category_mask.numpy_view()
    m = ((cm == 3) | (cm == 1)).astype(np.float32)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)); m = cv2.GaussianBlur(m, (0, 0), 2.5)
    return np.clip(m * 1.4, 0, 1)
