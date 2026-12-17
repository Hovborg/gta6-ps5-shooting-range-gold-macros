"""Detect the white pickup name next to its pink dot before the L1 icon settles."""
import cv2 as cv
import numpy as np

X0, Y0, X1, Y1 = 300, 330, 1276, 690


def tekst(f):
    """-> (lysstyrke af navnet, x, y) for prikken med den lyseste tekst, eller None"""
    g = f[Y0:Y1, X0:X1].astype(np.int16)
    b, gr, r = g[..., 0], g[..., 1], g[..., 2]
    m = ((r > 170) & (r - gr > 70) & (b - gr > 10) & (r - b > 25)).astype(np.uint8)
    n, _, st, c = cv.connectedComponentsWithStats(m, connectivity=8)
    bedst = None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (7 <= w <= 17 and 7 <= h <= 17 and a > .6 * w * h):
            continue
        cx, cy = int(c[i][0]), int(c[i][1])
        q = g[max(0, cy - 8):cy + 9, cx + 12:cx + 110]
        if q.size == 0 or q.shape[1] < 60:
            continue
        lys = q.min(2)
        # Bogstaver: mindst 6 % og hoejst 60 % af feltet er hvidt, og de fordeler sig over hele bredden
        hvid = lys > 200
        del_ = hvid.mean()
        sp = hvid[:, :48].mean(), hvid[:, 48:].mean()
        v = float(np.percentile(lys, 90))
        if .06 < del_ < .6 and min(sp) > .03 and (bedst is None or v > bedst[0]):
            bedst = v, X0 + cx, Y0 + cy
    return bedst


def hvid(f):
    q = tekst(f)
    return bool(q and q[0] >= 218)
