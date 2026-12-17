"""Smaa roede midter i kikkerten: papskiver langt vaek, hvor midten kun er ca. 11 x 21 billedpunkter (krop) eller 16 x 16 (hoved).

Feltet skal vaere roedt med hvidt papir paa begge sider. Hjulets plader falder fra, fordi de er roede i en stoerre kreds.
"""
import cv2 as cv
import numpy as np

X0, Y0, X1, Y1 = 170, 30, 1110, 690
_yy, _xx = np.mgrid[Y0:Y1, X0:X1]
_LINSE = (_xx - 640) ** 2 + (_yy - 360) ** 2 < 455 ** 2
_LINSE[672 - Y0:, 552 - X0:728 - X0] = False


def _kerne(a, b, ud=1.55, yd=2.3):
    R = int(np.ceil(max(a, b) * yd)) + 1
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.sqrt((x / a) ** 2 + (y / b) ** 2)
    ind, ring = (d <= 1.).astype(float), ((d > ud) & (d < yd)).astype(float)
    return (ind / ind.sum() - ring / ring.sum()).astype(np.float32)


KERNER = dict(k=(_kerne(5.5, 10.5), 5.5, 10.5), h=(_kerne(8., 8.), 8., 8.), l=(_kerne(6., 6.), 6., 6.))      # l: lille, fjernt hoved


def roed(f):
    g = cv.GaussianBlur(f[Y0:Y1, X0:X1], (3, 3), 0).astype(np.float32)
    b, gr, r = cv.split(g)
    q = (r - cv.max(b, gr)) / (r + 10.)
    q[(gr - b) > .38 * (r - b) + 2] = 0
    q[~_LINSE] = 0
    return np.clip(q, 0, .62), g.min(2)


def find(f, slags="k", graense=.14, antal=8):
    """-> [(styrke, x, y)] sorteret efter styrke."""
    k, a, b = KERNER[slags]
    q, lys = roed(f)
    m = cv.filter2D(q, cv.CV_32F, k, borderType=cv.BORDER_REPLICATE)
    H, W = q.shape
    ud = []
    for _ in range(antal * 3):
        _, v, _, (x, y) = cv.minMaxLoc(m)
        if v < graense or len(ud) >= antal:
            break
        cv.ellipse(m, (x, y), (int(a * 2), int(b * 1.6)), 0, 0, 360, -1., -1)
        # Hvidt papir til begge sider: lysere end baggrunden og uden farve
        dx = int(a * 2.4) + (2 if slags != "l" else -1)
        V = [lys[max(0, y - 4):y + 5, max(0, x + s * dx - 3):max(1, x + s * dx + 4)] for s in (-1, 1)]
        if min(p.size for p in V) == 0:
            continue
        p = min(float(np.median(p)) for p in V)
        rx, ry = int(a * 1.4) + 1, int(b * 1.4) + 1
        w = q[max(0, y - ry):y + ry + 1, max(0, x - rx):x + rx + 1]
        w = np.clip(w - .5 * float(np.percentile(w, 90)), 0, None)
        t = float(w.sum())
        if t <= 0:
            continue
        yy, xx = np.mgrid[0:w.shape[0], 0:w.shape[1]]
        cx, cy = max(0, x - rx) + float((w * xx).sum()) / t, max(0, y - ry) + float((w * yy).sum()) / t
        midt = float(np.median(lys[max(0, y - 2):y + 3, max(0, x - 2):x + 3]))
        if p > 1.42 * midt + 10:
            ud.append((round(v, 3), X0 + cx, Y0 + cy))
    return ud
