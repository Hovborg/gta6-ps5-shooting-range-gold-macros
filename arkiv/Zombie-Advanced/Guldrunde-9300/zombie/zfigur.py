"""Match moving silhouettes at several depths in backdrop coordinates."""
import cv2 as cv
import numpy as np

from .kantfind import Kant, felt

X0, Y0, B, H = 380, 332, 1000, 196          # udsnittet i hjem-koordinater (hele punkter)
_T = np.array([[1, 0, X0], [0, 1, Y0], [0, 0, 1.]])
# type -> stoerrelser (forhold til skabelonen). Afstandene er fjern .53, ambulance .57, midt .73, naer 1 for C, D, E; A, B, F er klippet i midten
NAER = {"A": (1.33, 1., .75), "B": (1.33, 1., .8, .72), "C": (1., .74, .56, .51), "D": (1., .9, .74, .56, .51), "E": (1., .74, .53),
        "F": (1.33, 1., .73), "G": (1., .64)}
YH = {"G": (440, 495)}                      # hovedets hoejde; ellers
YH_ = (364, 416)
BRYST = {"A": 27, "B": 26, "C": 34, "D": 38, "E": 30, "F": 27, "G": 16}    # fra hoved til bryst ved stoerrelse 1
FACE = {"A": (6., 8.), "B": (6., 7.), "C": (7.5, 10.), "D": (8., 10.), "E": (9., 10.), "F": (6., 7.), "G": (8., 11.)}   # hovedets halve bredde/hoejde
MINDST = .62


class Fund:
    """En figur: type n, stoerrelse s, hovedets midte (x, y) i hjem-koordinater, lighed r"""
    __slots__ = ("n", "s", "x", "y", "r")

    def __init__(self, n, s, x, y, r):
        self.n, self.s, self.x, self.y, self.r = n, s, x, y, r

    def bryst(self):
        return self.x, self.y + BRYST[self.n] * self.s

    def __repr__(self):
        return f"{self.n}{self.s:.2f}({self.x:.0f},{self.y:.0f}){self.r:.2f}"


def _skab(d, f):
    r = f / 3
    b = cv.resize(d["b"], None, fx=r, fy=r, interpolation=cv.INTER_AREA)
    m = cv.resize(d["m"], (b.shape[1], b.shape[0]), interpolation=cv.INTER_AREA) > 128
    b = cv.copyMakeBorder(b, 4, 4, 4, 4, cv.BORDER_REPLICATE)
    m = np.pad(m, 4).astype(np.uint8)
    p, q = felt(b)
    k = Kant(p, q, cv.erode(m, np.ones((3, 3), np.uint8)))
    if not np.isfinite(k.tt) or k.tt < 1e-5:
        raise ValueError("No edges inside the target mask")
    ys, xs = np.nonzero(k.m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1      # kun det, der taeller
    k.p, k.q, k.m = k.p[y0:y1, x0:x1].copy(), k.q[y0:y1, x0:x1].copy(), k.m[y0:y1, x0:x1].copy()
    k.shape = k.m.shape
    return k, (d["hoved"][0] * r + 4 - x0, d["hoved"][1] * r + 4 - y0)


_fri = np.zeros((720, 1280), np.uint8)          # det, der kan ses paa skaermen: uden Lucia, minikort og tal
_fri[0:690] = 255
for _a, _b, _c, _d in ((60, 225, 500, 720), (1080, 440, 1280, 720), (1170, 0, 1280, 80), (0, 0, 210, 40), (0, 540, 320, 720)):
    _fri[_b:_d, _a:_c] = 0


def udfold(f, v, M):
    """-> (kantfelt p, q, gyldighed) i udsnittet"""
    A = M.H(v) @ _T
    g = cv.warpPerspective(f, A, (B, H), flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE)
    m = cv.warpPerspective(_fri, A, (B, H), flags=cv.INTER_NEAREST | cv.WARP_INVERSE_MAP)
    p, q = felt(g)
    return p, q, (m > 0).astype(np.float32)


def _en(a):
    (n, f), template, p, q, n2, I, xr, mindst = a
    k, (hx, hy) = template
    h, b = k.shape
    ya, yb = YH.get(n, YH_)
    y0, y1 = max(0, int(ya - Y0 - hy)), min(H, int(yb - Y0 - hy) + h)
    x0, x1 = max(0, int(xr[0] - X0 - hx)), min(B, int(xr[1] - X0 - hx) + b)
    if y1 - y0 < h or x1 - x0 < b:
        return []
    c = cv.TM_CCORR
    r = cv.matchTemplate(p[y0:y1, x0:x1], k.p, c) + cv.matchTemplate(q[y0:y1, x0:x1], k.q, c)
    r /= np.sqrt(np.maximum(cv.matchTemplate(n2[y0:y1, x0:x1], k.m, c), 1e-3) * k.tt)
    ud = []
    for _ in range(6):
        _, w, _, t = cv.minMaxLoc(r)
        if w < (mindst if n != "E" else mindst - .06):
            break
        x, y = t
        dx = dy = 0.
        if 0 < x < r.shape[1] - 1:
            a_, b_, c_ = r[y, x - 1], w, r[y, x + 1]
            dx = .5 * float((a_ - c_) / (a_ - 2 * b_ + c_ - 1e-9)) if min(a_, c_) > -.9 else 0.
        if 0 < y < r.shape[0] - 1:
            a_, b_, c_ = r[y - 1, x], w, r[y + 1, x]
            dy = .5 * float((a_ - c_) / (a_ - 2 * b_ + c_ - 1e-9)) if min(a_, c_) > -.9 else 0.
        # andel af skabelonen, der kan ses
        xa, ya_ = x0 + x, y0 + y
        sig = (I[ya_ + h, xa + b] - I[ya_, xa + b] - I[ya_ + h, xa] + I[ya_, xa]) / (h * b)
        if sig > .9:
            ud.append(Fund(n, f, X0 + xa + hx + dx, Y0 + ya_ + hy + dy, float(w)))
        r[max(0, y - 6):y + 7, max(0, x - 6):x + 7] = -1.
    return ud


def find(p, q, m, templates, pool, typer="ABCDEFG", xr=(X0 + 10, X0 + B - 10), mindst=MINDST):
    """Alle figurer i udsnittet, bedste foerst; to fund paa samme hoved bliver til det bedste"""
    n2 = p * p + q * q
    I = cv.integral(m)
    U = [a for L in pool.map(_en, [(k, templates[k], p, q, n2, I, xr, mindst)
                                    for k in templates if k[0] in typer]) for a in L]
    U.sort(key=lambda a: -a.r)
    ud = []
    for a in U:
        if all(abs(a.x - b.x) > 7 + 6 * min(a.s, b.s) or abs(a.y - b.y) > 14 for b in ud):
            ud.append(a)
    return ud
