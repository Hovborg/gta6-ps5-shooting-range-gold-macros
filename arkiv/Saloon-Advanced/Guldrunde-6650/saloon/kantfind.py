"""Find skiverne paa deres tegning og omrids i stedet for paa farverne, saa skygger og solpletter ikke betyder noget.

Billedet laves om til retninger af kanter (dobbelt vinkel, saa lys mod moerk og moerk mod lys taeller ens), og styrken maales i
forhold til omgivelserne. Skabelonen er gennemsnittet af mange visninger af samme figur.
"""
import numpy as np

import cv2 as cv


def felt(b, s=1.0, c=.05):
    """BGR-udsnit -> (2, h, w): kantretning gange lokal styrke"""
    g = np.log(b.astype(np.float32).max(2) * .5 + b.astype(np.float32).mean(2) * .5 + 12.)
    g = cv.GaussianBlur(g, (0, 0), .9)
    x, y = cv.Sobel(g, cv.CV_32F, 1, 0, ksize=3) / 8, cv.Sobel(g, cv.CV_32F, 0, 1, ksize=3) / 8
    m2 = x * x + y * y
    m = np.sqrt(m2) + 1e-6
    w = np.minimum(m / np.sqrt(cv.GaussianBlur(m2, (0, 0), 7.) + c * c * .1), 2.)
    p, q = w * (x * x - y * y) / (m2 + 1e-9), w * 2 * x * y / (m2 + 1e-9)
    return cv.GaussianBlur(p, (0, 0), s), cv.GaussianBlur(q, (0, 0), s)


class Kant:
    def __init__(self, p, q, m):
        self.m = m.astype(np.float32)
        self.p, self.q = (p * self.m).astype(np.float32), (q * self.m).astype(np.float32)
        self.tt = float((self.p ** 2 + self.q ** 2).sum())
        self.shape = m.shape


def lig(F, F2, k):
    """-> kort over lighed (cosinus) for alle forskydninger. F = felt, F2 = p*p + q*q"""
    c = cv.TM_CCORR
    t = cv.matchTemplate(F[0], k.p, c) + cv.matchTemplate(F[1], k.q, c)
    n = cv.matchTemplate(F2, k.m, c)
    return t / np.sqrt(np.maximum(n, 1e-3) * k.tt)


def rens(f, r=7):
    """Fjern sigteprikken midt i billedet, saa den ikke skjuler ansigtet. Aendrer f."""
    g = f[360 - r - 5:360 + r + 6, 640 - r - 5:640 + r + 6]
    m = np.zeros(g.shape[:2], np.uint8)
    cv.circle(m, (r + 5, r + 5), r, 255, -1)
    g[:] = cv.inpaint(g, m, 3, cv.INPAINT_TELEA)
    return f


def _top(r, p):
    fx, fy = float(p[0]), float(p[1])
    if 0 < p[0] < r.shape[1] - 1 and 0 < p[1] < r.shape[0] - 1:
        c = r[p[1] - 1:p[1] + 2, p[0] - 1:p[0] + 2]
        fx += .5 * float((c[1, 0] - c[1, 2]) / (c[1, 0] - 2 * c[1, 1] + c[1, 2] - 1e-9))
        fy += .5 * float((c[0, 1] - c[2, 1]) / (c[0, 1] - 2 * c[1, 1] + c[2, 1] - 1e-9))
    return fx, fy


def synlig(x, y):
    """Er skaermpunktet frit for Lucia, braettet og tal paa skaermen?"""
    if not (40 < x < 1120 and 75 < y < 560):
        return False
    return not (235 < x < 575 and y > 200)
