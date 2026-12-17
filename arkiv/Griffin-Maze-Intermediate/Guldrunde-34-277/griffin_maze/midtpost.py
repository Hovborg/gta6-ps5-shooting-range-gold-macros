"""En post, hvor hver papskive har roed midte i baade hoved og krop.

Kortet afgoer, hvilken skive der er hvilken. Staar skiven laengere vaek end ca. 165 kortenheder, viser spillet en roed pil
over den i sigtet, og saa maales midterne i forhold til pilen. Er den taettere paa, vises pilen ikke, og saa findes midterne direkte. Hoved og krop giver samme bonus. Derfor vaelges den midte, der
kraever den mindste lodrette bevaegelse; sigtet er 2,5 gange langsommere op og ned end til siden.

Afstanden hoved-krop er hk / (Y + 42) punkter: 13000 ved Maze 01, 10500 ved Maze 02 (mindre papskiver). Pilen sidder 1,92
gange den afstand over kroppens midte.
"""
import copy
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

from . import pletter
from . import skivefind
from .gl import P, now
from .kortpost import KB, U, KortPost, kurs_af, paa_kortet, skaerm
from .sigte import SET, SKUD, Sigte, Vaaben
from .verden import kompas, rem

HK = 13000.
PK = 1.92              # pilens afstand til kroppens midte i forhold til afstanden hoved-krop


def sigter(f):
    """Figuren sigter: den lilla Focus-bjaelke er paa skaermen. Den staar oeverst, naar udholdenheden er fuld, ellers nr. 2."""
    for y in (23, 42):
        g = f[y:y + 14, 46:150].astype(np.int16)
        b, gr, r = g[..., 0], g[..., 1], g[..., 2]
        if np.count_nonzero((b > 150) & (b - gr > 50) & (r - gr > 10) & (r < 200)) > 400:
            return True
    return False


class Ladt(Sigte):
    """Sigte, der venter med foerste skud, til vaabnet er ladt (tidligst). Pistolen skyder igen 2,0 s efter firkant."""
    tidligst = 0.

    def skyd(self, *a, **k):
        if now() < self.tidligst:
            self.s.log("venter paa ladning", round(self.tidligst - now(), 2))
            self.s.til(self.tidligst, True)
        super().skyd(*a, **k)


class Papbremse(Vaaben):
    """Spillet bremser sigtet, saa laenge det staar inde paa papfiguren. Maalt paa 28 udslag i Maze 01-03.

    Feltet er smalt, ca. 0,28 gange afstanden hoved-krop til hver side, og gaar fra hovedets top til papfigurens fod. Jo
    laengere vaek skiven er, desto staerkere bremses der. Er skiven skjult bag en toende, er der ingen bremse.
    felter: (x, y, afstand hoved-krop, 'h' eller 'k'), alt i udslag fra sigtet."""
    UDE = .86

    def virkning(self, x, y, k, felter):
        f = self.UDE
        for X, Y, s, v in felter:
            fc = float(np.interp(s, [24., 43., 60.], [.22, .50, .55]))
            kant = float(np.interp(s, [24., 43.], [1., .3]))
            q = (y - Y) / s - (1. if v == "h" else 0.)          # fra kroppens midte, ned positiv
            r = max(abs(x - X) / (.28 * s), 1 + max(-1.3 - q, q - .9) / .28 if not -1.3 < q < .9 else 0.)
            w = min(1., max(0., (1 + kant / 2 - r) / kant))
            f = min(f, self.UDE + (fc - self.UDE) * w)
        return f


def paa_pap(v):
    v = copy.copy(v)
    v.__class__ = Papbremse
    return v


class MidtPost(KortPost):
    def __init__(self, *a, hk=HK, vindue=45, tidligst=0., taet=.13, kor=(), **k):
        super().__init__(*a, **k)
        self.g = Ladt(self.s, paa_pap(self.g.v))
        self.g.tidligst = tidligst
        self.hk, self.vindue, self.taet = hk, vindue, taet
        self.kor = kor          # (akse, fra, til, faktor): maalte afvigelser fra bremsemodellen paa denne post
        self.nu = None          # skiven, der sigtes paa
        for m in self.m:
            m.mid, m.valg, m.off = (0., 0.), None, {}
            m.sforhold = 1.     # maalt afstand hoved-krop i forhold til den ventede
            m.vp = None         # den haeldning af sigtet, hvor pilen staar i sigtet

    # ---- maaling
    def se(self, f, t):
        g = self.g
        hk = kompas(f)
        if hk is None:
            return False
        n = self.prikker(f, t, hk)
        if self.h is not None and abs(rem(self.h - hk)) < 14:
            hk = self.h         # kortet halter efter hurtige sving
        for m in self.m:
            m.uset = 0 if m.prik >= t - .001 or not n or not paa_kortet(m.r, hk) else m.uset + 1
            if m.staar and m.uset >= 3 and m.skudt is None:
                m.staar = False
                self.s.log("vaek paa kortet", self.navn, m.nr)
            if m.staar and m.prik < t - .001 and m.skudt and t > m.skudt + SKUD + .09:
                m.staar = False
                self.s.log("ramt", self.navn, m.nr, round(t - m.skudt, 3))
            elif not m.staar and m.prik >= t - .001 and t > (m.skudt or 0) + .45:
                m.staar = True
            if m.staar and m.skudt and m.prik >= t - .001 and t > m.skudt + SKUD + .16:
                self.s.log("stadig der", m.nr, round(t - m.skudt, 3))
                m.skudt = None
        rx, ry = g.rekyl(t)
        self.pile = []
        S = [m for m in self.m if m.staar and not m.skudt]
        if not S:
            self.h = hk
            return True
        XY = [skaerm(m.r, hk) for m in S]
        pile = pletter.pile(f)
        anker, c = {}, 0.
        if pile:
            # Hvilken pil hoerer til hvilken skive? Alle kan vaere forskudt lige meget (kompasset afrundes)
            D = np.array([o[0] - 640 - rx for o in pile])[:, None] - np.array([q[0] for q in XY])[None]
            # Staar to skiver i samme retning, skilles de paa hoejden, hvor pilen sidst blev set
            V = np.zeros(D.shape)
            for j, m in enumerate(S):
                if m.vp is not None:
                    V[:, j] = [min(45., .5 * abs(o[1] - 360 - ry - (m.vp - self.v) / m.k)) for o in pile]
            bedst = None
            for d in {round(float(v), 1) for v in D.ravel() if abs(v) < 75} | {0.}:
                E = np.minimum(np.abs(D - d), 90.)
                i, j = linear_sum_assignment(E + V)
                v = float((E + V)[i, j].sum()) + .35 * abs(d) * len(i) ** .5
                if bedst is None or v < bedst[0]:
                    bedst = v, {int(b): pile[int(a)] for a, b in zip(i, j) if E[a, b] < 42}, d
            _, anker, c = bedst
            for a in anker:     # foerste gang: den fjerneste af to i samme retning har den hoejeste pil
                for b in anker:
                    if (a < b and S[a].vp is None and S[b].vp is None and abs(XY[a][0] - XY[b][0]) < 45
                            and abs(XY[a][1] - XY[b][1]) > 15 and (XY[a][1] > XY[b][1]) == (anker[a][1] > anker[b][1])):
                        anker[a], anker[b] = anker[b], anker[a]
        kryds = t < g.skudtid + .56
        raekke = sorted(range(len(S)), key=lambda i: (S[i] is not self.nu, abs(XY[i][0])))
        fund, maalt = [], 0
        for i in raekke:
            m, (X, Y) = S[i], XY[i]
            if abs(X) > 600 or Y < 15:
                continue
            s = self.hk / (Y + KB) * m.sforhold
            o = anker.get(i)
            if o:
                ax, ay = o[0] - 640 - rx, o[1] - 360 - ry
                r = None
                if maalt < 4 and abs(ax) < 430:
                    maalt += 1
                    y = o[1] + PK * s
                    r = skivefind.find(f, o[0], s, y - .14 * s - 3, y + .14 * s + 3, 5, kryds, .07, pile=pile, enkelt=.07)
                ny = {}
                for a, w in (("k", PK * s), ("h", (PK - 1) * s)):
                    z = r and r[a]
                    u = m.off.get(a)
                    if z:
                        dx, dy = z[0] - o[0], z[1] - o[1]
                        e = max(abs(z[0] - 640), abs(z[1] - 360))
                        v = .35 if e < (20 if kryds else 10) else 1. if e < 160 else .5
                        if u is None or u[2] < .5 and v == 1. or math.hypot(dx - u[0], dy - u[1]) > 8:
                            u = dx, dy, v
                        else:
                            q = v / (v + u[2])
                            u = u[0] + q * (dx - u[0]), u[1] + q * (dy - u[1]), min(1.5, u[2] + v)
                        m.off[a] = u
                    ny[a] = (u[0], u[1], u[2]) if u else (0., w, 0.)
                fund.append((m, (ax, ay), ny, None, 0.))
            elif Y < 215 and maalt < 5:
                maalt += 1
                y0, y1 = 20., 540.
                if m.vh is not None:
                    y = 360 + ry + (m.vh - self.v) / m.k + (s if m.valg == "h" else 0.)
                    y0, y1 = y - 45, y + 45
                for y0, y1 in ((y0, y1), (20., 540.)):
                    r = skivefind.find(f, 640 + rx + X + c, s, y0, y1, self.vindue, kryds, pile=pile)
                    if r or m is not self.nu or y0 == 20.:
                        break
                if r:
                    z = r["k"] or r["h"]
                    fund.append((m, None, {a: (r[a][0] - 640 - rx, r[a][1] - 360 - ry, 1.) for a in "kh" if r[a]}, r, z[0] - 640 - rx - X))
        # To pladser maa ikke pege paa samme papskive: behold den, der passer bedst med den faelles forskydning
        fri = [q for q in fund if q[3]]
        if len(fri) > 1:
            d = float(np.median([q[4] for q in fri]))
            fri.sort(key=lambda q: abs(q[4] - d) - 40 * q[3]["v"])
            ok = []
            for q in fri:
                a = (q[3]["k"] or q[3]["h"])[:2]
                if all(math.dist(a, (p[3]["k"] or p[3]["h"])[:2]) > 14 for p in ok):
                    ok.append(q)
            fund = [q for q in fund if not q[3]] + ok
        H = []
        for m, pil, off, r, _ in fund:
            hk_s = self.hk / (skaerm(m.r, hk)[1] + KB)
            if r and r["k"] and r["h"]:
                m.sforhold = min(1.4, max(.7, r["s"] / hk_s))
            p = pil or (0., 0.)
            if m.valg not in off or m is not self.nu:
                m.valg = min(off, key=lambda a: math.hypot((p[0] + off[a][0]) * .3, 2.5 * (p[1] + off[a][1])))
            z = off[m.valg]
            if pil:
                m.pil, m.mid, m.kval = pil, z[:2], z[2]
                m.vp = self.v + pil[1] * m.k
            else:
                m.pil, m.mid, m.kval = z[:2], (0., 0.), 1.
            m.mv = 1. if m.kval else 0.
            m.set, m.tabt = t, 0
            if m.kval:
                m.midset = t
            m.h = kurs_af(m.r, m.pil[0], hk)
            m.vh = self.v + (m.pil[1] + m.mid[1]) * m.k
            H.append((m, 1 / (1 + abs(m.pil[0]) / 150)))
            self.pile.append(m.pil)
        if H:
            self.h = sum(m.h * w for m, w in H) / sum(w for _, w in H)
            for m, _ in H:
                m.dh = m.h - self.h
            if abs(rem(self.h - hk)) > 6:
                self.s.log("retning afviger", round(self.h, 1), round(hk, 1))
        else:
            self.h = hk
        return True

    def flyt(self, ex, ey, q=1.):
        g = self.g
        felter = [(*self.fejl(m), self.hk / (m.Y + KB) * m.sforhold * m.k, m.valg or "k") for m in self.m if m.staar and m.skudt is None]
        f = [1., 1.]
        for akse, fra, til, faktor in self.kor:
            if fra <= abs((ex, ey)[akse]) < til:
                f[akse] = faktor
        seq, S = g.v.plan_v(ex * f[0], ey * f[1], 1., felter, q)
        if not seq:
            return 0
        t0 = max(now() + .001, g.fri, g.slut)
        self.s.log("sigt", round(ex, 1), round(ey, 1), len(seq), round(S))
        g.slut = self.s.spil(seq, t0=t0)
        self.h += math.degrees(ex / U)
        self.v += ey
        self.sidst = None
        return len(seq)

    def en(self, m):
        """Ret ind og skyd m. En fjern skive skydes foerst, naar resten er saa lille, at bremsen ikke kan goere et skud til en
        forbier af midten; ellers rettes og maales der igen."""
        self.nu = m
        s, g = self.s, self.g
        blinde, sendt = 0, None
        m.q = 1.
        try:
            for n in range(9):
                if not m.staar:
                    return False
                ex, ey = self.fejl(m)
                e = math.hypot(ex, ey)
                ses = self.sidst is not None and m.set == self.sidst
                midt = ses and m.midset == self.sidst
                stor = self.hk / (m.Y + KB) * m.sforhold * m.k      # hoved-krop i udslag; den roede midte er ca. .09 af det
                if sendt and ses and sendt[2] == m.valg and 5 < math.hypot(*sendt[:2]) < 60:
                    a, b = sendt[0], 2.5 * sendt[1]
                    kom = (a * (a - ex) + b * (b - 2.5 * ey)) / (a * a + b * b)
                    if kom > 1.35 or kom < .6:
                        m.q = min(1.2, max(.6, m.q / kom if kom > .1 else 1.2))
                s.log("mod", m.nr, round(ex, 1), round(ey, 1), "midt" if midt else "pil" if ses else "kort", m.valg,
                      *([round(m.q, 2)] if m.q != 1 else []))
                moden = self.sidst is not None and self.sidst > g.skudtid + g.v.sikker
                klar = midt and moden and e < self.taet * stor
                if ses and not midt and moden and e < 9:
                    blinde += 1                 # midten er daekket af sigteprikken eller for svag
                    klar = blinde >= 2
                self.flyt(ex, ey, m.q if e < 60 else 1.)
                sendt = (ex, ey, m.valg) if ses else None
                if klar:
                    g.skyd()
                    m.skudt = g.skudtid
                    m.skud += 1
                    s.log("skudt", self.navn, m.nr, round(ex, 1), round(ey, 1), "" if midt else "uden synlig midte")
                    return True
                self.billede(max(0., g.skudtid + g.v.sikker - max(g.slut + SET, g.skudtid + g.v.ro)) if ses else 0.)
                for _ in range(5):
                    if m.set != self.sidst or math.hypot(*self.fejl(m)) < 12:
                        break
                    p0 = m.pil
                    s.billede()
                    self.sidst = s.t
                    self.se(s.f, s.t)
                    if m.set == self.sidst and math.hypot(m.pil[0] - p0[0], m.pil[1] - p0[1]) < 2.5:
                        break
                    s.log("sigtet var i gang", m.nr, [round(v) for v in p0], m.pil and [round(v) for v in m.pil])
                if m.set != self.sidst:
                    m.tabt += 1
                    s.log("pil vaek", m.nr, [round(o[0]) for o in self.pile])
                    if m.tabt >= 4:
                        m.tabt = 0
                        return False
            return False
        finally:
            self.nu = None

    def klar(self, timeout):
        """Vent, til figuren sigter, og mindst én midte staar stille i to billeder."""
        s = self.s
        hist, slut, t0 = [], now() + timeout, None
        while now() < slut:
            f = s.billede()
            if not sigter(f) or kompas(f) is None:
                hist, t0 = [], None
                continue
            t0 = t0 or s.t
            self.h = None
            self.sidst = s.t
            for m in self.m:
                m.vh = m.valg = m.vp = None
            self.se(f, s.t)
            c = {m.nr: m.pil for m in self.m if m.set == s.t}
            for t, k in hist:
                if s.t - t >= .05 and s.t - t0 > .10 and any(q in k and math.dist(k[q], v) < 2. for q, v in c.items()):
                    s.log("klar", self.navn, round(s.t - t0, 3), "plads", None if self.p is None else [round(float(v)) for v in self.p],
                          "retning", self.h and round(self.h, 1),
                          [[m.nr, m.staar, m.valg, *((round(m.pil[0]), round(m.pil[1])) if m.set == s.t else ()), round(m.sforhold, 2)]
                           for m in self.m])
                    return f
            hist = (hist + [(s.t, c)])[-8:]
        return None
