"""One Zombie Master attempt with a shotgun and visual group tracking."""
from concurrent.futures import ThreadPoolExecutor
import itertools
import math

import numpy as np

import lokale_filer as local
from . import zfigur
from .camera import drej_til, rem
from .gl import P, now
from .readers import References as ZombieReferences
from .sigte import Sigte
from .spil import Attempt, C, Finished, Jagt, K, LAG, RET, RIFFEL, Spor, navn_, start as restart
from .zhagl import HModel, ShotgunView


class References(ZombieReferences):
    def __init__(self, root=None, packs=None):
        try:
            super().__init__(root or local.REFS / "zombie_master", packs)
        except ValueError as exc:
            if "Zombie Advanced" not in str(exc):
                raise
            raise ValueError("Check Zombie Master title, COMPLETE and Restart") from exc
        # The Advanced title extends into both side margins of the Master label.
        title = self.labels[0]
        if (min(title[:, 2:11].sum(), title[:, 153:162].sum()) > 30 or
                min(title[:, 13:20].sum(), title[:, 144:151].sum()) < 25):
            raise ValueError("Use a clear ZOMBIE - MASTER COMPLETE reference")
        self.model = HModel()
        self.view = ShotgunView(self.view)


def start(s, g, r):
    if s.vent(s.refs.menu, 1.5) is None:
        raise RuntimeError("Expected ZOMBIE - MASTER COMPLETE with Restart")
    # Set the vertical camera angle before looking for north.
    for y, hold, settle in ((1, 1.6, .35), (-1, .6, .5)):
        s.stick("right", 0, y)
        s.sov(hold)
        s.stick("right", 0, 0)
        s.sov(settle)
    for _ in range(9):
        f = s.billede(now())
        if not s.refs.menu(f):
            raise RuntimeError("Restart is no longer visible")
        h = s.refs.heading(f)
        if h is not None:
            break
        s.stick("right", 1, 0)
        s.sov(.12)
        s.stick("right", 0, 0)
        s.sov(.35)
    if h is None:
        raise RuntimeError("Minimap N not found")
    if abs(rem(RET - h)) > 3:
        turn = drej_til(s, RET)
        if turn is None:
            raise RuntimeError("Lost compass before restart")
        s.sov(.3)
        # Camera inertia can carry the last in-motion heading past the target.
        settled = s.refs.heading(s.billede(now()))
        if settled is None or abs(rem(RET - settled)) > 8:
            raise RuntimeError("Cannot face the Zombie range before restart")
    # Check Restart again, nudge the camera, press Cross once and align using L2.
    try:
        return restart(s, g, r)
    except RuntimeError as exc:
        if "ZOMBIE - ADVANCED" not in str(exc):
            raise
        raise RuntimeError("Expected ZOMBIE - MASTER COMPLETE with Restart") from exc


PX = {1.6: .079, 1.58: .079, 1.52: .066, 1.5: .066, 1.48: .066, 1.42: .045, 1.4: .045, 1.36: .045, 1.25: .02, 1.24: .02, 1.06: .028, 1.07: .028,
           1.12: .079, 1.1: .079, 1.05: .066, 1.03: .066, .99: .045, .97: .045, 1.: .045, .88: .02, .87: .02, .74: .028, .69: .028, .64: .03}
HREKYL = [(.205, 0, 0), (.235, 0, -21), (.28, 0, -27), (.33, 8.5, -27), (.39, 9, -24), (.44, 9, -19.5), (.48, 8.5, -11), (.52, 8.5, -3), (.56, 7, 8), (.60, 4, 14),
          (.635, 0, 16), (.66, 0, 14), (.70, 0, 9.5), (.75, 0, 4), (.80, 0, .3), (.84, 0, 0)]        # maalt paa 10 skud
RO = .80                        # saa laenge efter et skud er sigtet i ro igen
PX.update({1.02: .03, 1.01: .057})
KLAR = .58                                # saa laenge efter et tryk peger gevaeret igen, hvor det skal
LADET = 2.6
TAG = 1478                                # varevognens tag
# (navn, hvor der ventes, antal, steder der kan staa skjult)
GR = [("1", 760, 4, ()), ("2", 590, 4, (445,)), ("3", 900, 3, ()), ("4", 1090, 2, (TAG,)), ("5", 770, 4, ()), ("5k", 790, 1, ()), ("6", 610, 4, (504,)),
      ("7", 900, 5, (TAG,)), ("7k", 980, 1, ()), ("8", 930, 6, (TAG, 515)), ("9", 930, 5, (1150,)), ("10", 860, 6, (600, 1120)), ("11", 860, 5, (600, 1120)),
      ("12", 860, 5, (600, 1120))]


def hrekyl(d):
    if not HREKYL[0][0] < d < HREKYL[-1][0]:
        return 0., 0.
    T = [a[0] for a in HREKYL]
    return float(np.interp(d, T, [a[1] for a in HREKYL])), float(np.interp(d, T, [a[2] for a in HREKYL]))


def ramt(d):
    """Sandsynligheden for, at en zombie d punkter fra sigtet falder"""
    return 1. if d < 28 else max(0., 1 - (d - 28) / 34)


def godt(d):
    if d.n == "H":
        return 770 < d.x < 865 and d.r > .50
    if d.n == "I":
        return 985 < d.x < 1045 and d.r > .6
    if 1440 < d.x < 1512 and 336 < d.y < 360:
        return d.r > .37
    return d.r > (.62 if d.s not in (1.25, 1.24, .88, .87) else .7) and d.x < 1400


def lag_(n, s):
    """Hvor langt vaek figuren staar (0 = lige bag containeren ... 3 = naermest)"""
    q = s * (.7 if n in "ABF" else 1.)
    return 5 if n in "HI" else 0 if q < .8 else 4 if q < .92 else 1 if q < 1.015 else 2 if q < 1.075 else 3


class Mester(Jagt):
    def __init__(self, s, g):
        super().__init__(s, g)
        self.mag = 12

    def se(self, fra=0., figurer=True):
        if not super().se(fra, figurer):
            return False
        if figurer:
            self.D = [d for d in self.D if godt(d)]
        return True

    def hoved(self, z, t):
        return z.ved(t), z.y + 3 * z.s

    def grund(self):
        """Vinklen, sigtet staar i, naar rekylen er faldet til ro"""
        ex, ey = hrekyl(self.t - self.g.skudtid)
        return [self.vs[0] - ex / K, self.vs[1] - ey / K]

    def til(self, sted, frit=False):
        """Drej mod stedet (en funktion af tiden -> x, y). Virkningen af smaa udslag laeres undervejs"""
        v0 = self.grund()
        sx, sy = self.M.hjem((640, 360), v0)
        x, y = sted(self.t)
        L = math.hypot(x - sx, y - sy)
        x, y = sted(max(now() + .28 + L / 1400, self.g.skudtid + RO + LAG))
        v = self.M.sigt_paa((x, y), v0)
        L = math.hypot(x - sx, y - sy)
        naer = min([abs(sx - z.ved(self.t)) for z in self.S if self.t - z.O[-1][0] < 1.2] or [999.])     # staar sigtet paa en zombie, bremses det
        if frit or L > 95 or naer > 45 and L > 45:
            f, self.foer = 1 / (1 + .03 * min(1.3, L / 300)), None
        else:
            f = 1 / (self.q if L < 32 else .5 + .5 * self.q)
        ax, ay = (v[0] - v0[0]) * K / C * f, (v[1] - v0[1]) * K / C
        if not frit and L <= 95 and not (naer > 45 and L > 45):
            ay *= min(f, 1.5)
            self.foer = v0, ax, ay, f, L
        n = self.g.drej(ax, ay)
        self.vs = [self.vs[0] + v[0] - v0[0], self.vs[1] + v[1] - v0[1]]
        return n

    q = .5
    foer = None

    def laer(self):
        f, self.foer = self.foer, None
        if f is None or not 5 < f[4] <= 32:
            return
        v = self.grund()
        n = f[1] ** 2 + f[2] ** 2
        w = ((v[0] - f[0][0]) * f[1] + (v[1] - f[0][1]) * f[2]) * K / C / max(n, 1e-6)
        self.q = max(.35, min(1., .6 * self.q + .4 * w))

    def opdater(self):
        sx = self.sigt()[0]
        brugt = set()
        for d in self.D:
            q = PX.get(d.s, .02)
            X = (d.x - q * sx) / (1 - q)
            K_ = [z for z in self.S if z.id not in brugt and lag_(z.n, z.s) == lag_(d.n, d.s) and self.t - z.O[-1][0] < 1.8
                  and abs(X - z.ved(self.t)) < (18 if z.n == d.n else 12) and abs(d.y - z.y) < 14]
            if K_:
                z = min(K_, key=lambda z: abs(X - z.ved(self.t)))
                z.ny(d, X, self.t)
            else:
                z = Spor(d, X, self.t)
                z.d = d
                self.S.append(z)
                self.s.log("ny", self.u, navn_(z), round(d.r, 2))
            brugt.add(z.id)

    def kandidater(self):
        ud = []
        for z in self.S:
            a = self.t - z.O[-1][0]
            if z.doed > 0:
                if self.t < z.doed + .80 or z.O[-1][0] < z.doed + .75:
                    continue
                self.s.log("staar endnu", navn_(z))
                z.doed, z.ned = -9., False
            if a > (.28 if self.synlig(z.ved(self.t), z.y) else 2.5) or self.t - z.foerst > 5.2 and a > .1:
                continue
            ud.append(z)
        return ud

    def vaerdi(self, Z, t, x, y):
        return sum(ramt(math.hypot(x - self.hoved(z, t)[0], y - self.hoved(z, t)[1])) for z in Z)

    def bedste(self, Z, t, sx, sy):
        P_ = [self.hoved(z, t) for z in Z]
        S_ = list(P_) + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in itertools.combinations(P_, 2) if abs(a[0] - b[0]) < 90]
        ud = None
        for x, y in S_:
            w = self.vaerdi(Z, t, x, y)
            v = w - math.hypot(x - sx, y - sy) / 800
            if ud is None or v > ud[0]:
                ud = v, w, x, y
        return ud

    def lad(self, hvorfor):
        s = self.s
        s.log("lad", self.mag, hvorfor, self.u)
        s.tryk("square")
        self.lader = now()
        self.mag = 12


def shot_ready(r, targets, t):
    """Use a fresh measurement, even when the stream outpaces processing."""
    if r.last_clock is None or not 0 <= t - r.t <= .30:
        return False
    elapsed = t - r.last_clock
    return (0 <= elapsed <= 4.5 and r.u - elapsed >= .15
            and any(z.O[-1][0] == r.t for z in targets))


def mester(s, g, r, t0):
    i, k, fase, siden, set_sidst, nr, vaek = 0, 0, "vent", now(), now(), 0, 0
    skal = []                                        # skjulte steder, der endnu ikke er set efter i denne gruppe

    def naeste():
        nonlocal i, k, fase, siden, skal
        i, k, fase, siden = min(i + 1, len(GR) - 1), 0, "vent", now()
        skal = []
        s.log("gruppe", GR[i][0], r.u, "mag", r.mag)
    r.til(lambda t: (GR[0][1], 397), True)
    while now() - t0 < 90:
        if not r.se():
            vaek += 1
            if vaek > 4:
                # Wait for the result without searching beyond the end of the round.
                break
            continue
        vaek = 0
        if r.last_clock is None:
            if now() - t0 > 11:
                raise RuntimeError("No readable running clock")
            continue
        elapsed = now() - r.last_clock
        if r.u - elapsed < .15 or elapsed > 4.5:
            break
        r.laer()
        r.opdater()
        r.aflaes()
        Z = r.kandidater()
        sx, sy = r.M.hjem((640, 360), r.grund())
        s.log("se", r.u, GR[i][0], k, fase[0], round(sx), round(sy), r.tavle, str(r.D))
        lader = now() < r.lader + LADET
        if not Z:
            if fase == "gang":
                if now() - g.skudtid < .30:
                    continue
                if r.mag <= 7 and not lader:
                    r.lad("pause")
                    lader = True
                if k < GR[i][2] and skal:            # der kan staa en tilbage et sted, der ikke ses herfra
                    x = skal.pop(0)
                    if not r.synlig(x, 396 if x != TAG else 348):
                        s.log("se efter", x)
                        r.til(lambda t: (x, 397), True)
                    continue
                if now() - set_sidst > .35 or k >= GR[i][2]:
                    naeste()
                    r.til(lambda t: (GR[i][1], 397), True)
                continue
            x = GR[i][1]
            d = now() - siden
            if d > 2.9:
                x = (620, x, 1180, x)[int((d - 2.9) / .75) % 4]
            if abs(x - sx) > 45 or abs(sy - 397) > 25:
                r.til(lambda t: (x, 397), True)
            continue
        set_sidst = now()
        if fase == "vent":
            fase, skal = "gang", list(GR[i][3])
        if r.mag < 1 and not lader:
            r.lad("tom")
            lader = True
        tid = max(now() + LAG + .015, g.skudtid + KLAR + LAG, r.lader + LADET + LAG)
        her = r.vaerdi(Z, tid, sx, sy)
        v, w, x, y = r.bedste(Z, tid, sx, sy)
        L = math.hypot(x - sx, y - sy)
        if her < .9 or w - her > .3 and L > 12:
            r.til(lambda t: r.bedste(Z, t, sx, sy)[2:], False)
            continue
        if now() < max(g.skudtid + KLAR, r.lader + LADET) - .02:
            continue
        M_ = [z for z in Z if ramt(math.hypot(sx - r.hoved(z, tid)[0], sy - r.hoved(z, tid)[1])) > .25]
        # A remembered position can guide the camera. Require a current detection to fire.
        if not shot_ready(r, M_, now()):
            continue
        nr += 1
        s.log("skyd", nr, r.u, GR[i][0], [navn_(z) for z in M_], "fejl", round(x - sx, 1), round(y - sy, 1), "v", round(her, 2), "mag", r.mag, r.tavle, "efter", round(now() - g.skudtid, 2) if nr > 1 else None)
        g.skyd(hold=2)
        s.til(g.skudtid + 2 * P + .0005)
        g.fri = g.skudtid + .07
        r.mag -= 1
        k += len(M_)
        for z in M_:
            z.doed = now()
            z.ned = True


def run(client, refs):
    with ThreadPoolExecutor(max_workers=12) as pool, Attempt(client, refs) as s:
        s.pool = pool
        # The input model is shared. Shotgun recoil and reload timing are applied above.
        g = Sigte(s, RIFFEL)
        r = Mester(s, g)
        try:
            t0 = start(s, g, r)
            mester(s, g, r, t0)
        except Finished:
            pass
        finally:
            s.armed = False
            s.op("r2")
            s.op("l2")
        if r.last_clock is None or s.vent(refs.menu, 3.0) is None:
            raise RuntimeError("No confirmed new Zombie Master result")
        return True
