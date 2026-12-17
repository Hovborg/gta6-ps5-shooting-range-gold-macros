"""Register the live view against the local backdrop using edge directions."""
import numpy as np

from .zbane import K, KROP, VINDUE, braet
import cv2 as cv
from .kantfind import felt

X0, Y0, X1, Y1 = 100, 180, 1640, 480          # kortets udsnit af hjem-billedet
FORM = 2                                       # formindskelse
B, H = (X1 - X0) // FORM, (Y1 - Y0) // FORM

_fri = np.zeros((720, 1280), np.uint8)
_fri[VINDUE[1]:VINDUE[3], VINDUE[0]:VINDUE[2]] = 255
for _a, _b, _c, _d in KROP:
    _fri[_b:_d, _a:_c] = 0
_T = np.array([[FORM, 0, X0 + (FORM - 1) / 2], [0, FORM, Y0 + (FORM - 1) / 2], [0, 0, 1.]])


def fold_ud(f, v, M, kant=7, f2=None):
    """-> (kantfelt p, q i hjem-udsnittet, gyldighed 0/1). f2 = billedet i halv stoerrelse, hvis det findes"""
    A = M.H(v) @ _T
    fl = cv.WARP_INVERSE_MAP
    if f2 is None:
        f2 = cv.resize(f, None, fx=1 / FORM, fy=1 / FORM, interpolation=cv.INTER_AREA)
    S = np.array([[1 / FORM, 0, (1 / FORM - 1) / 2], [0, 1 / FORM, (1 / FORM - 1) / 2], [0, 0, 1.]])
    g = cv.warpPerspective(f2, S @ A, (B, H), flags=cv.INTER_LINEAR | fl, borderMode=cv.BORDER_REPLICATE)
    m = _fri.copy()
    m[:, max(0, int(braet(v)) - 4):] = 0
    m = cv.warpPerspective(m, A, (B, H), flags=cv.INTER_NEAREST | fl)
    p, q = felt(g)
    m = (cv.erode(m, np.ones((kant, kant), np.uint8), borderValue=0) > 0).astype(np.float32)
    return p, q, m


class KantVinkel:
    def __init__(self, z):
        self.p, self.q = z["p"].astype(np.float32), z["q"].astype(np.float32)
        self.w = (z["w"] > 0).astype(np.float32)

    def skub(self, p, q, m, s, skala=FORM):
        """Bedste forskydning af billedet i forhold til kortet inden for +-s -> (lighed, dx, dy, synlig andel)"""
        ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
        if len(ys) < 12 or len(xs) < 12:
            return 0., 0., 0., 0.
        hh, bb = m.shape
        a0, b0, a1, b1 = max(s, xs[0]), max(s, ys[0]), min(bb - s, xs[-1] + 1), min(hh - s, ys[-1] + 1)      # kun det synlige
        if a1 - a0 < 14 or b1 - b0 < 10:
            return 0., 0., 0., 0.
        mm = m[b0:b1, a0:a1] * self.w[b0:b1, a0:a1]
        a, b = self.p[b0:b1, a0:a1] * mm, self.q[b0:b1, a0:a1] * mm
        p, q = p[b0 - s:b1 + s, a0 - s:a1 + s], q[b0 - s:b1 + s, a0 - s:a1 + s]
        c = cv.TM_CCORR
        r = cv.matchTemplate(p, a, c) + cv.matchTemplate(q, b, c)
        _, w, _, k = cv.minMaxLoc(r)
        dx, dy = float(k[0]), float(k[1])
        if 0 < k[0] < 2 * s and 0 < k[1] < 2 * s:
            t = r[k[1] - 1:k[1] + 2, k[0] - 1:k[0] + 2]
            dx += .5 * float((t[1, 0] - t[1, 2]) / (t[1, 0] - 2 * t[1, 1] + t[1, 2] - 1e-9))
            dy += .5 * float((t[0, 1] - t[2, 1]) / (t[0, 1] - 2 * t[1, 1] + t[2, 1] - 1e-9))
        x, y = k
        n = np.sqrt(float((a * a + b * b).sum()) * float(((p * p + q * q)[y:y + a.shape[0], x:x + a.shape[1]] * mm).sum()) + 1e-6)
        return w / n, (dx - s) * skala, (dy - s) * skala, float(mm.sum() / (bb * hh))

    @staticmethod
    def _flyt(M, v, m, dx, dy, trin=8):
        """Ret vinklen v, naar billedets indhold ligger (dx, dy) forkert i hjem-billedet"""
        ys, xs = np.nonzero(m[::trin, ::trin])
        g = trin * (X1 - X0) / m.shape[1]
        c = M.skaerm((X0 + g * xs.mean(), Y0 + g * ys.mean()), v)      # midten af det synlige paa skaermen
        h = np.array(M.hjem(c, v)) - (dx, dy)
        for _ in range(2):
            h0 = np.array(M.hjem(c, v))
            J = np.array([(np.array(M.hjem(c, [v[0] + 1e-3, v[1]])) - h0) / 1e-3, (np.array(M.hjem(c, [v[0], v[1] + 1e-3])) - h0) / 1e-3]).T
            d = np.linalg.solve(J, h0 - h)
            v = [v[0] - float(d[0]), v[1] - float(d[1])]
        return v

    def bredt(self, f, M, gaet=None, s=34):
        """Find vinklen uden et godt gaet: grov soegning i 1/4 oploesning (+-136 punkter om hvert gaet), og derefter fint."""
        G = [gaet] if gaet is not None else [(a / K, b / K) for a in (-480, -280, -90, 90, 280, 480) for b in (-170, -50, 60, 170, 280)]
        f2 = cv.resize(f, None, fx=1 / FORM, fy=1 / FORM, interpolation=cv.INTER_AREA)
        if not hasattr(self, "lav"):
            n = lambda a: cv.resize(cv.GaussianBlur(a, (0, 0), 1.2), None, fx=.5, fy=.5, interpolation=cv.INTER_AREA)
            self.lav = KantVinkel.__new__(KantVinkel)
            self.lav.p, self.lav.q, self.lav.w = n(self.p), n(self.q), (n(self.w) > .5).astype(np.float32)
        Q = []
        for v in G:
            p, q, m = fold_ud(f, v, M, f2=f2)
            n = lambda a: cv.resize(cv.GaussianBlur(a, (0, 0), 1.2), None, fx=.5, fy=.5, interpolation=cv.INTER_AREA)
            m2 = (cv.resize(m, None, fx=.5, fy=.5, interpolation=cv.INTER_AREA) > .9).astype(np.float32)
            r, dx, dy, andel = self.lav.skub(n(p), n(q), m2, min(s, (m2.shape[0] - 24) // 2), 4)
            if andel > .05:
                Q.append((r, self._flyt(M, v, m, dx, dy)))
        bedst = None, 0
        for r, v in sorted(Q, key=lambda a: -a[0])[:4]:
            w, n = KantVinkel.vinkel(self, f, M, v)
            if w is not None and n > bedst[1]:
                bedst = w, n
        return bedst

    def vinkel(self, f, M, gaet=None, soeg=13, omgange=2, mindst=.30):
        """-> (vinkel, 100 gange ligheden) eller (None, lighed). gaet = ventet vinkel (hoejst ca. 25 punkter forkert)"""
        v = list(gaet if gaet is not None else (0., 0.))
        f2 = cv.resize(f, None, fx=1 / FORM, fy=1 / FORM, interpolation=cv.INTER_AREA)
        for i in range(omgange):
            p, q, m = fold_ud(f, v, M, f2=f2)
            r, dx, dy, andel = self.skub(p, q, m, soeg if i == 0 else 4)
            if r < mindst or andel < .08:
                return None, int(100 * r)
            v = self._flyt(M, v, m, dx, dy)
        return v, int(100 * r)


class Vinkel(KantVinkel):
    """Samme kald som facade.Sift: vinkel(f, M, gaet) -> (vinkel, lighed 0-100) eller (None, lighed).
    Rigtige vinkler ligner kortet med 47-87, forkerte naesten altid under 45. Er ligheden lav, soeges der bredere."""

    def vinkel(self, f, M, gaet=None, sikker=56, nok=46):
        w, r = None, 0
        if gaet is not None:
            w, r = KantVinkel.vinkel(self, f, M, gaet)
            if w is not None and r >= sikker:
                return w, r
            w2, r2 = self.bredt(f, M, gaet)
            if w2 is not None and r2 > r:
                w, r = w2, r2
            if w is not None and r >= nok:
                return w, r
        w2, r2 = self.bredt(f, M)
        if w2 is not None and r2 > r:
            w, r = w2, r2
        return (w, r) if r >= nok - 4 else (None, r)
