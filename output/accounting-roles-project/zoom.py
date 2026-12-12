# Slight zoom: hard punch-ins (1.10x) on sentence breaks inside long shots + a slow 2.5 % push within every segment.
# Anchored on the speaker's head centre (from heads.json) so the head grows in place and never moves into graphics.
import numpy as np
A = {'S1': (583, 430), 'S2': (560, 745), 'S2w': (577, 432), 'S3': (545, 430), 'S4': (500, 540), 'S5': (480, 540), 'S6': (620, 415)}
SEGS = [(0, 4.93, 1.0, 'S1'), (4.93, 10.4, 1.0, 'S2'), (10.4, 13.75, 1.10, 'S2'), (13.75, 18.37, 1.0, 'S2'), (18.37, 23.57, 1.0, 'S2'),
        (23.57, 26.87, 1.10, 'S2w'), (26.87, 32.3, 1.0, 'S3'), (32.3, 35.62, 1.10, 'S3'), (35.62, 40.38, 1.0, 'S4'), (40.38, 43.02, 1.10, 'S4'),
        (43.02, 45.3, 1.0, 'S4'), (45.3, 48.9, 1.0, 'S5'), (48.9, 51.04, 1.10, 'S5'), (51.04, 53.5, 1.0, 'S6'), (53.5, 99, 1.08, 'S6')]
def zoom_at(t):
    for a, b, z, s in SEGS:
        if a <= t < b:
            p = min(1, (t - a) / max(0.1, min(b, 55.47) - a)); return z * (1 + 0.025 * p), A[s]
    return 1.0, A['S6']
def M(t):
    s, (ax, ay) = zoom_at(t); return np.float32([[s, 0, ax - ax * s], [0, s, ay - ay * s]])
