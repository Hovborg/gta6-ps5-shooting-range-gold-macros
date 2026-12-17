"""En post med almindeligt sigte (pistol eller haglgevaer).

Alle skiver har en roed pil. Pilene huskes i kameraets vinkler, saa en skive kan findes igen, naar den har vaeret uden
for billedet. For hver skive: planlagt bevaegelse, en maaling naar billedet er i ro, en lille rettelse, skud.
"""
import math

from scipy.optimize import linear_sum_assignment

from . import pletter
from .kontrol import clusters
import numpy as np
from .gl import P, now
from .verden import kompas, paa_kanten, rem
from .sigte import Sigte, SET, SKUD


def sigter(f):
    """Figuren sigter: den lilla Focus-bjaelke er paa skaermen."""
    g = f[42:56, 34:150].astype(np.int16)
    b, gr, r = g[..., 0], g[..., 1], g[..., 2]
    return np.count_nonzero((b > 150) & (b - gr > 50) & (r - gr > 10) & (r < 200)) > 450


class Skive:
    def __init__(self, a, off, t):
        self.a = list(a)        # pilens vinkel (billedpunkter, strakt ud)
        self.off = off          # midten i forhold til pilen
        self.skudt = None       # tid for sidste skud mod den
        self.vaek = False
        self.fejl = 0
        self.fri = False        # spillet bremser ikke sigtet paa denne skive
        self.q = 1.             # > 1: spillet holder sigtet fast paa skiven, saa der skal stoerre udslag til
        self.set = t
        self.n = 1


class Post:
    def __init__(self, s, vaaben, navn, antal, hoejre=True, std=72., lodret=(34, 125)):
        self.s, self.g, self.navn, self.antal = s, Sigte(s, vaaben), navn, antal
        self.hoejre = hoejre    # raekkefoelge: fra venstre mod hoejre, ellers omvendt
        self.std = std          # afstand fra pil til midte, naar midten ikke er set
        self.lodret = lodret    # midten ligger mindst og hoejst saa langt under pilen
        self.skiver = []
        self.kurs = None        # (kompassets retning, sigtets plads) ved sidste billede i ro

    # ---- billedet
    def obs(self, f, t):
        """Opdater skiverne fra et billede i ro."""
        g = self.g
        rx, ry = g.rekyl(t)
        O = []
        for px, py, v, x, y in pletter.maal(f, *self.lodret):
            ax, ay = g.v.vinkel(px - rx - 640, py - ry - 360)
            O.append([g.pos[0] + ax, g.pos[1] + ay, (x - px, y - py) if v >= .085 else None, px, py])
        # Hvilken pil hoerer til hvilken skive? Kameraet flytter sig sidelaens, naar det drejer, saa skiver i forskellig
        # afstand forskydes op til 60 punkter mod hinanden. Vaelg den samlede fordeling, der passer bedst.
        par = []
        if self.skiver and O:
            D = np.array([[(o[0] - m.a[0], o[1] - m.a[1]) for m in self.skiver] for o in O])
            E = np.zeros(D.shape[:2])
            for i, o in enumerate(O):
                for j, m in enumerate(self.skiver):
                    if o[2] and m.off and abs(o[2][1] - m.off[1]) > 25:
                        E[i, j] += 30
                    if m.vaek:
                        E[i, j] += 60
                    elif m.skudt and t > m.skudt + SKUD + .10:
                        E[i, j] += 30
            bedst = None
            for c in [(0., 0.)] + [tuple(d) for d in D.reshape(-1, 2) if np.hypot(*d) < 110]:
                K = np.minimum(np.hypot(D[..., 0] - c[0], 2 * (D[..., 1] - c[1])) + E, 80.)
                i, j = linear_sum_assignment(K)
                p = K[i, j].sum() + .25 * math.hypot(*c)
                if bedst is None or p < bedst[0] - 1e-6:
                    bedst = p, [(a, b) for a, b in zip(i, j) if K[a, b] < 80]
            par = bedst[1]
        if par:
            d = [D[i, j] for i, j in par if abs(O[i][3] - 640) < 250] or [D[i, j] for i, j in par]
            cx, cy = float(np.median([e[0] for e in d])), float(np.median([e[1] for e in d]))
            g.pos[0] -= cx
            g.pos[1] -= cy
            for o in O:
                o[0] -= cx
                o[1] -= cy
        for i, j in par:
            o, m = O[i], self.skiver[j]
            m.a = o[:2]
            m.n += 1
            m.set = t
            m.vaek = False
            if o[2]:
                m.off = o[2]
            if m.skudt and t > m.skudt + SKUD + .12:
                self.s.log("stadig der", j, round(t - m.skudt, 3))
                m.skudt = None
                m.fejl += 1
        brugt = {i for i, _ in par}
        for i, o in enumerate(O):
            if i not in brugt and len(self.skiver) < self.antal:
                self.skiver.append(Skive(o[:2], o[2], t))
        h = kompas(f)
        if h is not None:
            self.kurs = h, g.pos[0]
        return O

    def nr(self, m):
        return self.skiver.index(m)

    def retning(self):
        """Kameraets verdensretning efter det sidste udslag."""
        return self.kurs[0] + math.degrees((self.g.pos[0] - self.kurs[1]) / self.g.v.F)

    def vend(self, retning, haev=0.):
        """Drej sigtet til en verdensretning, og haev det (grader)."""
        F = self.g.v.F
        return self.g.drej(F * math.radians(rem(retning - self.retning())), -F * math.radians(haev))

    def forlad(self, retning=None, haev=0., omkring=100):
        """Drej sigtet til naeste loebs retning, mens kortet viser, om det sidste skud ramte.

        Staar der stadig en skive, drejes der tilbage, og den skydes igen."""
        s, g = self.s, self.g
        for n in range(3):
            h = self.retning()
            if retning is not None:
                self.vend(retning, haev)
            f = s.billede(g.skudtid + SKUD + .125)
            for _ in range(5):
                r = [q for q in clusters(f) if math.hypot(*q) < omkring and not paa_kanten(q)]
                if not r:
                    break
                f = s.billede()
            k = kompas(f)
            s.log("forlad", self.navn, r, "fra", round(h, 1), "til", retning, "ses", k and round(k, 1),
                  round(s.t - g.slut, 3))
            if not r or n == 2:
                return not r
            if retning is not None:
                self.vend(h, -haev)
            self.obs(s.billede(g.slut + SET), s.t)
            for m in self.skiver:
                if m.set == s.t:
                    m.skudt = None
                    m.vaek = False
            self.koer(5., False)

    def klar(self, timeout, fra=0., mindst=1):
        """Vent paa, at figuren sigter, og at pilene staar stille. -> billede eller None"""
        s = self.s
        hist = []
        slut = max(now(), fra) + timeout
        t0 = None
        while now() < slut:
            f = s.billede(fra)
            if not sigter(f):
                hist.clear()
                t0 = None
                continue
            t0 = t0 or s.t
            c = sorted(q[:2] for q in pletter.pile(f))
            for t, k in hist:
                if s.t - t >= .055 and s.t - t0 > .10 and len(k) == len(c) >= mindst and all(
                        abs(a[0] - b[0]) < 1.8 and abs(a[1] - b[1]) < 1.8 for a, b in zip(c, k)):
                    s.log("klar", self.navn, round(s.t - t0, 3), [[round(v) for v in q] for q in c])
                    return f
            hist.append((s.t, c))
            hist = hist[-8:]
        return None

    # ---- skud
    def naeste(self):
        k = [m for m in self.skiver if m.skudt is None and not m.vaek and m.fejl < 5]
        return min(k, key=lambda m: m.a[0] * (1 if self.hoejre else -1), default=None)

    def fejl(self, m):
        """Afstand fra sigtet til midten af skive m."""
        g, v = self.g, self.g.v
        dx, dy = m.a[0] - g.pos[0], m.a[1] - g.pos[1]
        x = v.F * math.tan(max(-1.2, min(1.2, dx / v.F)))
        y = math.hypot(v.F, x) * math.tan(max(-1.2, min(1.2, dy / v.F)))
        ox, oy = m.off or (0., self.std)
        return x + ox, y + oy

    def felter(self):
        """Midten af de staaende skiver set fra sigtet (strakt ud). Her bremser spillet sigtet."""
        ud = []
        for m in self.skiver:
            if m.skudt is None and not m.vaek and not m.fri:
                ud.append(self.g.v.vinkel(*self.fejl(m)))
        return ud

    def flyt(self, ex, ey, q=1.):
        """Som Sigte.flyt, men positionen foeres i vinkler. q: saa meget stoerre udslag end normalt."""
        g = self.g
        n = g.flyt(ex, ey, felter=self.felter(), q=q)
        if n:
            ax, ay = g.v.vinkel(ex, ey)
            g.pos[0] += ax - ex
            g.pos[1] += ay - ey
        return n

    def en(self, m):
        """Ret ind og skyd skive m. -> True, hvis der er skudt."""
        s, g = self.s, self.g
        for n in range(6):
            ex, ey = self.fejl(m)
            e = math.hypot(ex, ey)
            ro = m.set >= g.slut + SET - .012
            s.log("mod", self.nr(m), round(ex, 1), round(ey, 1), "ro" if ro else "", m.off and [round(v, 1) for v in m.off],
                  *([round(m.q, 2)] if m.q != 1 else []))
            fri = m.fri
            self.flyt(ex, ey, m.q if e < 90 else 1.)
            if ro and m.off and e < (32 if m.q == 1 else 60):
                break
            f = s.billede(max(g.slut + SET, g.skudtid + g.v.ro))
            self.obs(f, s.t)
            for _ in range(4):
                if m.set == s.t and m.off:
                    break
                f = s.billede()
                self.obs(f, s.t)
            if m.set != s.t:
                s.log("pil vaek", self.nr(m))
                if m.fejl or n:
                    m.vaek = True
                    return False
                continue
            if ro and 14 < e < 90:
                # Kom sigtet meget laengere eller kortere end ventet, bremser spillet anderledes paa denne skive
                rx, ry = self.fejl(m)
                kom = ((ex - rx) * ex + (ey - ry) * ey) / (e * e)
                if kom < .62:
                    m.q = min(3.6, m.q / max(kom, .25))
                    s.log("holdt fast", self.nr(m), round(kom, 2), round(m.q, 2))
                elif kom > 1.3 and m.q > 1:
                    m.q = max(1., m.q / kom)
                elif kom > 1.3 and not fri:
                    m.fri = True
                    s.log("uden bremse", self.nr(m), round(kom, 2))
                elif kom < .8 and fri:
                    m.fri = False
        g.skyd()
        m.skudt = g.skudtid
        m.q = 1.                # skuddet loesner grebet
        s.log("skudt", self.navn, self.nr(m), round(ex, 1), round(ey, 1))
        return True

    def koer(self, timeout=12., bekraeft=True, laas=False):
        """laas: staar en skive lodret over sigtet fra start, har spillet laast sigtet paa den."""
        s, g = self.s, self.g
        slut = now() + timeout
        self.obs(s.f, s.t)
        for m in self.skiver:
            if laas and abs(self.fejl(m)[0]) < 3.5:
                m.q = 3.
        s.log("skiver", self.navn, [[round(m.a[0]), round(m.a[1]), m.off and [round(v) for v in m.off]] for m in self.skiver])
        led = 0
        while now() < slut:
            m = self.naeste()
            if m:
                self.en(m)
                continue
            if len(self.skiver) < self.antal and led < 3:
                # En skive mangler: se laengere til den side, vi er paa vej imod
                led += 1
                self.flyt(300 if self.hoejre else -300, 0)
                self.obs(s.billede(g.slut + SET), s.t)
                s.log("leder", self.navn, led, len(self.skiver))
                continue
            if not bekraeft:
                break
            # Alle er skudt: se efter, om nogen staar endnu
            self.obs(s.billede(max(g.skudtid + SKUD + .125, g.slut + SET)), s.t)
            if not self.naeste():
                break
        n = sum(1 for m in self.skiver if m.skudt)
        s.log("slut", self.navn, n, "af", self.antal, "fejl", sum(m.fejl for m in self.skiver))
        return n
