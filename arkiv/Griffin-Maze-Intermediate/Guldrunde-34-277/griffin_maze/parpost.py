"""Post 05 paa Maze: tre papskiver i kikkerten, hver fundet som et par af hoved og krop (roede midter lodret over hinanden).

Et par kan kun vaere en skive, saa der soeges i hele kikkerten. Hvilken skive det er, afgoeres af sigtets ventede plads, af
afstanden hoved-krop og af de andre par. Et sigte, der er flyttet meget for langt, findes derfor igen med det samme.
"""
import math

from .c01 import aaben
from .gl import now
from .kikpap import KikPost
from .sigte import KIKKERT, SET, Sigte
from . import smaa


def parvis(f, rx=0., ry=0.):
    """-> ([(x, y hoved, afstand hoved-krop)], [(x, y)] alle roede midter), regnet fra sigtet"""
    c = [(x - 640, y - 360) for _, x, y in smaa.find(f, "l", .06, 16)]
    c = [(x - rx, y - ry) for x, y in c if math.hypot(x, y) < 345 and not (abs(x) < 12 and y < -285)]
    return [((a[0] + b[0]) / 2, a[1], b[1] - a[1]) for a in c for b in c if abs(a[0] - b[0]) < 8 and 50 < b[1] - a[1] < 92], c


def match(P, T, A, skudt=()):
    """Sigtets plads i skabelonen ud fra parrene. -> (fejl, plads, nr, par) eller None"""
    bedst = None
    for p in P:
        for k, q in T.items():
            B = q[0] - p[0], q[1] - p[1]
            v = .15 * math.dist(B, A) + 2. * max(0., abs(q[3] - p[2]) - 4.) + (25. if k in skudt else 0.)
            for z in P:
                if z is not p:
                    v += min(40., .5 * min(math.dist((m[0] - B[0], m[1] - B[1]), z[:2]) for m in T.values()))
            if bedst is None or v < bedst[0]:
                bedst = v, B, k, p
    return bedst


class ParPost(KikPost):
    def __init__(self, s, navn, T, orden):
        super().__init__(s, navn, T, orden)
        self.valg = {}              # 0 hoved, 1 krop: skift ikke undervejs

    def maal(self, P, c, nr):
        """Skivens midte fra sigtet, naar self.A er sat. -> (x, y, maalt)"""
        q = self.T[nr]
        v = q[0] - self.A[0], q[1] - self.A[1]
        n = [p for p in P if math.dist(p[:2], v) < 50]
        if n:
            x, y, d = min(n, key=lambda p: math.dist(p[:2], v))
            if nr not in self.valg:
                self.valg[nr] = min((0, 1), key=lambda i: math.hypot(x, 2.5 * (y + i * d)))
            return x, y + self.valg[nr] * d, True
        i = self.valg.setdefault(nr, min((0, 1), key=lambda i: math.hypot(v[0], 2.5 * (v[1] + i * q[3]))))
        v = v[0], v[1] + i * q[3]
        n = [z for z in c if math.dist(z, v) < 32 and (self.s.t > (self.g.skudtid if self.skudt else -9.) + .6 or math.hypot(*z) > 10)]
        if n:
            return *min(n, key=lambda z: math.dist(z, v)), True
        return *v, False

    def aabn(self, A, timeout=3.4):
        s = self.s
        s.ned("l2")
        slut, foer = now() + timeout, None
        while now() < slut:
            f = s.billede()
            if not aaben(f):
                foer = None
                continue
            P, c = parvis(f)
            b = match(P, self.T, A)
            if b and b[0] < 70. and foer and math.dist(b[1], foer[1]) < 8.:
                self.A, self.g = b[1], Sigte(s, KIKKERT)
                self.P, self.c = P, c
                s.log("kikkert", self.navn, "sigtet i", [round(v) for v in self.A], "fejl", round(b[0], 1), "ventet",
                      [round(v) for v in A], "par", [[round(v) for v in p] for p in P])
                return True
            foer = b
        return False

    def se_par(self, nr, fra, timeout):
        s, g = self.s, self.g
        slut, sidst = max(now(), fra) + timeout, None
        while True:
            f = s.billede(fra)
            P, c = parvis(f, *g.rekyl(s.t))
            b = match(P, self.T, self.A, self.skudt)
            if b and b[0] < 70.:
                self.A = b[1]
                sidst = self.maal(P, c, nr)
                if sidst[2] or math.hypot(*sidst[:2]) > 250:       # maalt, eller uden for kikkerten: saa flyttes efter skabelonen
                    return sidst
            elif not P:
                z = self.maal(P, c, nr)
                if z[2]:
                    i = self.valg[nr]
                    self.A = self.T[nr][0] - z[0], self.T[nr][1] + i * self.T[nr][3] - z[1]
                    return z
            if s.t > slut:
                return sidst
            fra = 0.

    def en(self, nr, vent=.35):
        s, g = self.s, self.g
        styrke, foer = 1.3 if self.skudt else 1.8, None
        z = self.maal(self.P, self.c, nr) if not self.skudt else self.maal([], [], nr)
        for n in range(9):
            ex, ey, maalt = z
            if maalt and foer and math.hypot(*foer) > 25:
                kom = 1 - (ex * foer[0] + ey * foer[1]) / (foer[0] ** 2 + foer[1] ** 2)
                styrke = min(2.2, max(.8, styrke / max(.4, kom)))
            s.log("mod", nr, round(ex, 1), round(ey, 1), "maalt" if maalt else "skabelon", round(styrke, 2), "hk"[self.valg[nr]])
            if math.hypot(ex, ey) > 1.5:
                self.flyt(ex, ey, 0., styrke)
            if maalt and abs(ex) < 9 and abs(ey) < 13:
                if math.hypot(ex, ey) > 4:
                    s.til(g.slut + .08, True)
                g.skyd()
                self.skudt[nr] = g.skudtid
                s.log("skudt", self.navn, nr, round(ex, 1), round(ey, 1))
                return True
            foer = (ex, ey) if maalt else None
            z = self.se_par(nr, g.slut + SET, vent)
            if z is None:
                s.log("ingen midte", nr)
                return False
        return False

    def raekke(self):
        """Fra den naermeste ende mod den anden: saa ses den naeste skive altid i kikkerten."""
        self.orden.sort(key=lambda n: self.T[n][0])
        if abs(self.T[self.orden[-1]][0] - self.A[0]) < abs(self.T[self.orden[0]][0] - self.A[0]):
            self.orden.reverse()
