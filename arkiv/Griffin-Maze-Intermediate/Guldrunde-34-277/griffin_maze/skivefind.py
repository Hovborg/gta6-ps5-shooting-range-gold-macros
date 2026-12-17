"""Find én papskive, hvis plads og stoerrelse er ventet: hoved (rund roed midte) lige over krop (hoej roed midte).

s er afstanden fra hovedets til kroppens midte i billedpunkter. Alle maal foelger den:
kroppens midte er .12 s bred og .20 s hoej, hovedets .165 s. Virker ens med pistol, haglgevaer og kikkert.
"""
import functools

import cv2 as cv
import numpy as np

from . import pletter

KA, KB, HA = .060, .100, .083


@functools.lru_cache(maxsize=400)
def _kerne(a4, b4):
    """Ellipse med halvakser a4/4, b4/4 minus ringen udenom."""
    a, b = a4 / 4, b4 / 4
    R = int(np.ceil(max(a, b) * 1.9)) + 1
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.sqrt((x / a) ** 2 + (y / b) ** 2)
    ind = np.clip((1. - d) * min(a, b) + .5, 0, 1)
    ring = ((d > 1.35) & (d < 1.9)).astype(np.float64)
    return (ind / ind.sum() - ring / ring.sum()).astype(np.float32)


def _k(a, b):
    return _kerne(max(6, int(round(a * 4))), max(6, int(round(b * 4))))


def _lys_ring(g, cx, cy, a, b):
    l0, l1, l = pletter.ring(g[:, :, 1], cx, cy, a, b)
    m = float(g[max(0, int(cy) - 1):int(cy) + 2, max(0, int(cx) - 1):int(cx) + 2, 1].mean())
    return l > 1.35 * m + 6 and l0 > .30 * l and l1 > .42 * l


def find(f, X, s, y0=10, y1=560, dx=45, kryds=False, graense=.10, roed=None, pile=(), enkelt=.20):
    """Papskiven ved x = X (+- dx) med kroppens midte mellem y0 og y1.
    -> dict(k=(x, y, styrke) | None, h=(x, y, styrke) | None, v=samlet styrke) eller None"""
    lo = lambda v: max(0, v)
    M = int(.22 * s) + 6
    xa, xb = max(0, int(X - dx) - M), min(1280, int(X + dx) + M + 1)
    ya, yb = max(0, int(y0 - 1.1 * s) - M), min(720, int(y1) + M + 1)
    if xb - xa < 2 * M or yb - ya < 2 * M:
        return None
    g = f[ya:yb, xa:xb]
    q = (roed or pletter.roed)(g)
    for px, py, *_ in pile:     # maalpilene er ogsaa roede og sidder lige over hovedet
        px, py = int(px) - xa, int(py) - ya
        q[lo(py - 10):lo(py + 11), lo(px - 15):lo(px + 16)] = 0
    taet = xa - 8 < 640 < xb + 8 and ya - 8 < 360 < yb + 8
    if taet:                    # sigteprikken er hvid: hullet lukkes med omgivelsernes roedhed
        cx, cy = 640 - xa, 360 - ya
        x_, y_ = max(0, cx - 14), max(0, cy - 14)
        u = q[y_:cy + 15, x_:cx + 15]
        if u.size:
            u[:] = np.maximum(u, cv.morphologyEx(u, cv.MORPH_CLOSE, _EL))
    mk = cv.filter2D(q, cv.CV_32F, _k(KA * s, KB * s), borderType=cv.BORDER_REPLICATE)
    mh = cv.filter2D(q, cv.CV_32F, _k(HA * s, HA * s), borderType=cv.BORDER_REPLICATE)
    H, W = q.shape
    # Hovedet ligger s over kroppen, 9 % op og ned og lidt til siden
    n = max(3, int(round(.18 * s)) | 1)
    hd = cv.dilate(mh, np.ones((n, max(3, int(.07 * s) | 1)), np.uint8), borderType=cv.BORDER_CONSTANT, borderValue=0)
    d = int(round(s))
    hs = np.zeros_like(hd)
    if d < H:
        hs[d:] = hd[:H - d]
    ax, bx = lo(int(X - dx) - xa), int(X + dx) + 1 - xa
    ay, by = lo(int(y0) - ya), int(y1) + 1 - ya
    P, Q = np.clip(mk, 0, .45), np.clip(hs, 0, .45)
    T = (P + Q)[ay:by, ax:bx].copy()
    if not T.size:
        return None
    a, b, c = KA * s, KB * s, HA * s
    for _ in range(5):
        _, v, _, (x, y) = cv.minMaxLoc(T)
        x, y = x + ax, y + ay
        if v < graense:
            return None
        k = h = None
        if mk[y, x] >= graense and _lys_ring(g, x, y, a, b):
            k = x, y, float(mk[y, x])
        Y0, Y1, X0, X1 = lo(y - d - n // 2), y - d + n // 2 + 1, lo(x - int(.06 * s) - 2), x + int(.06 * s) + 3
        if Y1 > Y0 + 1:
            _, w, _, (u, z) = cv.minMaxLoc(mh[Y0:Y1, X0:X1])
            if w >= graense and _lys_ring(g, X0 + u, Y0 + z, c, c):
                h = X0 + u, Y0 + z, float(w)
        if k and h or (k or h) and (k or h)[2] >= enkelt:
            ud = dict(v=float(v), k=None, h=None, s=s)
            for navn, p, A, B in (("k", k, a, b), ("h", h, c, c)):
                if p:
                    px, py = xa + p[0], ya + p[1]
                    if taet and abs(px - 640) < A + 10 and abs(py - 360) < B + 10:
                        r = pletter.midte_fri(f, px, py, 8, -8, 8, navn, kryds)
                        if r:
                            px, py = r[1], r[2]
                    else:
                        px, py = _tyngde(q, p[0], p[1], A, B, xa, ya)
                    ud[navn] = px, py, p[2]
            if ud["k"] and ud["h"]:
                ud["s"] = ud["k"][1] - ud["h"][1]
            return ud
        cv.ellipse(T, (x - ax, y - ay), (max(3, int(1.2 * a)), max(4, int(1.2 * b))), 0, 0, 360, -1., -1)
    return None


_EL = cv.getStructuringElement(cv.MORPH_ELLIPSE, (13, 13))


def _tyngde(q, cx, cy, a, b, xa, ya):
    rx, ry = int(a * 1.35) + 1, int(b * 1.35) + 1
    x0, y0 = max(0, int(cx) - rx), max(0, int(cy) - ry)
    w = q[y0:int(cy) + ry + 1, x0:int(cx) + rx + 1]
    w = np.clip(w - .5 * float(np.percentile(w, 88)), 0, None)
    t = float(w.sum())
    if t < 1e-3:
        return xa + cx, ya + cy
    yy, xx = np.mgrid[0:w.shape[0], 0:w.shape[1]]
    return xa + x0 + float((w * xx).sum()) / t, ya + y0 + float((w * yy).sum()) / t
