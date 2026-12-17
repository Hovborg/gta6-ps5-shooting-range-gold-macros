"""En post, hvor kortet afgoer, hvilken skive der er hvilken.

Hver skive har en kendt plads paa minikortet og en kendt slags: 'h' (roed midte i hovedet) eller 'k' (roed midte i
kroppen). Kortets prikker viser, hvilke skiver der staar endnu. Ud fra figurens plads og kompasset kan pilenes plads i
billedet forudsiges paa ca. 15 punkter, ogsaa naar naere og fjerne skiver skifter raekkefoelge under drejningen.
Der skydes kun, naar den roede midte er set paa netop den skive og i den rigtige hoejde.

I sigtet staar kameraet 14 kortenheder til hoejre for og 42 bag figuren og drejer om figuren.
Braendvidden er 960 punkter. Et udslag paa 720 flytter kameraet 1 radian; en skive i afstanden Y flyttes derfor kun
960 * Y / (Y + 42) punkter pr. radian. Afstanden fra pil til midte er ca. 22000 / (Y + 42) for krop og 10400 / (Y + 42)
for hoved.
"""
import math

from scipy.optimize import linear_sum_assignment

from . import pletter
from .adspost import sigter
from .kontrol import clusters
import numpy as np
from .gl import P, now
from .sigte import Sigte, SET, SKUD
from .verden import M as KM, Q as KQ, Y0 as KY0, kompas, paa_kanten, rem, sted

KR, KB, KF, U = 14.1, 42., 960., 720.
MIDT = dict(h=10400., k=22000.)


def skaerm(r, h):
    """Hvor ses skiven r (oest, nord set fra figuren), naar kameraet peger mod h? -> (x fra midten, afstand frem)"""
    a = math.radians(h)
    X = r[0] * math.cos(a) - r[1] * math.sin(a)
    Y = r[0] * math.sin(a) + r[1] * math.cos(a)
    return (KF * (X - KR) / (Y + KB) if Y + KB > 12 else math.copysign(9999, X)), Y


def midtfor(r):
    """Den retning, hvor skiven staar lodret over sigtet."""
    d = math.hypot(*r)
    return math.degrees(math.atan2(r[0], r[1]) - math.asin(min(.9, KR / max(d, 1.))))


def paa_kortet(r, h):
    """Er skiven r saa langt inde paa kortet, at dens prik skal kunne ses?"""
    a = math.radians(h)
    X = r[0] * math.cos(a) - r[1] * math.sin(a)
    Y = r[0] * math.sin(a) + r[1] * math.cos(a)
    n = 1 + KQ * Y
    return Y > -10 and abs(X / n) < 120 and KY0 + KM * Y / n < 98


def kurs_af(r, x, h):
    """Den retning taet paa h, hvor skiven r ses i x."""
    for _ in range(6):
        e = skaerm(r, h)[0] - x
        g = (skaerm(r, h + .5)[0] - skaerm(r, h - .5)[0])
        if abs(g) < 1:
            break
        h -= max(-8., min(8., e / g))
        if abs(e) < .05:
            break
    return h


class Maal:
    def __init__(self, nr, plads, slags):
        self.nr, self.plads, self.slags = nr, np.array(plads, float), slags
        self.r = self.plads
        self.staar = True
        self.skudt = None       # tid for sidste skud
        self.prik = 0.          # sidst set paa kortet
        self.pil = None         # (x, y) i billedet ved sidste maaling, fra midten af skaermen
        self.mid = None         # (x, y) midte i forhold til pilen
        self.mv = 0.            # styrken af den roede midte
        self.kval = 0.          # hvor god maalingen af mid er
        self.set = -1.          # sidste maaling i ro med pil
        self.midset = -1.       # sidste maaling i ro med synlig midte
        self.vh = None          # den haeldning af sigtet, hvor midten staar i sigtet
        self.dh = 0.            # skivens egen afvigelse fra kortets retning
        self.tur = 0            # forsoeg uden skud
        self.q = 1.
        self.fri = False
        self.skud = 0
        self.tabt = 0
        self.uset = 0           # billeder i traek, hvor prikken mangler paa kortet

    @property
    def Y(self):
        return math.hypot(*self.r)

    @property
    def k(self):
        """Udslag pr. billedpunkt."""
        return U / KF * (1 + KB / max(30., self.Y))

    @property
    def afst(self):
        return MIDT[self.slags] / (self.Y + KB)


class KortPost:
    def __init__(self, s, vaaben, navn, maal, orden, p=None, forhold=1.):
        """maal: [(x, y, slags)] i benets ramme, orden: numre i skyderaekkefoelge, p: figurens plads i rammen."""
        self.s, self.g, self.navn = s, Sigte(s, vaaben), navn
        self.m = [Maal(i, q[:2], q[2]) for i, q in enumerate(maal)]
        self.orden = orden
        self.p = np.array(p, float) if p is not None else None
        self.np = 0
        self.h = None           # kameraets retning efter sidste udslag
        self.v = 0.             # haeldning i udslag (ned positiv) siden start
        self.forhold = forhold  # rettelse af pil-midte-afstanden for vaabnet
        self.sidst = None

    # ---- maaling
    def prikker(self, f, t, h):
        """Find figurens plads og de staaende skiver paa kortet."""
        D = [np.array(sted(c, h)) for c in clusters(f) if not paa_kanten(c)]
        if not D:
            return 0
        A = np.array([m.plads for m in self.m])
        bedst = None
        K = [a - d for a in A for d in D]
        for p in K:
            if self.p is not None and self.np > 2 and math.hypot(*(p - self.p)) > 16:
                continue
            E = np.array([[math.hypot(*(a - d - p)) for a in A] for d in D])
            i, j = linear_sum_assignment(np.minimum(E, 25))
            e = np.minimum(E[i, j], 25)
            v = float(e.mean()) + (0 if self.p is None else .15 * math.hypot(*(p - self.p)))
            if bedst is None or v < bedst[0]:
                bedst = v, [(a, b) for a, b in zip(i, j) if E[a, b] < 13]
        if not bedst or not bedst[1]:
            return 0
        z = np.mean([A[b] - D[a] for a, b in bedst[1]], 0)
        if self.p is None or self.np == 0:
            self.p = z
        else:
            self.p = self.p + (z - self.p) * max(.15, 1. / (self.np + 1))
        self.np += 1
        for m in self.m:
            m.r = m.plads - self.p
        for _, b in bedst[1]:
            self.m[b].prik = t
        return len(bedst[1])

    def se(self, f, t):
        """Maal i et billede i ro."""
        g = self.g
        hk = kompas(f)
        if hk is None:
            return False
        n = self.prikker(f, t, hk)
        # The minimap lags behind the camera after a fast turn.
        if self.h is not None and abs(rem(self.h - hk)) < 14:
            hk = self.h
        for m in self.m:
            # Kortet afgoer, hvad der staar: mangler prikken tre billeder i traek, er skiven vaek
            m.uset = 0 if m.prik >= t - .001 or not n or not paa_kortet(m.r, hk) else m.uset + 1
            if m.staar and m.uset >= 3 and m.skudt is None:
                m.staar = False
                self.s.log("vaek paa kortet", self.navn, m.nr)
            # Faldet: prikken er vaek, og skuddet er saa gammelt, at traefferen skal kunne ses
            if m.staar and m.prik < t - .001 and m.skudt and t > m.skudt + SKUD + .09:
                m.staar = False
                self.s.log("ramt", self.navn, m.nr, round(t - m.skudt, 3))
            elif not m.staar and m.prik >= t - .001 and t > (m.skudt or 0) + .45:
                m.staar = True
            if m.staar and m.skudt and m.prik >= t - .001 and t > m.skudt + SKUD + .16:
                self.s.log("stadig der", m.nr, round(t - m.skudt, 3))
                m.skudt = None
        rx, ry = g.rekyl(t)
        O = [(x - 640 - rx, y - 360 - ry, x, y) for x, y, _ in pletter.pile(f)]
        M = [m for m in self.m if m.staar]
        self.pile = O
        if not O or not M:
            if self.h is None:
                self.h = hk
            return bool(O)
        # Hvilken pil hoerer til hvilken skive? Forudsigelsen fra kortet skal passe, og den roede midte skal sidde i den
        # afstand under pilen, som skivens slags og afstand giver.
        X = np.array([skaerm(m.r, hk)[0] for m in M])
        D = np.array([o[0] for o in O])[:, None] - X[None]
        Z = {}
        T = np.full(D.shape, 12.)
        for a, o in enumerate(O):
            if abs(o[0]) > 420:
                continue
            for b, m in enumerate(M):
                if abs(D[a, b]) < 105:
                    w = m.afst * self.forhold
                    z = pletter.midte_fri(f, o[2], o[3], 8, int(w * .78), int(w * 1.24), m.slags, t < g.skudtid + .56)
                    if z and z[0] >= .085:
                        Z[a, b] = z
                        T[a, b] = min(12., 40. * abs((z[2] - o[3]) / w - 1))
        bedst = None
        for c in {round(float(v), 1) for v in D.ravel() if abs(v) < 75} | {0.}:
            E = np.minimum(np.abs(D - c), 90.)
            i, j = linear_sum_assignment(E + T)
            v = float((E + T)[i, j].sum()) + .35 * abs(c) * len(i) ** .5
            if bedst is None or v < bedst[0]:
                bedst = v, [(a, b) for a, b in zip(i, j) if E[a, b] < 42], c
        H = []
        for a, b in bedst[1]:
            m, o = M[b], O[a]
            m.pil, m.set, m.tabt = o[:2], t, 0
            m.h = kurs_af(m.r, o[0], hk)
            H.append((m, 1 / (1 + abs(o[0]) / 150)))
            z = Z.get((a, b))
            if z:
                d = z[1] - o[2], z[2] - o[3]
                m.midset = t
                # Maalingen er mindre vaerd, naar sigteprikken eller traeffermaerket daekker midten, og langt fra sigtet
                e = max(abs(z[1] - 640), abs(z[2] - 360))
                v = .35 if e < (22 if t < g.skudtid + .56 else 9) else 1. if e < 140 else .5
                if m.mid is None or math.hypot(d[0] - m.mid[0], d[1] - m.mid[1]) > 9 or m.kval < .5 and v == 1.:
                    m.mid, m.kval = d, v
                else:
                    u = v / (v + m.kval)
                    m.mid = m.mid[0] + u * (d[0] - m.mid[0]), m.mid[1] + u * (d[1] - m.mid[1])
                    m.kval = min(1.5, m.kval + v)
                m.mv = z[0]
            m.vh = self.v + (o[1] + (m.mid[1] if m.mid else m.afst * self.forhold)) * m.k
        if H:
            self.h = sum(m.h * w for m, w in H) / sum(w for _, w in H)
            for m, _ in H:
                m.dh = m.h - self.h
            if abs(rem(self.h - hk)) > 6:
                self.s.log("retning afviger", round(self.h, 1), round(hk, 1))
        else:
            self.h = hk
        return True

    # ---- udslag
    def fejl(self, m):
        """Udslag, der mangler, foer sigtet staar paa midten af m. -> (x, y) i udslag"""
        ox, oy = m.mid or (0., m.afst * self.forhold)
        if m.pil is not None and m.set == self.sidst:
            x, y = m.pil[0] + ox, m.pil[1] + oy
            if abs(x) < 200:
                return x * m.k, y * m.k
            return U * math.radians(rem(midtfor(m.r) - m.h)) + ox * m.k, y * m.k
        dx = U * math.radians(rem(midtfor(m.r) - self.h - m.dh)) + ox * m.k
        v = m.vh
        if v is None:
            andre = [q.vh for q in self.m if q.vh is not None and q.slags == m.slags]
            v = float(np.mean(andre)) if andre else self.v
        return dx, v - self.v

    def flyt(self, ex, ey, q=1.):
        g = self.g
        felter = []
        for m in self.m:
            if m.staar and m.skudt is None and not m.fri:
                felter.append(self.fejl(m))
        seq, S = g.v.plan_v(ex, ey, 1., felter, q)
        if not seq:
            return 0
        t0 = max(now() + .001, g.fri, g.slut)
        self.s.log("sigt", round(ex, 1), round(ey, 1), len(seq), round(S))
        g.slut = self.s.spil(seq, t0=t0)
        self.h += math.degrees(ex / U)
        self.v += ey
        self.sidst = None
        return len(seq)

    def billede(self, ekstra=0.):
        g = self.g
        f = self.s.billede(max(g.slut + SET, g.skudtid + g.v.ro) + ekstra)
        self.sidst = self.s.t
        self.se(f, self.s.t)
        return f

    # ---- skud
    def en(self, m):
        """Ret ind efter pilen og den synlige roede midte."""
        s, g = self.s, self.g
        foer = None
        taet = 0                # billeder, hvor sigtet stod paa det ventede sted, men midten ikke var synlig
        for n in range(9):
            if not m.staar:
                return False
            ex, ey = self.fejl(m)
            e = math.hypot(ex, ey)
            ses = self.sidst is not None and m.set == self.sidst
            midt = ses and m.midset == self.sidst
            s.log("mod", m.nr, round(ex, 1), round(ey, 1), "midt" if midt else "pil" if ses else "kort",
                  m.mid and [round(v, 1) for v in m.mid], *([round(m.q, 2)] if m.q != 1 else []))
            if foer and ses:
                # Kom sigtet meget kortere eller laengere end ventet?
                a, b = foer
                d = math.hypot(a, b)
                if 14 < d < 90:
                    kom = ((a - ex) * a + (b - ey) * b) / (d * d)
                    if kom < .62:
                        m.q = min(3.6, m.q / max(kom, .25))
                        s.log("holdt fast", m.nr, round(kom, 2), round(m.q, 2))
                    elif kom > 1.3 and m.q > 1:
                        m.q = max(1., m.q / kom)
                    elif kom > 1.3:
                        m.fri = True
                        s.log("uden bremse", m.nr, round(kom, 2))
            moden = self.sidst is not None and self.sidst > g.skudtid + g.v.sikker
            klar = midt and moden and e < (34 if m.q == 1 else 60)
            if ses and not midt and e < 14:
                taet += 1
                if m.mid and m.mv <= .15 or taet == 2:
                    m.mid = None        # den gamle maaling kan vaere fra en anden skive
                if taet >= 3:
                    s.log("ingen midte", m.nr)
                    return False
            self.flyt(ex, ey, m.q if e < 90 else 1.)
            if klar:
                g.skyd()
                m.skudt = g.skudtid
                m.skud += 1
                m.q = 1.
                s.log("skudt", self.navn, m.nr, round(ex, 1), round(ey, 1), "" if midt else "uden synlig midte")
                return True
            foer = (ex, ey) if ses else None
            # Er maalingen for taet paa sidste skud, ventes der, til den naeste kan bruges
            self.billede(max(0., g.skudtid + g.v.sikker - max(g.slut + SET, g.skudtid + g.v.ro)) if ses else 0.)
            # Wait out late frames captured while the camera was moving.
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

    def naeste(self):
        k = [(self.m[i].tur, j, self.m[i]) for j, i in enumerate(self.orden)
             if self.m[i].staar and self.m[i].skudt is None and self.m[i].skud < 5 and self.m[i].tur < 4]
        return min(k, key=lambda q: q[:2])[2] if k else None

    def klar(self, timeout):
        """Vent, til figuren sigter, og pilene staar stille."""
        s = self.s
        hist, slut, t0 = [], now() + timeout, None
        self.h = None
        while now() < slut:
            f = s.billede()
            if not sigter(f):
                hist, t0 = [], None
                continue
            t0 = t0 or s.t
            c = [q[:2] for q in pletter.pile(f)]
            hk = kompas(f)
            for t, k, h in hist:
                if s.t - t >= .055 and s.t - t0 > .10 and len(k) == len(c) >= 1 and \
                        None not in (h, hk) and abs(rem(h - hk)) < .4 and all(
                        abs(a[0] - b[0]) < 1.8 and abs(a[1] - b[1]) < 1.8 for a, b in zip(c, k)):
                    if not self.se(f, s.t) or not self.np:
                        break
                    self.sidst = s.t
                    s.log("klar", self.navn, round(s.t - t0, 3), "plads", None if self.p is None else [round(float(v)) for v in self.p],
                          "retning", self.h and round(self.h, 1),
                          [[m.nr, m.staar, round(m.pil[0]) if m.pil else None, m.mid and round(m.mid[1]), round(m.afst)] for m in self.m])
                    return f
            hist = (hist + [(s.t, c, hk)])[-8:]
        return None

    def koer(self, timeout=12., laas=False, ud=None, haev=0.):
        """Skyd alle skiver. ud: drej mod denne retning, mens det sidste skud bekraeftes paa kortet."""
        s, g = self.s, self.g
        slut = now() + timeout
        if self.h is None:
            raise RuntimeError(f"No compass at {self.navn}")
        for m in self.m:
            if laas and m.set == self.sidst and m.pil and abs(m.pil[0] + (m.mid[0] if m.mid else 0)) < 3.5:
                m.q = 3.
        confirmed = False
        while now() < slut:
            m = self.naeste()
            if m:
                if not self.en(m) and m.staar:
                    m.tur += 1
                continue
            if any(not target.skud for target in self.m):
                raise RuntimeError(f"Unconfirmed targets at {self.navn}")
            # Alle er skudt. Drej mod naeste loeb, mens kortet viser, om nogen staar endnu
            if ud is not None:
                dx = U * math.radians(rem(ud - self.h))
                seq, S = g.v.plan_v(dx, -U * math.radians(haev), 1., ())
                if seq:
                    g.slut = s.spil(seq, t0=max(now() + .001, g.fri, g.slut))
                    self.h += math.degrees(dx / U)
                    self.v -= U * math.radians(haev)
                    haev = 0.
            sene = max((m.skudt for m in self.m if m.skudt), default=0.)
            f = s.billede(sene + SKUD + .115)
            staar = None
            for _ in range(4):
                h = kompas(f)
                if h is not None:
                    for q in self.m:
                        q.prik = 0.
                    self.prikker(f, s.t, h)
                    staar = [q for q in self.m if q.prik == s.t]
                    if not staar:
                        break
                f = s.billede()
            if staar is None:
                raise RuntimeError(f"Cannot confirm departure at {self.navn}")
            if not staar:
                confirmed = True
                for q in self.m:
                    q.staar = False
                break
            s.log("staar endnu", self.navn, [q.nr for q in staar])
            for q in self.m:
                q.staar = q in staar
                if q.staar:
                    q.skudt = None
            if not any(q.skud < 5 for q in staar):
                break
            self.sidst = None
            self.h = kompas(s.billede(g.slut + SET)) or self.h
        if not confirmed:
            raise RuntimeError(f"Unconfirmed departure at {self.navn}")
        n = sum(not m.staar and m.skud > 0 for m in self.m)
        s.log("slut", self.navn, n, "af", len(self.m), "skud", [m.skud for m in self.m])
        return n
