"""Roede maal i kikkerten. Et maal er et roedt felt, der er tydeligt roedere end ringen omkring det.

Roedhed maales som forhold mellem farverne, saa dag, nat, indtoning og Focus giver samme svar.
"""
import cv2 as cv, numpy as np

X0, Y0, X1, Y1 = 150, 24, 1130, 696      # kikkertens synsfelt
K = 4                                     # nedskalering
_B, _H = (X1 - X0) // K, (Y1 - Y0) // K
# Cirkelrund linse, tekst nederst og teksten ved traef hoerer ikke til billedet
_yy, _xx = np.mgrid[0:_H, 0:_B]
_LINSE = ((_xx * K + X0 - 640) ** 2 + (_yy * K + Y0 - 360) ** 2 < 468 ** 2)
_LINSE[(672 - Y0) // K:(708 - Y0) // K, (552 - X0) // K:(728 - X0) // K] = False


def roed(f):
    g = cv.resize(f[Y0:Y1, X0:X1], (_B, _H), interpolation=cv.INTER_AREA).astype(np.float32)
    b, gr, r = cv.split(g)
    q = (r - cv.max(b, gr)) / (r + 10.)
    q[(gr - b) > .38 * (r - b) + 2] = 0    # gyldne gnister og trae
    q[~_LINSE] = 0
    return np.clip(q, 0, .62)


def _kerne(a, b, ud=1.32, yd=1.75):
    """Ellipse med halvakser a,b (billedpunkter) minus ringen udenom."""
    A, B = a / K, b / K
    R = int(np.ceil(max(A, B) * yd)) + 1
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.sqrt((x / A) ** 2 + (y / B) ** 2)
    ind = np.clip((.94 - d) * min(A, B) + .5, 0, 1)
    ring = ((d > ud) & (d < yd)).astype(np.float64)
    return (ind / ind.sum() - ring / ring.sum()).astype(np.float32)


KERNER = dict(hjul=(_kerne(27, 27), 27, 27, .13), for_=(_kerne(34, 57), 34, 57, .12), bag=(_kerne(19, 32), 19, 32, .10))


def find(f, slags, q=None, antal=8, graense=None):
    """-> [(styrke,x,y)] sorteret efter styrke. x,y er midten i billedpunkter."""
    k, a, b, g = KERNER[slags]
    g = graense or g
    if q is None:
        q = roed(f)
    m = cv.filter2D(q, cv.CV_32F, k, borderType=cv.BORDER_REPLICATE)
    ud = []
    for _ in range(antal):
        _, v, _, (x, y) = cv.minMaxLoc(m)
        if v < g:
            break
        # Finjuster med tyngdepunktet i selve feltet
        rx, ry = int(a / K * 1.15) + 1, int(b / K * 1.15) + 1
        x0, y0 = max(0, x - rx), max(0, y - ry)
        w = q[y0:y + ry + 1, x0:x + rx + 1]
        w = np.clip(w - .55 * float(np.percentile(w, 85)), 0, None)
        s = float(w.sum())
        if s > 1e-3:
            yy, xx = np.mgrid[0:w.shape[0], 0:w.shape[1]]
            cx, cy = x0 + float((w * xx).sum()) / s, y0 + float((w * yy).sum()) / s
        else:
            cx, cy = x, y
        ud.append((round(v, 3), X0 + (cx + .5) * K - .5, Y0 + (cy + .5) * K - .5))
        cv.ellipse(m, (x, y), (int(a / K * 1.5), int(b / K * 1.5)), 0, 0, 360, -1., -1)
    return ud
