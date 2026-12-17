"""One Zombie Advanced attempt. Start on COMPLETE with Restart available."""
from concurrent.futures import ThreadPoolExecutor
import math

import numpy as np

from . import zfigur
from .camera import drej_til, rem
from .counters import point, ur
from .gl import P, Spil, now
from .readers import References
from .revolver import Revolver as StickModel
from .sigte import PISTOL, SET, Sigte
from .zbane import K


class Finished(Exception):
    """Stop input when the result replaces the targets."""


class Attempt(Spil):
    armed = False

    def billede(self, efter=0.):
        f = super().billede(efter)
        if self.armed and self.refs.menu(f):
            raise Finished
        return f


C = 1.285                       # hjem-punkter pr. enhed udslag
RET = 88.                       # kompasretning mod containeren
PX = {1.33: .057, 1.: .057, .9: .05, .8: .03, .75: .026, .74: .026, .73: .009, .72: .026, .64: .04, .56: .012, .53: .009, .51: .009}
RIFFEL = StickModel("riffel", PISTOL.loft, PISTOL.trin, 720., .10, [(.0, 0, 0), (.01, 0, 0), (.02, 0, 0), (.03, 0, 0)], None)


class Runde:
    def __init__(self, s, g):
        self.s, self.g = s, g
        self.M, self.KV = s.refs.model, s.refs.view
        self.vs = None
        self.u = self.last_clock = None
        self.D = []
        self.t = 0.
        self.first_read = None

    def clock(self, value):
        """Require two distinct, decreasing readings from an aligned view."""
        if value is None or not 0 <= value <= 75:
            return
        if self.last_clock is None:
            if self.first_read is None or self.t - self.first_read[0] > 4.5:
                self.first_read = self.t, value
                return
            previous, remaining = self.first_read
        else:
            previous, remaining = self.last_clock, self.u
        elapsed = self.t - previous
        if elapsed <= 0 or value >= remaining or abs(remaining - value - elapsed) > .4:
            if self.last_clock is None and value != remaining:
                self.first_read = self.t, value
            return
        self.last_clock, self.u = self.t, value

    def se(self, fra=0., figurer=True):
        """Naeste rolige billede: vinkel, ur, point og figurer"""
        s = self.s
        f = s.billede(max(fra, self.g.slut + SET))
        self.t = s.t
        v, r = self.KV.vinkel(f, self.M, self.vs) if self.vs is not None else self.KV.vinkel(f, self.M)
        self.f = f
        if v is None:
            s.log("ingen vinkel", r)
            return False
        self.vs = v
        self.clock(ur(f, s.refs.clock))
        if figurer:
            p, q, m = zfigur.udfold(f, v, self.M)
            self.D = zfigur.find(p, q, m, s.refs.templates, s.pool)
        return True

    def sigt(self):
        return self.M.hjem((640, 360), self.vs)

    def hen(self, x, y, s=None):
        """Drej sigtet hen paa hjem-punktet (x, y); s = figurens stoerrelse (naere figurer flytter sig i forhold til kulissen)"""
        if s is not None:
            x = x + PX.get(s, .01) * (x - self.sigt()[0])
        v = self.M.sigt_paa((x, y), self.vs)
        ax, ay = (v[0] - self.vs[0]) * K / C, (v[1] - self.vs[1]) * K / C
        n = self.g.drej(ax, ay)
        self.vs = list(v)
        return n


def find_vinkel(s, g, r):
    """Find vinklen uden gaet. Ser kameraet for lavt (det goer det efter en runde), loeftes det trin for trin"""
    for n in range(9):
        r.vs = None
        if r.se(figurer=False):
            return True
        g.drej(0, (-100, -100, -100, 240, 100, 100, -340, -100, -100)[n])
    return False


def start(s, g, r):
    if s.vent(s.refs.menu, 1.5) is None:
        raise RuntimeError("Expected ZOMBIE - ADVANCED COMPLETE with Restart")
    s.stick("right", .5, 0)
    s.sov(.1)
    s.stick("right", 0, 0)
    s.sov(1.1)
    if not s.refs.menu(s.billede(now())):
        raise RuntimeError("Restart is no longer visible")
    s.tryk("cross")
    t0 = now()
    s.sov(2.2)
    if s.refs.menu(s.billede(now())):
        raise RuntimeError("Restart did not leave the results screen")
    s.armed = True
    h = None
    while now() - t0 < 7:
        h = s.refs.heading(s.billede(now()))
        if h is not None:
            break
        s.sov(.08)
    s.log("kompas", h, "t", round(now() - t0, 2))
    if h is None:
        raise RuntimeError("Minimap N not found")
    if abs(rem(RET - h)) > 4:
        heading = drej_til(s, RET)
        if heading is None or abs(rem(RET - heading)) > 8:
            raise RuntimeError("Cannot face the Zombie range")
        s.sov(.2)
    s.ned("l2")
    s.sov(.9)
    if not find_vinkel(s, g, r):
        raise RuntimeError("Cannot locate the Zombie backdrop")
    s.log("vinkel", None if r.vs is None else [round(a * K) for a in r.vs], "sigt", r.vs and [round(a) for a in r.sigt()], "t", round(now() - t0, 2))
    r.hen(690, 398)
    return t0


LAG = .22                       # et tryk til tiden T rammer det, billedet viser til T + LAG
TAKT = .10                      # mellem to skud, naar R2 holdes
LADETID = 2.5
# hvor grupperne staar: (sekunder tilbage fra, til, sigt her imens)
PLAN = [(99, 68.3, 670, 403), (68.3, 61.0, 850, 384), (61.0, 54.3, 1120, 400), (54.3, 44.2, 780, 388), (44.2, 37.4, 650, 402), (37.4, 27.9, 500, 388),
        (27.9, 19.6, 880, 400), (19.6, 12.9, 1195, 395), (12.9, 8.2, 780, 385), (8.2, 0, 620, 440)]
REKYL = [(.195, 0, 0), (.22, 4, 0), (.30, 6.2, -4), (.385, 4, -2.5), (.465, .8, -1), (.50, 0, 0)]     # sigtets udsving efter et skud (hjem-punkter)


def rekyl(d):
    if not REKYL[0][0] < d < REKYL[-1][0]:
        return 0., 0.
    T = [a[0] for a in REKYL]
    return float(np.interp(d, T, [a[1] for a in REKYL])), float(np.interp(d, T, [a[2] for a in REKYL]))


def udfald(a, b, n):
    """Hvad ramte n skud? a, b = (faktor, femtedele, point) foer og efter -> fx 'KH' (krop, hoved), '-' er forbi. None = kan ikke afgoeres"""
    if None in a or None in b:
        return None
    bedst = None
    for m in range(n, 0, -1):
        for k in range(3 ** m):
            L, c, p, q = a[0], a[1], a[2], ""
            if L == 5:
                c = 5
            for i in range(m):
                h = "KH-"[k // 3 ** i % 3]
                q += h
                if h == "-":
                    L, c = max(1, L - 1), 0
                    continue
                p += (25 if h == "K" else 100) * L
                if L < 5:
                    c += 1
                    if c == 5:
                        L, c = L + 1, 0
                if L == 5:
                    c = 5
            if p == b[2] and L == b[0] and (c == b[1] or L == 5):
                if bedst is None or (len(q) == n and len(bedst) < n):
                    bedst = q
    return bedst


class Spor:
    """En figur fulgt over tid. X er pladsen, som den ses, naar sigtet staar paa den (uden forskydning mod kulissen)"""
    nr = 0

    def __init__(self, d, X, t):
        Spor.nr += 1
        self.id, self.n, self.s, self.y, self.O = Spor.nr, d.n, d.s, d.y, [(t, X)]
        self.krop = self.hoved = self.ram = 0
        self.ned = False
        self.doed = -9.             # tidspunkt for sidste skud mod hovedet
        self.q = None               # hvor meget et lille udslag virker paa figuren
        self.foerst = t
        self.sr = d.s * (.75 if d.n in "ABF" else 1.)        # stoerrelse i forhold til den naermeste raekke

    def ny(self, d, X, t):
        self.O.append((t, X))
        self.y += .4 * (d.y - self.y)
        if d.s != self.s and len(self.O) < 4:
            self.s = d.s
        self.d = d

    def v(self):
        O = [o for o in self.O if o[0] > self.O[-1][0] - 1.3]
        if len(O) < 2 or O[-1][0] - O[0][0] < .28:
            return 0.
        a, b = np.polyfit([o[0] - O[-1][0] for o in O], [o[1] for o in O], 1)
        return 0. if abs(a) < 3.5 else max(-60., min(60., float(a)))

    def ved(self, t):
        t1, X1 = self.O[-1]
        return X1 + self.v() * min(t - t1, 1.2)


def navn_(z):
    return f"{z.id}{z.n}{z.s:.2f}({z.O[-1][1]:.0f},{z.y:.0f}) v{z.v():.0f} k{z.krop}"


class Jagt(Runde):
    def __init__(self, s, g):
        super().__init__(s, g)
        self.S, self.E = [], []
        self.mag = 30
        self.lader = -9.
        self.venter = None          # (figur, tid, antal skud, tavlen foer): udfaldet af sidste tryk
        self.tavle = (1, 0, 0)
        self.sidst = 1

    def aflaes(self):
        """Tavlen lige nu; gemmer den, naar alt er laest"""
        b = (*self.s.refs.factor(self.f), point(self.f, self.s.refs.score))
        if None not in b:
            self.tavle = b
        return b

    def skyd(self, z, n, hold):
        self.venter = (z, n, self.tavle)
        self.g.skyd(hold=hold)
        # Service the scheduled release before a video read or template match can block.
        self.s.til(self.g.skudtid + hold * P + .0005)
        self.mag -= n

    def doem(self, vent=True):
        """Udfaldet af sidste tryk, naar tavlen kan vise det"""
        if self.venter is None:
            return None
        z, n, a = self.venter
        T = self.g.skudtid
        if self.t < T + .34 + TAKT * (n - 1):
            return None
        self.venter = None
        b = (*self.s.refs.factor(self.f), point(self.f, self.s.refs.score))
        u = udfald(a, b, n)
        if None not in b:
            self.tavle = b
        self.s.log("udfald", u, navn_(z), a, b)
        if u is None:
            z.ram += n if b[2] is not None and a[2] is not None and b[2] > a[2] else 0
        else:
            z.ram += u.count("K")
            if "H" in u:
                z.ned = True
        if z.ram >= 3:
            z.ned = True
        if z.ned:
            z.doed = T
        return u

    def synlig(self, x, y):
        a, b = self.M.skaerm((x, y), self.vs)
        return 8 < a < 1272 and 8 < b < 712 and zfigur._fri[int(b), int(a)] > 0

    def opdater(self):
        sx = self.sigt()[0]
        brugt = set()
        self.E = [d for d in self.D if d.n == "E"]
        for d in self.D:
            if d.n == "E":
                continue
            X = (d.x - PX.get(d.s, .01) * sx) / (1 - PX.get(d.s, .01))
            K_ = [z for z in self.S if z.id not in brugt and z.n == d.n and .78 < z.s / d.s < 1.28 and self.t - z.O[-1][0] < 1.6 and abs(X - z.ved(self.t)) < 17 and abs(d.y - z.y) < 12]
            if K_:
                z = min(K_, key=lambda z: abs(X - z.ved(self.t)))
                z.ny(d, X, self.t)
            else:
                z = Spor(d, X, self.t)
                z.d = d
                self.S.append(z)
                self.s.log("ny", self.u, navn_(z), d.r)
            brugt.add(z.id)

    def fri_bane(self, z, x, y):
        """Staar den uskyldige i vejen for et skud mod (x, y)?"""
        if z.n == "G":
            return not any(abs(x - e.x) < 15 for e in self.E)
        return not any(abs(x - e.x) < 25 * e.s + 4 and y > e.y - 24 * e.s and z.sr < e.s * 1.1 for e in self.E)

    def kandidater(self):
        ud = []
        for z in self.S:
            a = self.t - z.O[-1][0]
            if z.doed > 0 and (self.t < z.doed + 1.0 or z.O[-1][0] < z.doed + .95):      # skudt ned: kun hvis den stadig staar der
                continue
            if z.doed > 0:
                z.doed, z.ned, z.ram = -9., False, min(z.ram, 2)
                self.s.log("staar endnu", navn_(z))
            if a > (1.1 if z.ram else .5 if self.synlig(z.ved(self.t), z.y) else 3.):
                continue
            if not self.fri_bane(z, z.ved(self.t), z.y):
                continue
            ud.append(z)
        return ud

    def clear_shot(self, z, x, y):
        # Keep older tracks for aiming only. Recheck the predicted impact point.
        return z.O[-1][0] == self.t and self.fri_bane(z, x, y)

    def punkt(self, z, t):
        """Sigtepunkt paa z, som billedet viser den til tiden t -> (x, y, tolerance x, tolerance y, art)"""
        x = z.ved(t)
        if z.krop < 2:
            return x - 2.5, z.y + .72 * zfigur.BRYST[z.n] * z.s, 7.5 * z.sr + 2, 10 * z.sr + 2, "krop"
        fx, fy = zfigur.FACE[z.n]
        return x - .5, z.y + 1.5, max(2.7, .62 * fx * z.s), max(3.4, .6 * fy * z.s), "hoved"

    def flyt(self, z):
        """Drej mod z, med forlaeg og bremse"""
        sx, sy = self.sigt()
        x0, y0, *_ = self.punkt(z, self.t)
        L = math.hypot(x0 - sx, y0 - sy)
        x, y, tx, ty, art = self.punkt(z, now() + .30 + L / 1400)
        ex, ey = x - sx, y - sy
        L = math.hypot(ex, ey)
        if L < 26:
            q = z.q or (.45 if x < 1080 else 1.05)
            fx = fy = 1 / q
        else:
            inde = 14 * z.s if x < 1080 else 0        # det sidste stykke inde paa figuren bremses
            fx = fy = 1 + inde / L
        v = self.M.sigt_paa((x, y), self.vs)
        ax, ay = (v[0] - self.vs[0]) * K / C * fx, (v[1] - self.vs[1]) * K / C * fy
        self.foer = (sx, sy, ex, ey, L, fx, z)
        n = self.g.drej(ax, ay)
        self.vs = [self.vs[0] + ax * C / K / fx, self.vs[1] + ay * C / K / fy]
        return n

    def laer(self):
        """Hvor meget virkede sidste lille udslag?"""
        f = getattr(self, "foer", None)
        self.foer = None
        if f is None or not 3.5 < f[4] < 26:
            return
        sx, sy = self.sigt()
        w = ((sx - f[0]) * f[2] + (sy - f[1]) * f[3]) / f[4] ** 2 / f[5]
        z = f[6]
        w = max(.22, min(1.2, w))
        z.q = w if z.q is None else .5 * (z.q + w)

    def lad(self, hvorfor):
        s = self.s
        s.log("lad", self.mag, hvorfor, self.u)
        s.tryk("square")
        self.lader = now()
        self.mag = 30


def jagt(s, g, r, t0):
    vaek, tom, maal = 0, now(), None
    while now() - t0 < 90:
        if not r.se():
            vaek += 1
            if vaek > 3:
                # Wait without moving the camera while the results overlay fades in.
                break
            continue
        vaek = 0
        if r.last_clock is None:
            if now() - t0 > 10:
                raise RuntimeError("No readable running clock")
            continue
        # Score flashes can cover clock digits for several seconds.
        if r.u - (r.t - r.last_clock) < .25 or r.t - r.last_clock > 4.5:
            break
        r.laer()
        r.opdater()
        if r.venter is None:
            r.aflaes()
        else:
            r.doem()
        Z = r.kandidater()
        sx, sy = r.sigt()
        s.log("se", r.u, round(sx), round(sy), r.tavle, str(r.D))
        lader = now() < r.lader + LADETID
        if not Z:
            maal = None
            if r.mag < 24 and not lader and now() - tom > .25 and r.venter is None:
                r.lad("pause")
            if now() - tom > .12 and r.u is not None:
                P_ = next(((x, y) for a, b, x, y in PLAN if b <= r.u - .5 < a), (800, 400))
                if now() - tom > 2.4:
                    P_ = (P_[0] + (110 if int((now() - tom) / 1.2) % 2 else -60), P_[1])
                if abs(P_[0] - sx) > 45 or abs(P_[1] - sy) > 30:
                    r.hen(*P_)
            continue
        tom = now()
        if r.mag < 2 and not lader:
            r.lad("tom")
            lader = True
        if maal not in Z:
            x0 = min(z.ved(r.t) for z in Z)
            maal = min(Z, key=lambda z: abs(z.ved(r.t) - sx) + 1.5 * abs(z.y - sy) + .35 * (z.ved(r.t) - x0) - 40 * (z.ram > 0))
            s.log("maal", r.u, navn_(maal))
        z = maal
        x, y, tx, ty, art = r.punkt(z, now() + LAG + .02)
        ex, ey = rekyl(r.t - g.skudtid - (TAKT if r.sidst == 2 else 0))
        dx, dy = x - sx + ex, y - sy + ey
        if abs(dx) > tx or abs(dy) > ty:
            r.flyt(z)
            continue
        if lader or not r.clear_shot(z, x, y):
            continue
        if r.venter is not None:                    # sidste tryk er ikke doemt endnu
            if r.venter[0] is z or r.t < g.skudtid + .2:
                continue
            r.venter = None
        s.log("skyd", art, r.u, navn_(z), "fejl", round(dx, 1), round(dy, 1), "mag", r.mag, "q", z.q and round(z.q, 2))
        if art == "krop":
            r.skyd(z, 2, 4)
            r.sidst = 2
            g.fri = g.skudtid + .165
            z.krop += 2
            r.flyt(z)                               # videre til hovedet; staar den ikke laengere, skydes der ikke
        else:
            r.skyd(z, 1, 2)
            r.sidst = 1
            z.hoved += 1


def run(client, refs):
    with ThreadPoolExecutor(max_workers=12) as pool, Attempt(client, refs) as s:
        s.pool = pool
        g = Sigte(s, RIFFEL)
        r = Jagt(s, g)
        try:
            t0 = start(s, g, r)
            jagt(s, g, r, t0)
        except Finished:
            pass
        finally:
            s.armed = False
            s.op("r2")
            s.op("l2")
        if r.last_clock is None or s.vent(refs.menu, 3.0) is None:
            raise RuntimeError("No confirmed new Zombie Advanced result")
        return True
