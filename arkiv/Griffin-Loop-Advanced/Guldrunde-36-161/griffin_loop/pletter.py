"""Maal set med almindeligt sigte (pistol og haglgevaer): roed pil over hver skive og den roede midte under pilen."""
import cv2 as cv
import numpy as np

from .kontrol import crop_reference


def _roedt(g):
    b, gr, r = cv.split(g.astype(np.float32))
    return np.clip((r - cv.max(b, gr)) / (r + 30.), 0, 1)


def pil(f, x, y):
    """Hvor godt ligner det en maalpil? Aegte pile giver mindst .83, pistol, saekke og tekst hoejst .80."""
    x, y = int(round(x)), int(round(y))
    g = f[y - 13:y + 14, x - 17:x + 18]
    if g.shape[:2] != (27, 35):
        return 0.
    return float(cv.matchTemplate(_roedt(g), PIL, cv.TM_CCOEFF_NORMED).max())


PIL = _roedt(crop_reference("advanced-arrow.png", 29, 21))
if PIL.max() < .4 or PIL.std() < .06:
    raise ValueError("Check the red arrow in advanced-arrow.png")
H, B = PIL.shape
Y1 = 470


def pile(f):
    """Alle maalpile -> [(x, y, styrke)]. Pilen er en del af skaermvisningen og har samme farve dag og nat."""
    g = f[:Y1]
    b, gr, r = cv.split(g)
    d = cv.subtract(r, cv.max(b, gr))
    # roedme > .45 og nok lys. 115/256 = .45
    m = cv.compare(d, cv.addWeighted(r, .45, r, 0, 13.5), cv.CMP_GT)
    m &= cv.compare(r, 70, cv.CMP_GT)
    n, _, st, _ = cv.connectedComponentsWithStats(m, connectivity=8)
    ud = []
    for x, y, w, h, a in st[1:]:
        if w < 11 or h < 5 or a < 38:
            continue
        # Roede vaegge og store flader gennemsoeges med skabelonen, resten kun omkring sig selv
        x0, x1, y0, y1 = max(0, x - 9), min(1280, x + w + 9), max(0, y - 9), min(Y1, y + h + 9)
        if x1 - x0 < B or y1 - y0 < H:
            continue
        s = cv.matchTemplate(_roedt(g[y0:y1, x0:x1]), PIL, cv.TM_CCOEFF_NORMED)
        for _ in range(4):
            _, v, _, (cx, cy) = cv.minMaxLoc(s)
            if v < .82:
                break
            X, Y = x0 + cx + B / 2 - .5, y0 + cy + H / 2 - .5
            if 14 < Y and all(abs(X - q[0]) > 9 or abs(Y - q[1]) > 9 for q in ud):
                ud.append((X, Y, v, x0 + cx, y0 + cy))
            cv.rectangle(s, (cx - 12, cy - 9), (cx + 12, cy + 9), -1., -1)
            if w * h < 900:
                break
    res = []
    for X, Y, v, x0, y0 in ud:
        # Tyngdepunkt med broekdele af billedpunkter
        q = _roedt(g[y0:y0 + H, x0:x0 + B])
        q = np.where(q > .25, q, 0) * _PILMASKE
        s = float(q.sum())
        if s > 1:
            X, Y = x0 + float((q * _PX).sum()) / s, y0 + float((q * _PY).sum()) / s
        res.append((X, Y, v))
    return sorted(res)


_PY, _PX = np.mgrid[0:H, 0:B].astype(np.float32)
_PILMASKE = cv.dilate((PIL > .25).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)

def _kerne(a, b, ud=1.35, yd=2.1):
    R = int(np.ceil(max(a, b) * yd)) + 1
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.sqrt((x / a) ** 2 + (y / b) ** 2)
    ind = np.clip((1. - d) * min(a, b) + .5, 0, 1)
    ring = ((d > ud) & (d < yd)).astype(np.float64)
    return (ind / ind.sum() - ring / ring.sum()).astype(np.float32)


KERNER = [(_kerne(a, b), a, b) for a, b in ((5, 5), (7, 7), (9.5, 9.5), (4.5, 7.5), (6, 10), (8, 14))]


def roed(g):
    g = g.astype(np.float32)
    b, gr, r = cv.split(g)
    q = (r - cv.max(b, gr)) / (r + 14.)
    q[(gr - b) > .40 * (r - b) + 3] = 0
    return np.clip(q, 0, .7)


_V = [(np.cos(v), np.sin(v)) for v in np.arange(8) * np.pi / 4]


def ring(g, cx, cy, a, b):
    """Lyshed i otte retninger lige uden for den roede midte. g er graatoner. -> (laveste, median)"""
    h, w = g.shape
    ud = []
    for c, s in _V:
        n = []
        for r in (1.45, 1.7, 1.95, 2.2, 2.45):
            x, y = int(round(cx + c * a * r)), int(round(cy + s * b * r))
            if 0 <= x < w and 0 <= y < h:
                n.append(int(g[y, x]))
        ud.append(np.mean(n) if n else 0.)
    ud.sort()
    return ud[0], ud[1], (ud[3] + ud[4]) / 2


def midte(f, px, py, x=6, y0=34, y1=178):
    """Roed midte med lys ring under pilen i (px,py). -> (styrke, x, y) eller None."""
    X0, X1 = max(0, int(px) - x - 30), min(1280, int(px) + x + 31)
    Y0, Y1 = max(0, int(py) + y0 - 30), min(720, int(py) + y1 + 31)
    if X1 - X0 < 40 or Y1 - Y0 < 60:
        return None
    g = f[Y0:Y1, X0:X1]
    q = roed(g)
    lys = g[:, :, 1]
    xa, xb = max(0, int(px) - x - X0), int(px) + x + 1 - X0
    ya, yb = max(0, int(py) + y0 - Y0), int(py) + y1 + 1 - Y0
    bedst = None
    for k, a, b in KERNER:
        m = cv.filter2D(q, cv.CV_32F, k, borderType=cv.BORDER_REPLICATE)[ya:yb, xa:xb]
        m = m.copy()
        for _ in range(4):
            _, v, _, (cx, cy) = cv.minMaxLoc(m)
            if v < .07 or bedst and v <= bedst[0]:
                break
            l0, l1, l = ring(lys, cx + xa, cy + ya, a, b)
            # Et maal har lys ring hele vejen rundt. Baandet og roede vaegge har det ikke.
            if l > 34 and l0 > .42 * l and l1 > .55 * l:
                bedst = float(v), cx + xa, cy + ya, a, b
                break
            cv.circle(m, (cx, cy), 5, -1., -1)
    if not bedst:
        return None
    v, cx, cy, a, b = bedst
    rx, ry = int(a * 1.2) + 1, int(b * 1.2) + 1
    x0, y0_ = max(0, cx - rx), max(0, cy - ry)
    w = q[y0_:cy + ry + 1, x0:cx + rx + 1]
    w = np.clip(w - .5 * float(np.percentile(w, 85)), 0, None)
    s = float(w.sum())
    if s > 1e-3:
        yy, xx = np.mgrid[0:w.shape[0], 0:w.shape[1]]
        cx, cy = x0 + float((w * xx).sum()) / s, y0_ + float((w * yy).sum()) / s
    return round(v, 3), X0 + cx, Y0 + cy


def maal(f, y0=34, y1=178):
    """-> [(px, py, styrke, x, y)] for alle pile. Uden synlig midte er styrke 0 og x,y None."""
    ud = []
    for q in pile(f):
        px, py = q[:2]
        m = midte(f, px, py, y0=y0, y1=y1)
        ud.append((px, py, *m) if m else (px, py, 0., None, None))
    return ud

# ---- midte med sigteprikken skaaret fra
_IND = []
for _a, _b in ((4, 6.5), (4.5, 7.5), (5, 5), (5, 9), (6, 10), (7, 7), (8.5, 8.5), (10, 10), (12, 12)):
    _R = int(np.ceil(max(_a, _b) * 2.1)) + 1
    _y, _x = np.mgrid[-_R:_R + 1, -_R:_R + 1]
    _d = np.sqrt((_x / _a) ** 2 + (_y / _b) ** 2)
    _IND.append((np.clip((1. - _d) * min(_a, _b) + .5, 0, 1).astype(np.float32),
                 ((_d > 1.35) & (_d < 2.1)).astype(np.float32), _a, _b))
SIGTE = 640., 360., 5.2     # sigteprikkens midte og radius


def midte_fri(f, px, py, x=8, y0=34, y1=178, slags=None, kryds=False):
    """Som midte, men sigteprikken regnes ikke med, saa en midte lige under sigtet maales rigtigt.

    slags: 'h' (rund midte) eller 'k' (hoej midte). kryds: traeffermaerkets fire streger er maaske synlige endnu.
    -> (styrke, x, y) eller None."""
    X0, X1 = max(0, int(px) - x - 34), min(1280, int(px) + x + 35)
    Y0, Y1 = max(0, int(py) + y0 - 34), min(720, int(py) + y1 + 35)
    if X1 - X0 < 40 or Y1 - Y0 < 60:
        return None
    g = f[Y0:Y1, X0:X1]
    q = roed(g)
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    dx, dy = np.abs(xx - SIGTE[0]), np.abs(yy - SIGTE[1])
    W = np.hypot(dx, dy) > SIGTE[2]
    if kryds:
        W &= (np.abs(dx - dy) > 3.6) | (np.maximum(dx, dy) > 16)
    W = W.astype(np.float32)
    daekket = bool((W == 0).any())
    lys = g[:, :, 1]
    xa, xb = max(0, int(px) - x - X0), int(px) + x + 1 - X0
    ya, yb = max(0, int(py) + y0 - Y0), int(py) + y1 + 1 - Y0
    flt = lambda A, k: cv.filter2D(A, cv.CV_32F, k, borderType=cv.BORDER_REPLICATE)[ya:yb, xa:xb]
    bedst = None
    qW = q * W
    for ind, rin, a, b in _IND:
        if slags == "h" and a != b or slags == "k" and a == b:
            continue
        if daekket:
            m = flt(qW, ind) / np.maximum(flt(W, ind), .25 * ind.sum()) - flt(qW, rin) / np.maximum(flt(W, rin), 1.)
        else:
            m = flt(q, ind) / ind.sum() - flt(q, rin) / rin.sum()
        for _ in range(4):
            _, v, _, (cx, cy) = cv.minMaxLoc(m)
            v *= (a * b) ** .12     # store skiver foretraekkes lidt, saa en lille kerne ikke vinder inde i midten
            if v < .085 or bedst and v <= bedst[0]:
                break
            l0, l1, l = ring(lys, cx + xa, cy + ya, a, b)
            if l > 34 and l0 > .42 * l and l1 > .55 * l:
                bedst = float(v), cx + xa, cy + ya, a, b
                break
            cv.circle(m, (cx, cy), 5, -1., -1)
    if not bedst:
        return None
    v, cx, cy, a, b = bedst
    # Tyngdepunkt. Daekkede billedpunkter faar den vaerdi, den fundne skive giver dem, og der regnes om nogle gange.
    d = lambda cx, cy: np.sqrt(((xx - X0 - cx) / a) ** 2 + ((yy - Y0 - cy) / b) ** 2)
    D = d(cx, cy)
    inde = (D < .8) & (W > 0)
    top = float(np.median(q[inde])) if inde.sum() >= 4 else float(q[D < 1].max())
    for _ in range(4 if daekket else 2):
        D = d(cx, cy)
        Q = np.where(W > 0, np.clip(q - .4 * top, 0, .6 * top), np.where(D < 1, .6 * top, 0.)) * (D < 1.45)
        s = float(Q.sum())
        if s < 1e-3:
            break
        cx, cy = float((Q * (xx - X0)).sum()) / s, float((Q * (yy - Y0)).sum()) / s
    return round(v, 3), X0 + cx, Y0 + cy
