"""Match each target to its own edge template and compare with the empty slot."""
import cv2 as cv
import numpy as np

from .facade import K
from .kantfind import Kant, felt, lig, _top, synlig

LYS = (-20, -18, 20, 40)            # udsnit om ansigtet: venstre, top, hoejre, bund
STOR = (-26, -24, 26, 52)
NAVN = dict(T0="naer", T5="panser", T15="panser")
MARG = 10
# Face centres in the reference view between bay markers 3 and 4.
STED = dict(T0=(708.3, 308.5), T1=(676., 298.5), T2=(564., 293.), T4=(609.3, 296.), T5=(563., 293.7), T6=(347.5, 258.7),
            T8=(443.7, 294.5), T11=(633., 167.3), T13=(694.5, 176.5), T15=(693., 296.3))
# a = lighed med skiven, b = lighed med den tomme plads. Staaende: a .70-.90 i dagslys, ned til .45 i moerke
NY = dict(T0=.48, T1=.60, T2=.50, T4=.56, T5=.42, T6=.45, T8=.48, T11=.42, T13=.45, T15=.42)          # mindste a for en ny skive
FORAN = dict(T1=-.06, T2=-.12, T4=-.15, T11=-.05, T13=-.06)                                             # og a > b + dette
# Er den allerede set, regnes pladsen foerst for tom, naar b - a er stoerre end dette (skudt: hoejst .15-.25, tom: mindst .23-.39)
TOM = dict(T0=.19, T1=.20, T2=.27, T4=.30, T5=.15, T6=.27, T8=.15, T11=.10, T13=.15, T15=.09)
# bevaegelige skiver: ny, under forfoelgelse
BANE = {3: (.64, .42), 7: (.56, .42), 10: (.55, .42), 12: (.55, .44), 14: (.56, .46), 16: (.68, .50)}


class KantPladser:
    def __init__(self, M, z):
        self.M = M
        self.pl, self.tom = {}, {}
        for k in z:
            a = k.split("_")
            s = Kant(*z[k])
            if a[0] == "pl":
                self.pl[a[1]] = s
            elif a[0] == "tom":
                self.tom.setdefault(a[1], []).append(s)
            elif a[0][0] == "b":
                self.pl[int(a[0][1:])] = s
        self.maske = {nr: self.tom[nr][0].m for nr in self.tom}

    def udsnit(self, f, v, x, y, boks, marg=0):
        a, b, c, d = boks
        w, h = c - a + 2 * marg, d - b + 2 * marg
        H = self.M.H(v) @ np.array([[1, 0, x + a - marg], [0, 1, y + b - marg], [0, 0, 1.]])
        return cv.warpPerspective(f, H, (w, h), flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE)

    @staticmethod
    def boks(nr):
        return STOR if nr in NAVN else LYS

    def ses(self, v, x, y):
        return synlig(*self.M.skaerm((x, y), v))

    @staticmethod
    def vent(nr, v):
        """Hvor ansigtet ventes set fra vinklen v (nr. 0 staar taet paa, saa den flytter sig i forhold til facaden)"""
        x, y = STED[nr]
        return (x + .037 * min(0., v[0] * K - 40), y) if nr == "T0" else (x, y)

    def husk(self, f, v, nr):
        """Gem pladsen, som den ser ud tom i denne runde"""
        x, y = self.vent(nr, v)
        if not self.ses(v, x, y):
            return False
        p, q = felt(self.udsnit(f, v, x, y, self.boks(nr)))
        self.tom[nr].append(Kant(p, q, self.maske[nr]))
        return True

    def se(self, f, v, nr, x=None, y=None):
        """-> (lighed med skiven, lighed med tom plads, ansigtets x, y); None, hvis pladsen ikke kan ses. f uden sigteprik."""
        if x is None:
            x, y = self.vent(nr, v)
        if not self.ses(v, x, y):
            return None
        F = felt(self.udsnit(f, v, x, y, self.boks(nr), MARG))
        F2 = F[0] ** 2 + F[1] ** 2
        r = lig(F, F2, self.pl[nr])
        _, a, _, p = cv.minMaxLoc(r)
        q = _top(r, p)
        b = max(float(lig(F, F2, t).max()) for t in self.tom[nr])
        return float(a), b, x + q[0] - MARG, y + q[1] - MARG

    def staar(self, f, v, nr, hul=False):
        """-> (staar den der?, x, y, a, b) eller None, hvis pladsen ikke kan ses. hul = der er allerede skudt stykker af den"""
        r = self.se(f, v, nr)
        if r is None:
            return None
        a, b, x, y = r
        if hul:
            ja = b - a < TOM[nr]
        else:
            x0, y0 = self.vent(nr, v)
            ja = abs(x - x0) < 8. and abs(y - y0) < 7. and a > NY[nr] and a > b + FORAN.get(nr, 0.)
        return ja, x, y, a, b

    def bane(self, f, v, x0, y0, x1, y1, marg=(9, 7), nr=3, fri=()):
        """Bedste figur paa bane nr langs linjen fra (x0, y0) til (x1, y1) i hjem-punkter; fri = steder, der ikke taeller. -> (lighed, x, y)"""
        if x1 < x0:
            x0, y0, x1, y1 = x1, y1, x0, y0
        bk = LYS
        w, h = int(np.ceil(x1 - x0)) + bk[2] - bk[0] + 2 * marg[0], bk[3] - bk[1] + 2 * marg[1]
        k = (y1 - y0) / (x1 - x0) if x1 - x0 > 1 else 0.      # banen rettes op, saa den ligger vandret i udsnittet
        ox, oy = x0 + bk[0] - marg[0], y0 + bk[1] - marg[1]
        S = np.array([[1, 0, ox], [k, 1, oy + k * (ox - x0)], [0, 0, 1.]])
        F = felt(cv.warpPerspective(f, self.M.H(v) @ S, (w, h), flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE))
        r = lig(F, F[0] ** 2 + F[1] ** 2, self.pl[nr])
        for a, b in fri:                                      # r[j, i] er en figur med ansigtet i (x0 + i - marg, banens y + j - marg)
            i, j = a - x0 + marg[0], b - y0 - k * (a - x0) + marg[1]
            r[max(0, int(j - 5)):max(0, int(j + 6)), max(0, int(i - 8)):max(0, int(i + 9))] = -1.
        _, a, _, p = cv.minMaxLoc(r)
        q = _top(r, p)
        x = x0 + q[0] - marg[0]
        return float(a), float(x), float(y0 + k * (x - x0) + q[1] - marg[1])
