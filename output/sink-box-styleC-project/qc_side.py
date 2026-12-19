# qc_side.py REF.mp4 EDIT.mp4 OUTDIR  -> side-by-side sheets (reference | edit) at matched moments
import sys, cv2, numpy as np
REF, EDIT, OUT = sys.argv[1:4]
PAIRS = {
  '1-hook-keyword-build': [(2, 2), (9, 47), (16, 51), (23, 56)],
  '2-hud-3d-object-sweep': [(30, 66), (60, 70), (85, 85), (110, 160)],
  '3-tracked-behind-subject': [(69, 99), (77, 101), (150, 125), (220, 150)],
  '4-flash-settle': [(285, 264), (287, 266), (290, 269), (300, 279), (317, 299)],
  '5-random-drop-and-label': [(385, 293), (395, 297), (410, 306), (318, 343), (341, 355)],
  '6-second-tracked-pair': [(69, 650), (77, 656), (120, 690)],
  '7-ending': [(729, 685), (731, 687), (740, 695), (779, 716)],
}
def grab(path, idx):
    cap = cv2.VideoCapture(path); want = set(idx); got = {}; i = 0
    while len(got) < len(want):
        ok, f = cap.read()
        if not ok: break
        if i in want: got[i] = cv2.resize(f, (432, 768), interpolation=cv2.INTER_AREA)
        i += 1
    return got
R = grab(REF, [a for v in PAIRS.values() for a, _ in v]); E = grab(EDIT, [b for v in PAIRS.values() for _, b in v])
for name, pairs in PAIRS.items():
    cols = []
    for a, b in pairs:
        ra, eb = R[a].copy(), E[b].copy()
        cv2.putText(ra, f'REF f{a}', (10, 34), 0, 1.0, (0, 255, 255), 2); cv2.putText(eb, f'EDIT f{b}', (10, 34), 0, 1.0, (0, 255, 0), 2)
        cols.append(np.vstack([ra, eb]))
    cv2.imwrite(f'{OUT}/{name}.jpg', np.hstack(cols), [cv2.IMWRITE_JPEG_QUALITY, 82])
print('ok')
