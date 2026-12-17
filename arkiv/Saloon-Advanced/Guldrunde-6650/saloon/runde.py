"""Track the 19 Saloon slots and paths. Update the aim and score after each shot."""
import math

import numpy as np

from .counters import patroner, point, ur
from .facade import K
from .gl import now
from .kantfind import rens
from .kantplads import BANE, STED, TOM
from .revolver import FRI, LADETID, LAG, LODRET, REVOLVER, Skytte
from .sigte import SET


class Spor:
    """En skive i runden: plads (skabelon) eller bane, ansigtets hjem-punkt, uret i en stille runde, hvor laenge den staar."""

    def __init__(self, nr, plads, navn, x0, y0, e, varer, krop, ansigt, x1=None, y1=None, v=0.):
        self.nr, self.plads, self.navn, self.x0, self.y0, self.e, self.varer = nr, plads, navn, x0, y0, e, varer
        self.x1, self.y1, self.v = x0 if x1 is None else x1, y0 if y1 is None else y1, v
        self.krop = krop                            # sigtepunkter i forhold til ansigtet
        x, y = ansigt
        self.ansigt = (ansigt, (x + .5, y + 2.), (x + 2.5, y + .6), (x - 2.5, y + .6), (x, y - 2.), (x, y + 3.5))

    def y(self, x):
        return self.y0 if not self.v else self.y0 + (x - self.x0) * (self.y1 - self.y0) / (self.x1 - self.x0)


def fast(nr, plads, navn, e, varer, krop, ansigt):
    return Spor(nr, plads, navn, *STED[plads], e, varer, krop, ansigt)


# Sigtepunkterne er maalt paa 210 skud i seks runder. Panser: laar, laar, mave, bryst; det femte kropsskud vaelter ham.
GAA = ((-9, 21.5), (5, 21.5))
PANS = ((-12, 50.), (9, 49.), (12, 34), (7.5, 12.5))
SPOR = [fast(0, "T0", "naer", 1.2, 5.3, ((-11, 26.5), (10, 26.5)), (-1., 2.)), fast(1, "T1", "lys", 2.9, 5.1, ((-9, 24.5), (3, 23.)), (-.6, 2.6)),
        fast(2, "T2", "lys", 9.2, 4.7, ((-9, 20.5), (6.5, 20.5)), (-.3, 2.4)),
        Spor(3, None, "lys", 667, 293., 12.0, 5.8, GAA, (-2, 1.5), 585.7, 291.3, -15.6), fast(4, "T4", "lys", 12.3, 5.6, ((-8, 23.), (5.5, 22.5)), (-.2, 2.2)),
        fast(5, "T5", "panser", 20.3, 6.2, PANS, (-1.2, 1.8)), fast(6, "T6", "lys", 24.0, 6.0, ((-10.5, 25), (5, 23.5)), (1.2, 2.2)),
        Spor(7, None, "lys", 447, 286., 25.2, 3.4, GAA, (-2, 1.5), 368, 286., -23.), fast(8, "T8", "lys", 30.6, 3.2, ((-7, 20.5), (4.5, 19.5)), (-.2, 1.5)),
        fast(9, "T6", "lys", 32.5, 4.8, ((-10.5, 25), (5, 23.5)), (1.2, 2.2)),
        Spor(10, None, "lys", 472, 141., 36.9, 4.8, ((-9, 20), (5, 20)), (-1.5, 1.2), 570, 145., 21.),
        fast(11, "T11", "lys", 38.8, 5.0, ((-6.5, 20.3), (4.5, 19.5)), (-.4, 2.3)),
        Spor(12, None, "lys", 655, 163., 43.9, 4.9, ((-9, 20), (5, 20)), (-1.5, 1.2), 722.7, 165., 18.),
        fast(13, "T13", "lys", 47., 6.5, ((-11.5, 24.), (-8.5, 17.)), (0, 2.2)),
        Spor(14, None, "lys", 736, 160.3, 46.6, 5.8, ((-9, 20), (5, 20)), (-1.8, 1.2), 823, 165.8, 17.8),
        fast(15, "T15", "panser", 55.9, 9., PANS, (-1.2, 2.4)), Spor(16, None, "lys", 569, 295., 57.0, 9., GAA, (-1.5, 1.5), 609, 295., 9.6),
        fast(17, "T0", "naer", 57.5, 9., ((-11, 26.5), (10, 26.5)), (-1., 2.)), fast(18, "T2", "lys", 57.5, 9., ((-9, 20.5), (6.5, 20.5)), (-.3, 2.4))]
REVOLVER.interval = .515                                     # 4 af 36 tryk med 0,50 s mellemrum gik ikke af; 0 af 25 med 0,51 eller mere
MULIGE = {25 * k for k in range(1, 6)} | {100 * k for k in range(1, 6)}
INDE = dict(naer=(.40, .56), panser=(.42, .54), lys=(.42, .52))     # virkning af et udslag, der bliver paa skiven hele vejen
# To kropsskud foer ansigtet til og med nr. 4 (traefferne loefter faktoren). Derefter ét, medmindre runden er foran denne plan (uret ved skivens start).
PLAN = {6: 20.5, 7: 21., 8: 23., 9: 26., 10: 29.5, 11: 31.5, 12: 36., 13: 38.5, 14: 40.5, 16: 51., 17: 53., 18: 54.5}


def bjaelke(f):
    """Hvor fuld er Focus-bjaelken oeverst til venstre? 0-1"""
    r = f[28:32, 47:196].astype(np.int16).mean(0)
    return float(((r[:, 0] > 185) & (r[:, 0] > r[:, 1] + 50)).mean())


class Emne:
    """En skive, der er set i denne runde. Den regnes for staaende, til den er vaeltet, dens tid er gaaet, eller pladsen tydeligt er tom."""

    def __init__(self, sp, x, y, t, ur):
        self.sp, self.x, self.y, self.t, self.ur = sp, x, y, t, ur
        self.hul = []           # kropsskud, der allerede har ramt (dx, dy)
        self.hoved = []         # sigtets plads ved skud mod ansigtet (dx, dy)
        self.tom = self.bom = self.afv = 0         # billeder i traek med tom plads; forbiere i traek; billeder et andet sted
        self.obs, self.tvivl = [], []   # bevaegelig skive: (startforskydning, hoejde, vaegt)
        self.c, self.dy = x - sp.v * ur(t), 0.
        self.start = ur(t)      # spiltid, da den kom frem

    def se_bane(self, x, y, t, w):
        """Laeg en maaling til; pladsen er den vaegtede median, for farten er altid den samme"""
        sp, self.t = self.sp, t
        if (sp.x1 - x) * sp.v > 2.5 * abs(sp.v):            # naar den er naaet frem og staar stille, siger x ikke noget om tiden
            self.obs.append((x - sp.v * self.ur(t), y - sp.y(x), w))
        if self.obs:
            a = np.array(self.obs[-15:])
            w = a[:, 2]
            i, j = np.argsort(a[:, 0]), np.argsort(a[:, 1])
            self.c = float(a[i[np.searchsorted(np.cumsum(w[i]), w.sum() / 2)], 0])
            self.dy = float(a[j[np.searchsorted(np.cumsum(w[j]), w.sum() / 2)], 1])
            self.start = (sp.x0 - self.c) / sp.v

    def fart(self, t):
        sp = self.sp
        return 0. if not sp.v or (sp.x1 - self.c - sp.v * self.ur(t)) * sp.v < 1.5 * abs(sp.v) / 10 else sp.v

    def sted(self, t):
        """Ansigtets plads, som billedet viser den til tiden t"""
        sp = self.sp
        if not sp.v:
            return self.x, self.y
        x = self.c + sp.v * self.ur(t)
        x = min(x, sp.x1) if sp.v > 0 else max(x, sp.x1)
        return x, sp.y(x) + self.dy


class LostView(RuntimeError):
    """Stop moving when the camera leaves the calibrated field."""


class Runde(Skytte):
    def __init__(self, s, g, M, SI):
        super().__init__(s, g, M, SI)
        self.PL = s.refs.targets
        self.sidst_tom = {}         # plads -> hvornaar den sidst er set tom
        self.p, self.ptid, self.aendr, self.tvivl = 0, 0., [], [None, 0]
        self.fak, self.bj = 1, 0
        self.maalt = False          # er vinklen maalt efter sidste drejning?
        self.uklar = None           # (skudtid, type) for et skud, der ikke er doemt endnu
        self.emner = {}             # nr -> Emne
        self.ramt = {}              # nr -> [kropstraeffere, ansigtstraeffere]
        self.vent = {}              # nr -> tid: se tidligst igen
        self.kand = {}              # nr -> svage fund paa en bane (spiltid, x, y, lighed)
        self.antal = dict(krop=0, ansigt=0, forbi=0)
        self.fokus_fra, self.fokus_sum, self.fokuser = None, 0., []
        self.fokus_slut = 0.
        self.fokus_nr = 2          # brug Focus under genladning fra denne skive
        self.last_seen = now()
        self.amm, self.ammt, self.auto = None, 0., False        # patrontal paa skaermen; lader den selv efter sjette skud?
        self.bar = 1.
        self.e0, self.s0, self.startet = -5., now(), None

    # ---- ur og point
    def e(self):
        """Sekunder siden uret startede (aflaest paa skaermen i hvert billede; imellem regnes der videre)"""
        return self.e0 + self.spiltid(now()) - self.s0

    def aflaes_ur(self, f, t):
        u = ur(f, self.s.refs.clock)
        if u is None or u <= 0 or u > 60:
            return
        if u > 59.995:                              # nedtaellingen er ikke slut
            self.e0, self.s0 = min(self.e0 + self.spiltid(t) - self.s0, -.05), self.spiltid(t)
        else:
            if not self.startet:
                self.startet = t - (60. - u)
                self.s.log("uret startede")
            self.e0, self.s0 = 60. - u, self.spiltid(t)

    def fokus(self, til):
        if til == bool(self.fokus_fra):
            return
        s = self.s
        s.ned("l3"); s.ned("r3"); s.sov(.082); s.op("l3"); s.op("r3")
        if til:
            self.fokus_fra = now()
            self.fokuser.append([now(), 1e9])
        else:
            self.fokus_sum += now() - self.fokus_fra
            self.fokus_fra = None
            self.fokus_slut = self.fokuser[-1][1] = now()
            if self.klar > now():                           # ladningen gaar lidt langsommere i Focus
                self.klar += .08 * (now() - self.fokuser[-1][0])
        s.log("fokus", til)

    def spiltid(self, t):
        """Billedtid -> spillets egen tid (Focus gaar .15 gange)"""
        return t - .85 * sum(max(0., min(t, b + .2) - a - .2) for a, b in self.fokuser)

    def reserve(self):
        """Saa meget af bjaelken skal blive tilbage nu: den fyldes 1,1 % i sekundet, og den skal vaere naesten fuld til de sidste fire skiver"""
        e = self.e()
        return .04 if e > 45. else .80 - .011 * (45. - e)

    def fokus_ved_ladning(self, q):
        """Stop uret, mens der lades, og en skive staar og venter"""
        rest, r = self.klar - now(), self.reserve()
        if self.fokus_fra:
            if rest < .28 or self.bar < r:
                self.fokus(False)
        elif q.sp.nr >= self.fokus_nr and rest > 1.0 and self.bar > r + .14 and not (q.sp.nr == 3 and q.sted(now())[0] > 617):
            self.s.log("bjaelke", round(self.bar, 2), "reserve", round(r, 2))
            self.fokus(True)

    def tael(self, f, t):
        p = point(f, self.s.refs.score)
        if p is None:
            return
        if p == self.p:
            self.ptid, self.tvivl = t, [None, 0]
            return
        self.tvivl = [p, self.tvivl[1] + 1 if self.tvivl[0] == p else 1]
        if p - self.p in MULIGE or self.tvivl[1] >= 8:          # andre spring er naesten altid fejllaesninger
            self.ptid = t
            self.aendr.append((t, p - self.p))
            self.s.log("point", p, p - self.p)
            self.p, self.tvivl = p, [None, 0]

    def patron(self, f, t):
        """Ret patrontaellingen efter tallet paa skaermen"""
        p = patroner(f, self.s.refs.ammo)
        if p is None:
            return
        self.amm, self.ammt = p, t
        T0 = self.g.skudtid
        if t < T0 + .34:
            return
        if self.klar > now():
            if self.auto and 0 < p < 6 and t < T0 + 1.6:    # det sjette skud gik ikke af, saa der lades ikke
                self.s.log("ikke tomt", p)
                self.klar, self.skud, self.auto = 0., 6 - p, False
        elif p == 0:
            self.s.log("tomt, lader selv")
            self.klar, self.skud, self.auto = T0 + LADETID, 0, True
        elif 6 - p != self.skud:
            self.s.log("patroner", p, "troede", 6 - self.skud)
            self.skud = 6 - p

    def naeste(self):
        t = super().naeste()
        return t + .1 if self.g.skudtid > self.klar and self.g.skudtid - self.fokus_slut < .3 else t

    def dom(self):
        """Doem det sidste skud ud fra pointtallet. -> 'krop', 'ansigt', 'forbi', 'ukendt' eller None, hvis intet skud mangler dom"""
        if not self.uklar:
            return None
        T0, hvad, nr, foer = self.uklar
        sen = .24 if T0 - self.fokus_slut < .8 else 0.      # spillet er lidt om at komme op i fart efter Focus
        while True:
            d = [a for t, a in self.aendr if T0 + .22 < t < T0 + .64 + sen]
            if d or self.ptid > T0 + .42 + sen or now() > T0 + .64 + sen:
                break
            f = self.s.billede(T0 + .30)
            self.tael(f, self.s.t)
            self.patron(f, self.s.t)
        d, k = sum(d) if d else 0, self.fak
        if d <= 0 and self.amm == foer and self.ammt > T0 + .34:
            art = "klik"                                    # skuddet gik ikke af
        elif not d and self.ptid <= T0 + .40 + sen:
            art = "ukendt"
        elif d <= 0:
            art = "forbi"
            self.fak, self.bj = max(1, k - 1), 0
        else:
            art = "ansigt" if d == 100 * k else "krop" if d == 25 * k else None
            if art is None:
                art = "krop" if d in (25, 50, 75, 125) or (d == 100 and (hvad == "krop" or k > 2)) else "ansigt"
                self.fak = max(1, min(5, d // (25 if art == "krop" else 100)))
                self.s.log("faktor rettet", k, self.fak)
            self.bj += 1
            if self.bj == 5:
                self.fak, self.bj = min(5, self.fak + 1), 0
            self.ramt.setdefault(nr, [0, 0])[art == "ansigt"] += 1
        self.antal[art] = self.antal.get(art, 0) + 1
        self.uklar = None
        if nr in self.emner:
            self.emner[nr].bom = self.emner[nr].bom + 1 if art == "forbi" else 0
        self.s.log("dom", hvad, nr, art, d, "faktor", self.fak, self.bj)
        return art

    def nede(self, sp):
        k, a = self.ramt.get(sp.nr, (0, 0))
        return a > 0 or k >= (5 if sp.navn == "panser" else 3)

    # ---- billeder
    def maal(self, fra=0.):
        """Naeste rolige billede, og sigtets vinkel i det. -> (billede, rekyl)"""
        f = self.s.billede(max(fra, self.g.slut + SET))
        r = self.g.rekyl(self.s.t)[1]
        g = [self.vs[0], self.vs[1] - r / K]
        L = math.hypot(*self.sendt[0]) if self.sendt else 0.
        v, n = self.SI.vinkel(f, self.M, g)
        if v is not None and n < 56 and math.hypot(v[0] - g[0], v[1] - g[1]) * K > 14 + .75 * L:
            v, n = self.SI.vinkel(f, self.M)
        if v is None:
            self.ok = False
            self.s.log("ingen stilling", n)
            return f, r
        ny = [v[0], v[1] + r / K]
        if self.sendt:
            (dx, dy), v0 = self.sendt
            S2 = dx * dx + (LODRET * dy) ** 2
            if S2 > 64:
                q = ((ny[0] - v0[0]) * K * dx + (ny[1] - v0[1]) * K * dy * LODRET ** 2) / S2
                self.s.log("virkning", round(dx), round(dy), round(q, 2), "n", n)
                if L < 60:
                    self.c = .5 * self.c + .5 * min(1., max(.35, q))
        self.sendt = None
        self.vs, self.vb, self.ok = ny, v, True
        return f, r

    def se(self, fra=0.):
        """Rent billede med maalt vinkel og aflaest point"""
        f, r = self.maal(fra)
        self.maalt = self.ok
        if self.ok:
            self.last_seen = now()
        elif now() - self.last_seen > 1.6:
            raise LostView("Lost the Saloon facade")
        self.bar = bjaelke(f)
        self.aflaes_ur(f, self.s.t)
        self.tael(f, self.s.t)
        self.patron(f, self.s.t)
        rens(f)
        return f

    def flyt(self, v, c=FRI):
        n = super().flyt(v, c)
        if n:
            self.maalt = False
        return n

    def flyt_inde(self, v, c):
        """Drej til v, naar hele vejen ligger paa en levende skive; c = virkning vandret og lodret"""
        dx, dy = self.afstand(v)
        if math.hypot(dx, dy) < .8:
            return 0
        a, b = dx / c[0], dy / c[1]
        n = self.g.drej(a * 720 / K, b * 720 / K)
        if n:
            (p, r), v0 = self.sendt or ((0., 0.), list(self.vs))
            self.sendt = ((p + a, r + b), v0)
            self.vs = [v[0], v[1]]
            self.maalt = False
        return n

    def paa_skiven(self, q, T):
        """Staar sigtet oven i skiven, saa spillet bremser hele vejen?"""
        x, y = self.M.hjem((640, 360), self.vs)
        a = q.sted(T + LAG)
        w, o, n = (15, -13, 46) if q.sp.navn == "lys" else (21, -17, 62)
        return abs(x - a[0]) < w and o < y - a[1] < n

    def plads(self, f, sp, q=None):
        """-> (staar, x, y, a, b) for en fast plads, eller None, hvis den ikke kan ses"""
        return self.PL.staar(f, self.vb, sp.plads, q is not None)

    def se_plads(self, q, r):
        """Laeg et kig paa en fast skives plads til. Lige efter et skud daekker roeg og stumper den, saa det taeller ikke"""
        if r is None:
            return
        if r[0]:
            q.tom, q.t = 0, self.s.t
            if not (q.hul or q.hoved):              # staar den vedvarende et andet sted end ventet?
                q.afv = q.afv + 1 if max(abs(r[1] - q.x), abs(r[2] - q.y)) > 4.5 and r[3] > .62 else 0
                if q.afv >= 3:
                    self.s.log("ANDET STED", q.sp.nr, [round(a, 2) for a in r[1:]], "ventet", [round(q.x, 1), round(q.y, 1)])
                    q.x, q.y, q.afv = r[1], r[2], 0
        elif self.s.t > self.g.skudtid + .65:
            q.tom += 1

    def borte(self, q):
        """Er skiven vaek?"""
        if self.rest(q, now()) < -.5:
            return True
        if q.sp.v:
            return q.bom >= 2 or q.tom >= 7 and self.s.t - q.t > 1.5
        return q.tom >= 3 and self.s.t - q.t > .3

    def bane(self, f, q, t, radius=(9, 7)):
        """Find en bevaegelig skive taet paa dens ventede plads. -> True, hvis den er set"""
        x, y = q.sted(t)
        sp, nr = q.sp, q.sp.nr
        if not self.PL.ses(self.vb, x, y) or self.skjult(q):
            return False
        r, x1, y1 = self.PL.bane(f, self.vb, x, y, x, y, radius, nr)
        if r >= BANE[nr][1] and abs(y1 - sp.y(x1)) < 4.5 and not (nr == 3 and 612 < x1 < 650 and r < .62):       # stolpen ligner lidt
            q.se_bane(x1, y1, t, r)
            q.tom, q.tvivl = 0, []
            self.s.log("bane", nr, round(r, 2), [round(x1, 1), round(y1, 1)], "skred", round(x1 - x, 1))
            return True
        if t > self.g.skudtid + .6:
            q.tom += 1
        z = self.hele_banen(f, sp)
        if z and z[0] >= BANE[nr][0] and abs(z[1] - x) > radius[0]:                 # den er et andet sted paa banen
            q.tvivl.append((z[1] - sp.v * self.spiltid(t), z[1], z[2], t, z[0]))
            g = [a for a in q.tvivl if abs(a[0] - q.tvivl[-1][0]) < 2.]
            if len(g) >= 3:
                q.obs = []
                for _, a, b, c, d in g:
                    q.se_bane(a, b, c, d)
                q.tom, q.tvivl = 0, []
                self.s.log("ny plads paa banen", nr, [round(a, 1) for a in q.sted(t)])
                return True
        return False

    def hele_banen(self, f, sp):
        """Bedste figur paa hele den synlige del af banen -> (lighed, x, y) eller None"""
        X = [x for x in np.linspace(sp.x0, sp.x1, 13) if self.PL.ses(self.vb, x, sp.y(x))]
        fri = [(443.7, 293.)] if sp.nr == 7 else [(q.x, q.y) for q in self.emner.values() if not q.sp.v and abs(q.y - sp.y(q.x)) < 6]      # nr. 8 staar ved bane 7
        return self.PL.bane(f, self.vb, X[0], sp.y(X[0]), X[-1], sp.y(X[-1]), (8, 5), sp.nr, fri) if X else None

    def skjult(self, q):
        """Nr. 3 gaar bag stolpen ved x 628-637"""
        return q.sp.nr == 3 and 619 < q.sted(now())[0] < 647

    def soeg_bane(self, f, sp, t, faste=()):
        """Let efter en ny bevaegelig skive langs hele banen; faste = skiver, der staar stille. -> Emne eller None.
        I moerke er ligheden lav; saa skal tre fund passe med skivens fart."""
        z = self.hele_banen(f, sp)
        if z is None or z[0] < .40 or abs(z[2] - sp.y(z[1])) > 4. or any(abs(z[1] - q.x) < 10 and abs(z[2] - q.y) < 10 for q in faste):
            return None
        r, x, y = z
        if r >= BANE[sp.nr][0]:
            g = [(self.spiltid(t), x, y, r)]
        else:
            K_ = self.kand.setdefault(sp.nr, [])
            K_.append((self.spiltid(t), x, y, r))
            T = self.spiltid(t)
            g = [a for a in K_ if T - a[0] < 1.6 and abs(a[1] - x - sp.v * (a[0] - T)) < 1.4 and abs(sp.x1 - a[1]) > 4]
            if len(g) < 3 or T - g[0][0] < .3:
                return None
        q = Emne(sp, x, y, t, self.spiltid)
        for a, b, c, d in g:
            q.obs.append((b - sp.v * a, c - sp.y(b), d))
        q.se_bane(x, y, t, r)
        if not 0. <= self.spiltid(t) - q.start + .6 < sp.varer + 1.:
            return None
        self.kand.pop(sp.nr, None)
        self.s.log("ny bane", sp.nr, [round(r, 2), round(x, 1), round(y, 1)], "fund", len(g), "e", round(self.e(), 1), "gaaet", round(self.spiltid(t) - q.start, 1))
        return q

    def mulig(self, sp, e):
        """Kan skiven vaere fremme nu?"""
        if sp.nr in self.gjort or now() < self.vent.get(sp.nr, 0) or not sp.e - 16 < e < sp.e + sp.varer + 1.:
            return False
        lav = next((q.nr for q in SPOR if q.nr not in self.gjort and e < q.e + q.varer + .6), 18)
        if not sp.nr <= lav + 4:
            return False
        if sp.nr in (3, 4) and 1 not in self.gjort and e < 11.5 or sp.nr == 12 and 11 not in self.gjort and e < 42:
            return False                            # de kommer foerst, naar den forrige er vaek
        for q in SPOR:                              # samme plads: den tidligere skal vaere vaek foerst
            if q.nr < sp.nr and sp.plads and q.plads == sp.plads:
                if q.nr not in self.gjort and e < q.e + q.varer + .6:
                    return False
                if q.nr in self.gjort and now() - self.gjort[q.nr] < 1.3:
                    return False
        return True

    def levende(self, f):
        """Opdater self.emner ud fra billedet. -> liste af skiver, der staar nu"""
        t, e, ud = self.s.t, self.e(), []
        for sp in sorted(SPOR, key=lambda z: bool(z.v)):
            q = self.emner.get(sp.nr)
            if sp.nr in self.gjort:
                self.emner.pop(sp.nr, None)
                continue
            if q is None and not self.mulig(sp, e):
                continue
            if sp.v:
                if q is not None:
                    self.bane(f, q, t)
                else:
                    q = self.soeg_bane(f, sp, t, [z for z in ud if not z.sp.v])
                    if q:
                        self.emner[sp.nr] = q
            else:
                r = self.plads(f, sp, q)
                if q is not None:
                    self.se_plads(q, r)
                elif r and not r[0]:
                    if r[4] - r[3] >= TOM[sp.plads]:
                        self.sidst_tom[sp.plads] = t
                elif r:
                    x, y = self.PL.vent(sp.plads, self.vb)                   # pladserne er ens fra runde til runde
                    n = abs(r[1] - x) < 4.5 and abs(r[2] - y) < 4.5
                    if not n and r[3] < .62 or sp.nr == 8 and (r[2] < 289.5 or r[3] < .6):      # nr. 7 gaar forbi lidt hoejere
                        continue
                    q = self.emner[sp.nr] = Emne(sp, x + .2 * (r[1] - x) if n else x, y + .2 * (r[2] - y) if n else y, t, self.spiltid)
                    q.start -= min(2.2, .5 * max(0., t - self.sidst_tom.get(sp.plads, t) - .15))      # den kan have staaet lidt
                    self.s.log("ny", sp.nr, [round(a, 2) for a in r[1:]], "e", round(e, 1), "staaet", round(self.spiltid(t) - q.start, 1))
            if q is None:
                continue
            if self.borte(q):
                self.s.log("vaek", sp.nr, "e", round(e, 1), "rest", round(self.rest(q, now()), 1), "tom", q.tom, "bom", q.bom)
                self.emner.pop(sp.nr)
                if q.hul or q.hoved or self.rest(q, now()) < 1.:
                    self.gjort[sp.nr] = now()
                else:
                    self.vent[sp.nr] = now() + .3
                continue
            ud.append(q)
        return ud

    # ---- sigt og skud
    def hulfri(self, q, krop, T):
        """Er sigtet fri af de huller, skiven allerede har? Et skud gennem et hul giver 0"""
        if not krop:
            return True
        x, y = self.M.hjem((640, 360), self.vs)
        a = q.sted(T + LAG)
        return all(math.hypot(x - a[0] - h[0], y - a[1] - h[1]) > 7 for h in q.hul)

    def sigt(self, q, dx, dy, tol, frist=2.2, hoved=False):
        """Faa sigtet paa (ansigt + (dx, dy)). -> True, naar der maa skydes nu; False, hvis skiven er vaek"""
        t0 = now()
        while now() - t0 < frist + max(0., self.klar - t0):
            self.fokus_ved_ladning(q)
            T = max(self.naeste(), now() + .02)
            if q.sp.nr == 4 and 3 in self.emner and 588 < self.emner[3].sted(T + LAG)[0] < 622:
                self.s.log("nr 3 foran nr 4")
                return False
            x, y = q.sted(T + LAG)
            v = self.M.sigt_paa((x + dx, y + dy), self.vs)
            ex, ey = self.afstand(v)
            vent = self.naeste() - now()
            inde = abs(ex) < tol[0] and abs(ey) < tol[1] and (self.hulfri(q, not hoved, T) or math.hypot(ex, ey) < 2)
            if self.maalt and (q.sp.v or q.tom == 0) and inde:
                if vent < .28:
                    return True
            elif not inde:
                n = self.flyt_inde(v, (self.c, self.c)) if self.paa_skiven(q, T) else self.flyt(v, self.c)
                self.s.log("ret", q.sp.nr, round(ex, 1), round(ey, 1), "c", round(self.c, 2), "takter", n)
            fra = 0. if vent < .5 else min(self.naeste() - .30, now() + .5)
            if hoved:
                fra = max(fra, self.g.skudtid + .54)        # rekylen er ude, saa hoejden er sikker
            f = self.se(fra)
            if not self.ok:
                continue
            self.levende(f)
            if self.emner.get(q.sp.nr) is not q:
                return False
        self.s.log("frist", q.sp.nr)
        return False

    def bagholdt(self, q, dx=-2., dy=0., hvad="ansigt", toly=2.3, tolx=2.):
        """Et punkt paa en skive i fart: laeg sigtet foran, og vent til punktet er der. -> True, hvis der er skudt"""
        t0 = now()
        while now() - t0 < 3.2 + max(0., self.klar - t0):
            self.fokus_ved_ladning(q)
            tid = max(self.naeste(), now() + .008)
            v = q.fart(tid + LAG)
            if not v:
                if not self.sigt(q, dx, dy, (2.4, min(toly, 2.4)) if hvad == "ansigt" else (4.5, 4.), hoved=hvad == "ansigt"):
                    return False
                self.skyd(q, hvad, dx, dy)
                return True
            sx, sy = self.M.hjem((640, 360), self.vs)
            t = now()
            T = t + (sx - dx - q.c) / v - self.spiltid(t) - LAG     # naar punktet er der, hvor kuglen lander
            if q.sp.nr == 3 and 624 < sx < 643:
                T = 0.                                      # stolpen daekker
            if q.sp.nr == 3 and 4 in self.emner and 626 < q.sted(t)[0] < 655 and not 0. <= T - t < .3:
                self.s.log("nr 4 foerst", round(q.sted(t)[0], 1))
                return False
            fy = sy - (q.sted(T + LAG)[1] + dy)
            if self.maalt and abs(fy) < toly and T > tid - tolx / abs(v) and T < max(tid + .22, now() + .42):
                if T - now() > .40:                         # tid til endnu en maaling foer skuddet
                    f = self.se(now() + .02)
                    if self.ok:
                        self.levende(f)
                    if self.emner.get(q.sp.nr) is not q:
                        return False
                    continue
                self.s.til(max(T, now()), True)
                self.s.log("baghold", q.sp.nr, "y", round(fy, 1), "for sent", round(now() - T, 3), "fund", len(q.obs))
                self.skyd(q, hvad, dx, dy)
                return True
            if not (self.maalt and abs(fy) < toly and tid - tolx / abs(v) <= T < max(tid + .22, now() + .42)):
                frem = max(self.naeste(), now() + .52)
                x, y = q.sted(frem + LAG)
                if q.sp.nr == 3 and 624 < x < 646:
                    x = 620.                                # vent paa den anden side af stolpen
                self.flyt(self.M.sigt_paa((x + dx + math.copysign(2., v), y + dy), self.vs), self.c)
            f = self.se(self.g.skudtid + (.54 if hvad == "ansigt" else .45))
            if self.ok:
                self.levende(f)
                if self.emner.get(q.sp.nr) is not q:
                    return False
        self.s.log("frist", q.sp.nr)
        return False

    def skyd(self, q, hvad, dx, dy):
        self.dom()
        s, g = self.s, self.g
        s.til(max(self.naeste(), now(), g.slut + .02), True)
        g.skyd()
        g.fri = g.skudtid + .10
        self.skud += 1
        self.uklar = (g.skudtid, hvad, q.sp.nr, 7 - self.skud)
        x, y = self.M.hjem((640, 360), self.vs)
        a = q.sted(g.skudtid + LAG)
        s.log("tro", round(float(x - a[0]), 1), round(float(y - a[1]), 1), [round(float(a[0]), 1), round(float(a[1]), 1)])
        if hvad == "ansigt":
            q.hoved.append((x - a[0], y - a[1]))
        s.log("skud", hvad, q.sp.nr, "nr", self.skud, [round(dx), round(dy)])
        if self.skud >= 6:
            self.klar = g.skudtid + LADETID
            self.skud, self.auto = 0, True

    def rest(self, q, t=None):
        """Spiltid, skiven har tilbage, naar der kan skydes igen (Focus under ladningen sparer tid)"""
        n = now()
        spar = 0.
        if t is None:
            t = max(n, self.klar)
            if t - n > 1. and q.sp.nr >= self.fokus_nr:
                spar = .85 * min(t - n - .4, 7. * max(0., self.bar - self.reserve()))
        return min(q.sp.varer - (self.spiltid(t) - q.start), 59.9 - self.e() - max(0., t - n)) + spar

    def antal_krop(self, q, andre):
        """Kropsskud foer ansigtet: to (panser fire), naar der er skud og tid til det"""
        sp, m, e = q.sp, 6 - self.skud, self.e() + max(0., self.klar - now())
        if sp.navn == "panser":
            n = 4 if e < (21.5 if sp.nr == 5 else 49.5) else 2 if e < (30. if sp.nr == 5 else 52.5) else 0
            return min(n, m - 1) if m > 2 else 0
        n = min(2 if e < PLAN.get(sp.nr, 99.) else 1, m - 1)
        if sp.nr == 7:                              # en hest daekker ham til sidst
            n = min(n, int((q.sted(max(now(), self.klar) + LAG)[0] - 398) / 12.))
        tid = min([self.rest(q) - .5] + [self.rest(z) - 1.3 for z in andre if z.sp.nr != 3])
        return max(0, min(n, int((tid - .6) / .55)))

    def videre(self, q):
        """Sigt mod den naeste skive, mens skuddet flyver, hvis en anden allerede staar der"""
        L = [z for nr, z in self.emner.items() if nr != q.sp.nr and nr not in self.gjort and now() - z.t < 3. and not self.skjult(z)]
        if L:
            z = min(L, key=self.rest)
            dx, dy = z.sp.krop[0]
            x, y = z.sted(now() + .6)
            self.flyt(self.M.sigt_paa((x + dx, y + dy), self.vs))

    def tag(self, q, andre=()):
        """Skyd skiven. -> True, hvis den er vaeltet"""
        s, g, sp = self.s, self.g, q.sp
        self.c = .6
        stor = sp.navn != "lys"
        antal = max(0, self.antal_krop(q, andre) - len(q.hul))
        s.log("mal", sp.nr, [round(a, 1) for a in q.sted(now())], "e", round(self.e(), 1), "skud", self.skud, "faktor", self.fak, "krop", antal, "rest", round(self.rest(q), 1),
              "andre", [z.sp.nr for z in andre])
        kropliste = sp.krop if not sp.v else sorted(sp.krop, reverse=sp.v > 0)       # den forreste side foerst
        kropliste = kropliste[len(q.hul):len(q.hul) + antal]
        for i, (dx, dy) in enumerate(kropliste):
            if i and self.rest(q) < (1.5 if sp.navn == "panser" else 1.2):
                s.log("ikke tid til mere krop", round(self.rest(q), 1))
                break
            if sp.v:
                if not self.bagholdt(q, dx, dy, "krop", 5., 5.):
                    self.dom()
                    return self.nede(sp)
            else:
                if not self.sigt(q, dx, dy, (3., 2.8) if sp.navn == "panser" and len(q.hul) >= 2 else (6., 5.) if stor else (4.5, 4.)):
                    self.dom()
                    return self.nede(sp)
                self.skyd(q, "krop", dx, dy)
            hx, hy = self.M.hjem((640, 360), self.vs)
            a = q.sted(g.skudtid + LAG)
            q.hul.append((hx - a[0], hy - a[1]))
            # videre mod naeste punkt, mens skuddet flyver
            nx, ny = kropliste[i + 1] if i + 1 < len(kropliste) else sp.ansigt[0]
            x, y = q.sted(g.skudtid + .55 + LAG)
            if not sp.v:
                self.flyt_inde(self.M.sigt_paa((x + nx, y + ny), self.vs), INDE[sp.navn])
        for n in range(6):
            dx, dy = next((k for k in sp.ansigt if all(math.hypot(k[0] - h[0], k[1] - h[1]) > 2.4 for h in q.hoved)), sp.ansigt[0])
            if sp.v:
                if not self.bagholdt(q, dx, dy):
                    self.dom()
                    return self.nede(sp)
            else:
                klar = self.sigt(q, dx, dy, (2.4, 2.) if stor else (2.3, 1.9), hoved=True)
                self.dom()
                if not klar or self.nede(sp):
                    return self.nede(sp)
                self.skyd(q, "ansigt", dx, dy)
            if sp.navn != "panser" and self.ramt.get(sp.nr, (0, 0))[0] >= 2:
                self.videre(q)
            self.dom()
            if self.nede(sp):
                return True
            if self.e() > 60.:
                return False
        return False

    def lad(self):
        self.s.tryk("square")
        self.klar = now() + LADETID
        self.s.log("lad", self.skud)
        self.skud, self.auto = 0, False
