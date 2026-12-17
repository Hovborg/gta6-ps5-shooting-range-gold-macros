"""Papskiver i riflens kikkert, skudt i fast raekkefoelge efter en skabelon.

Skabelonen T giver hver skives hoved (eller krop) i billedpunkter i en faelles ramme: {nr: (x, y, slags, afstand hoved-krop)}.
Sigtets plads A i rammen kendes, naar én midte er genfundet, og rettes ved hver maaling. Nogle skiver staar skjult bag en
naer skive og ses foerst, naar den er vaeltet; saa ventes der paa stedet.
"""
import math

import cv2 as cv
import numpy as np

from .c01 import aaben
from .gl import P, now
from .sigte import KIKKERT, SET, Sigte
from . import smaa
from .smaa import KERNER

# Saa meget skal et udslag forstaerkes efter 0, 1, 2 ... skud i samme kikkert. Maalt paa 60 bevaegelser: lige
# efter aabningen flytter sigtet sig kun 0,42-0,65 af det sendte, naar det staar paa papfigurerne, efter tre skud 0,85-1,05.
# (Den allerfoerste skive paa 04 ned til 0,28.)
STYRKE = (2., 1.75, 1.2, 1.)
# I Focus flytter sigtet sig .59-.69 af det sendte, uanset antal skud (13 bevaegelser). Ved skive 3 paa 04 kun
# .35-.53, fordi der staar to skiver i sigtet. Focus varer ca. 6,4 s.
FOKUS, FOKUS_NR, FOKUS_TID = 1.56, {3: 2.1}, 6.3


def vindue(f, slags, cx, cy, r, graense=.13):
    """Roede midter i et kvadrat omkring (cx, cy) i billedet -> [(x, y, styrke)]. Samme kerne som smaa.find, men 2-4 ms."""
    k, a, b = KERNER[slags]
    u = k.shape[0] // 2 + 2
    x0, y0, x1, y1 = (int(v) for v in (max(0, cx - r - u), max(0, cy - r - u), min(1280, cx + r + u), min(720, cy + r + u)))
    if x1 - x0 < 2 * u or y1 - y0 < 2 * u:
        return []
    g = cv.GaussianBlur(f[y0:y1, x0:x1], (3, 3), 0).astype(np.float32)
    bl, gr, ro = cv.split(g)
    q = (ro - cv.max(bl, gr)) / (ro + 10.)
    q[(gr - bl) > .38 * (ro - bl) + 2] = 0
    q = np.clip(q, 0, .62)
    lys = g.min(2)
    m = cv.filter2D(q, cv.CV_32F, k, borderType=cv.BORDER_REPLICATE)
    ud = []
    for _ in range(8):
        _, v, _, (x, y) = cv.minMaxLoc(m)
        if v < graense:
            break
        cv.ellipse(m, (x, y), (int(a * 2), int(b * 1.6)), 0, 0, 360, -1., -1)
        dx = int(a * 2.4) + (2 if slags != "l" else -1)
        V = [lys[max(0, y - 4):y + 5, max(0, x + s * dx - 3):max(1, x + s * dx + 4)] for s in (-1, 1)]
        if min(p.size for p in V) == 0:
            continue
        papir = min(float(np.median(p)) for p in V)
        rx, ry = int(a * 1.4) + 1, int(b * 1.4) + 1
        xa, ya = max(0, x - rx), max(0, y - ry)
        w = q[ya:y + ry + 1, xa:x + rx + 1]
        w = np.clip(w - .5 * float(np.percentile(w, 90)), 0, None)
        t = float(w.sum())
        if t <= 0:
            continue
        yy, xx = np.mgrid[0:w.shape[0], 0:w.shape[1]]
        X, Y = x0 + xa + float((w * xx).sum()) / t, y0 + ya + float((w * yy).sum()) / t
        mx, my = int(X) - x0, int(Y) - y0
        midt = float(np.median(lys[max(0, my - 2):my + 3, max(0, mx - 2):mx + 3]))
        if papir > 1.42 * midt + 10 and math.hypot(X - cx, Y - cy) <= r * 1.2 and not (Y > 668 and abs(X - 640) < 92):
            ud.append((X, Y, v))
    return ud


def uden_kryds(c, D):
    """Spillets roede traefferkryds staar midt i sigtet indtil ca. .5 s efter et skud og ligner en roed midte. Behold kun en
    midte dér, hvis den anden af hoved og krop (afstand i D) ogsaa ses. Ogsaa pletter i kanten af kikkerten fjernes."""
    return [p for p in c if abs(p[0] - 640) < 345 and (math.hypot(p[0] - 640, p[1] - 360) > 10 or any(
        abs(z[0] - p[0]) < 9 and abs(abs(z[1] - p[1]) - d) < 9 for z in c for d in D))]


class KikPost:
    def __init__(self, s, navn, T, orden, mer=None, naer=60., foerst=25., laer=False, graense=30., hel=False):
        """mer: {nr: billedpunkter}, der laegges til den foerste vandrette bevaegelse hen til skiven, fordi spillet bremser
        sigtet, naar det koerer hen over de andre skiver. naer: en rettelse paa hoejst saa mange punkter er den sidste foer
        skuddet (foerst: ved den foerste skive). laer: tilpas rettelserne efter, hvor langt den forrige flyttede sigtet."""
        self.s, self.navn, self.T, self.orden, self.naer = s, navn, dict(T), list(orden), naer
        self.foerst, self.laer, self.graense = min(foerst, naer), laer, graense
        self.svag = (.06, 16) if hel else (.12, 10)     # graense for og antal af roede midter i hele billedet
        self.hel = hel          # find sigtet ud fra alle midter i billedet (faa skiver), ikke kun dem taet paa skiven
        self.mer = mer or {}
        self.staar = set(T)
        self.A = None           # sigtets plads i skabelonens ramme
        self.g = None
        self.skudt = {}
        self.egen = {}          # skivens egen midte i forhold til moensteret, sidst den blev set
        self.sidste = None

    def find(self, c, A, r, delvis=False):
        """Sigtets plads ud fra alle fundne midter c [(x, y)] -> (fejl, plads) eller None. Hver fundet midte skal forklares af
        et hoved eller en krop i skabelonen. Er der flere muligheder, vaelges den, hvor flest ventede midter ogsaa ses (dem
        bag sigtekorsets streger regnes ikke med), og som ligger taettest paa A. delvis: nogle skiver kan vaere vaeltet."""
        M = [(q[0], q[1] + d) for q in self.T.values() for d in (0., q[3])]
        bedst = None
        for x, y in c:
            for mx, my in M:
                B = (mx - x + 640, my - y + 360)
                if math.dist(B, A) > r:
                    continue
                V = [(p[0] - B[0] + 640, p[1] - B[1] + 360) for p in M]
                e = [min([40.] + [math.dist(z, v) for v in V]) for z in c]
                v = sum(e) / len(e) + .05 * math.dist(B, A)
                e = [min([40.] + [math.dist(v, z) for z in c]) for v in V
                     if math.hypot(v[0] - 640, v[1] - 360) < 350 and abs(v[0] - 640) > 12 and abs(v[1] - 360) > 8]
                if e and not delvis:
                    v += .3 * sum(e) / len(e)
                if bedst is None or v < bedst[0]:
                    bedst = v, B
        return bedst

    def aabn(self, A, timeout=1.6, r=150., delvis=False):
        """Vent, til kikkerten er aaben, og find skabelonen ud fra den ventede plads A. -> bool"""
        s = self.s
        s.ned("l2")
        slut, foer = now() + timeout, None
        while now() < slut:
            f = s.billede()
            if not aaben(f):
                foer = None
                continue
            c = []
            for a in {q[2] for q in self.T.values()}:
                c += [(x, y) for _, x, y in smaa.find(f, a, *self.svag) if abs(x - 640) < 345 and all(math.hypot(x - z[0], y - z[1]) > 8 for z in c)]
            bedst = self.find(c, A, r, delvis)
            if bedst and foer and math.dist(bedst[1], foer[1]) < 4. and bedst[0] < self.graense:
                self.A = bedst[1]
                self.g = Sigte(s, KIKKERT)
                s.log("kikkert", self.navn, "sigtet i", [round(v) for v in self.A], "fejl", round(bedst[0], 1), "ventet",
                      [round(v) for v in A], "midter", [[round(x - 640), round(y - 360)] for x, y in c])
                return True
            foer = bedst
        return False

    def flyt(self, ex, ey, mer=0., styrke=1.):
        g = self.g
        n = g.flyt((ex + mer) * styrke, ey * styrke)
        self.A = self.A[0] + ex, self.A[1] + ey
        return n

    def se_hel(self, nr, fra, timeout, vejen=0.):
        """Som se, men ud fra hele moensteret. Sigter mod det af hoved og krop, der er naermest."""
        s, g = self.s, self.g
        slut = max(now(), fra) + timeout
        while True:
            f = s.billede(fra)
            rx, ry = g.rekyl(s.t)
            c = [(x, y) for _, x, y in smaa.find(f, self.T[nr][2], *self.svag)]
            if s.t < g.skudtid + .6:
                c = uden_kryds(c, [m[3] for m in self.T.values()])
            c = [(x - rx, y - ry) for x, y in c]
            b = self.find(c, self.A, max(180., .6 * vejen), True)
            if b and b[0] < 25:
                self.A = b[1]
                q, ud = self.T[nr], []
                for d in (0., q[3]):
                    v = q[0] - self.A[0], q[1] + d - self.A[1]
                    z = min(c, key=lambda p: math.dist(p, (v[0] + 640, v[1] + 360)))
                    z = z[0] - 640, z[1] - 360
                    # Afstanden mellem skiverne aendrer sig lidt med sigtet: skivens egen midte kan ligge 22 punkter fra moensteret
                    if abs(z[0] - v[0]) < 35 and abs(z[1] - v[1]) < 20:
                        ud.append((math.hypot(z[0], 2.5 * z[1]), z, d))
                        self.egen[nr] = z[0] - v[0], z[1] - v[1]
                if not self.hel and ud:         # hovedet er maalet her; ses kun kroppen, ligger hovedet q[3] over den
                    z, d = min((d, z) for _, z, d in ud)[::-1]
                    self.A = q[0] - z[0], q[1] + d - z[1]
                    return z[0], z[1] - d
                M = [(m[0] - self.A[0] + 640, m[1] + d - self.A[1] + 360) for m in self.T.values() for d in (0., m[3])]
                kendt = sum(min(math.dist(p, m) for m in M) < 10 for p in c)
                v = min(((q[0] - self.A[0], q[1] + d - self.A[1]) for d in (0., q[3])), key=lambda v: math.hypot(v[0], 2.5 * v[1]))
                if ud and (kendt < 2 or min(ud)[0] < 1.5 * math.hypot(v[0], 2.5 * v[1]) + 5):
                    _, z, d = min(ud)
                    self.A = q[0] - z[0], q[1] + d - z[1]
                    return z
                if not self.hel:
                    v = q[0] - self.A[0], q[1] - self.A[1]
                if kendt >= 2 or math.hypot(*v) > 60:
                    v = v[0] + self.egen.get(nr, (0, 0))[0], v[1] + self.egen.get(nr, (0, 0))[1]
                    return v        # skiven er skjult af sigtekorset eller uden for kikkerten: sigt efter moensteret
            if s.t > slut:
                return None
            fra = 0.

    def se(self, nr, fra, r, timeout, vej=(1., 0.)):
        """Vent paa skivens midte taet paa det ventede sted. -> (dx, dy) fra sigtet eller None.
        vej: retningen, sigtet lige er flyttet. Fejlen ligger mest langs den; paa tvaers taeller afstanden dobbelt. Ellers kan
        pilen over hovedet ligne en roed midte, naar der staar hvid roeg bag den."""
        s, g = self.s, self.g
        slut = max(now(), fra) + timeout
        while True:
            f = s.billede(fra)
            rx, ry = g.rekyl(s.t)
            q = self.T[nr]
            vx, vy = q[0] - self.A[0], q[1] - self.A[1]
            c = []
            for x, y, _ in vindue(f, q[2], 640 + rx + vx, 360 + ry + vy, r):
                if s.t < g.skudtid + .6 and math.hypot(x - 640, y - 360) < 10 and not vindue(f, q[2], x, y + q[3], 14):
                    continue        # spillets roede traefferkryds
                x, y = x - 640 - rx, y - 360 - ry
                a, b = (x - vx) * vej[0] + (y - vy) * vej[1], (y - vy) * vej[0] - (x - vx) * vej[1]
                if math.hypot(a, 2 * b) <= r:
                    c.append((math.hypot(a, 2 * b), x, y))
            if c:
                _, x, y = min(c)
                self.A = q[0] - x, q[1] - y
                return x, y
            if s.t > slut:
                return None
            fra = 0.

    def en(self, nr, vent=.12):
        s, g = self.s, self.g
        q = self.T[nr]
        z = foer = None
        kraft = STYRKE[min(len(self.skudt), len(STYRKE) - 1)]
        styrke = kraft if self.hel else 1. if self.skudt else 1.5
        naer = self.foerst if self.sidste is None else self.naer
        fok = getattr(s, "fok", None) and now() < s.fok + FOKUS_TID
        if fok:                 # uret gaar kun .15 gange: brug hellere en rettelse mere end en bonus mindre
            styrke = kraft = FOKUS_NR.get(nr, FOKUS)
            naer = 22.
        for n in range(7):
            ex, ey = z or min(((q[0] - self.A[0], q[1] + d - self.A[1]) for d in ((0., q[3]) if self.hel else (0.,))),
                              key=lambda v: math.hypot(v[0], 2.5 * v[1]))
            e = math.hypot(ex, ey)
            if z and foer is None and self.laer:
                styrke = kraft
            if self.laer and z and foer and math.hypot(*foer) > 12:
                # hvor stor en del af den forrige rettelse blev til noget?
                kom = 1 - (ex * foer[0] + ey * foer[1]) / (foer[0] ** 2 + foer[1] ** 2)
                styrke = min(2.6 if fok else 3., max(1.2 if fok else .8, styrke / max(.3, kom)))
            s.log("mod", nr, round(ex, 1), round(ey, 1), "midt" if z else "skabelon", round(styrke, 2))
            self.flyt(ex, ey, 0. if z or fok or self.sidste is None else math.copysign(self.mer.get(nr, 0.), ex), styrke)
            foer = z
            if z and e < naer:
                if fok:
                    s.til(g.slut + .16, True)       # sigtet er foerst i ro .16 s efter det sidste udslag
                elif e > 10:
                    s.til(g.slut + .05, True)       # ellers gaar skuddet af, foer det sidste af rettelsen er udfoert
                g.skyd()
                self.skudt[nr] = g.skudtid
                self.sidste = nr
                s.log("skudt", self.navn, nr, round(ex, 1), round(ey, 1))
                return True
            if self.hel:
                z = self.se_hel(nr, g.slut + SET, .6, e)
            else:
                z = self.se(nr, g.slut + SET, (70. + .2 * max(0., e - 250.)) if n == 0 else 45., vent if n == 0 else .10,
                            (ex / e, ey / e) if e > 60 else (1., 0.))
            if z is None and not self.hel:
                z = self.se_hel(nr, 0., .10, e)        # fejlen var stoerre end vinduet: find hele moensteret
                s.log("moenster", nr, z and [round(v) for v in z])
            if z is None:
                s.log("ingen midte", nr)
                if n >= 1:
                    return False
        return False

    def koer(self, vent, efter):
        n = 0
        for nr in self.orden:
            n += bool(self.en(nr, vent.get(nr, .12)))
            if nr in efter:
                efter[nr]()
        self.s.log("slut", self.navn, n, "af", len(self.orden))
        return n
