# Shared timeline: shots, digital punch-ins (camera) and helpers used by prep.py and composite.py.
FPS, W, H, N = 30, 1080, 1920, 1170
SHOTS = [0, 3.933, 7.233, 12.733, 15.8, 25.033, 27.867, 33.667, 36.433, 39.03]
# (t0, t1, scale0, scale1, anchor_mode) - scale about the speaker's face; "face" anchors to the
# face position at t0, so the punch-in reads as a second camera angle.
CAMS = [
    (0.0, 3.933, 1.00, 1.05, "center"),   # slow push while she walks in
    (3.933, 7.233, 1.04, 1.08, "face"),
    (7.233, 9.05, 1.00, 1.03, "center"),
    (9.05, 12.733, 1.20, 1.23, "face"),   # punch-in on the second sentence
    (12.733, 15.8, 1.02, 1.06, "face"),
    (15.8, 19.42, 1.00, 1.03, "center"),
    (19.42, 21.7, 1.24, 1.27, "face"),   # punch-in: "like this piece, cotton"
    (21.7, 25.033, 1.02, 1.05, "center"),
    (25.033, 27.867, 1.02, 1.06, "face"),
    (27.867, 29.62, 1.00, 1.02, "center"),
    (29.62, 33.667, 1.16, 1.20, "face"),  # punch-in on the number
    (33.667, 36.433, 1.02, 1.06, "face"),
    (36.433, 39.1, 1.14, 1.18, "brand"),  # brand layout: speaker pushed to the left
]
def cam_at(t):
    for c in CAMS:
        if c[0] <= t < c[1]: return c
    return CAMS[-1]
