"""Post 01: fire papskiver og hjulet med fem cirkler, i kikkert."""
import math

from . import kikkert
from . import hjulet
import numpy as np
from .gl import P, now
from .kompas import north, angle
from .kompasloeb import Loeb
from .sigte import KIKKERT, Sigte, SET, SKUD

FRI = 10 * 57.3 / 770       # fri kameravisning: billedpunkter -> kikkertmodellens enheder


def loeb(s, f, L2=2.15):
    """Loeb til bordet, tag riflen undervejs og drej mod de hoejre skiver, saa kikkerten aabner paa dem."""
    h0 = -angle(north(f))
    l = Loeb(s)
    s.log("loeb01", round(h0, 1))
    return l.koer([(0., h0 - 7, 1.), (.5, h0 - 8.5, 1.), (1.2, h0 - 9.5, 1.)],
                  [(1.42, 71., 5.)],
                  [(.08, "l3", .082), (1.49, "l1", .082), (L2, "l2", 0)], slut=2.19)


def aaben(f):
    """Kikkerten er aaben, naar den tykke vandrette sigtelinje er moerkere end omgivelserne i begge sider."""
    g = f[330:392].max(2).astype(np.float32)
    for a, b in ((205, 305), (975, 1075)):
        if (g[28:33, a:b].mean() + 1) / (min(g[4:18, a:b].mean(), g[44:58, a:b].mean()) + 1) > .74:
            return False
    return True

def vent_skive(s, slags, kasse, timeout, graense, fra=0., ens=7.):
    """Vent paa en skive i kassen (x0,y0,x1,y1), set ens i to billeder. -> (x, y, tid) eller None."""
    slut = now() + timeout
    foer = None
    while now() < slut:
        f = s.billede(fra)
        c = [q for q in kikkert.find(f, slags, antal=4, graense=graense)
             if kasse[0] <= q[1] <= kasse[2] and kasse[1] <= q[2] <= kasse[3]]
        if c:
            _, x, y = c[0]
            if foer and math.dist(foer, (x, y)) < ens:
                return x, y, s.t
            foer = x, y
        else:
            foer = None
    return None


def skiven(s, g, slags, x, y, t, tol):
    """Flyt sigtet til skiven, maal igen og skyd."""
    for n in range(4):
        rx, ry = g.rekyl(t)
        ex, ey = x - rx - 640, y - ry - 360
        k = g.flyt(ex, ey)
        # En lille rettelse er sikker nok til at skyde straks
        if math.hypot(ex, ey) < 95 and (abs(ex) * .05 + 2 < tol[0] and abs(ey) * .05 + 2 < tol[1]):
            break
        q = None
        f = s.billede(g.slut + SET)
        for _ in range(6):
            c = [p for p in kikkert.find(f, slags, antal=5, graense=.12) if math.dist(p[1:], (640, 360)) < 170]
            if c:
                q = min(c, key=lambda p: math.dist(p[1:], (640, 360)))
                break
            f = s.billede()
        if q is None:
            s.log("mistet", slags)
            return False
        x, y, t = q[1], q[2], s.t
        s.log("maalt", slags, round(x - 640, 1), round(y - 360, 1), q[0])
    g.skyd()
    s.log("skudt", slags)
    return True


def hjul(s, g, gaet):
    """Skyd de fem cirkler i raekkefoelgen 0,1,2,3,4. gaet = navets forventede plads paa skaermen."""
    S = [0, 1, 2, 3, 4]
    th, om = 0., 0.
    nav = gaet
    f = s.billede(g.slut + SET)
    tid = s.t
    r = None
    for _ in range(25):
        fund = [q for q in kikkert.find(f, "hjul", graense=.24)]
        r = hjulet.tilpas(fund, S, 0., nav) if len(fund) >= 3 else None
        if r and r[2] >= 3:
            break
        f = s.billede()
    if not r or r[2] < 3:
        s.log("intet hjul", [tuple(round(v, 2) for v in q) for q in kikkert.find(f, "hjul", graense=.15)])
        return False
    rx, ry = g.rekyl(s.t)
    nav, th, tid = (r[0][0] - rx, r[0][1] - ry), r[1], s.t
    s.log("nav", round(nav[0]), round(nav[1]), round(math.degrees(th), 1), r[2])
    faldet = None         # (cirkel, tidspunkt hvor skuddet ses)

    def tilstand(t):
        """Vinkel og fart til billedtiden t. Cirklen regnes for vaek, fra skuddet ses."""
        S1, a, b, c = list(S), th, om, tid
        if faldet and faldet[1] < t:
            if faldet[1] > c:
                a, b = hjulet.frem(S1, a, b, faldet[1] - c)
                c = faldet[1]
            S1 = [i for i in S1 if i != faldet[0]]
        return hjulet.frem(S1, a, b, t - c)

    for i in (0, 1, 2, 3, 4):
        skudt = False
        for n in range(5):
            # Hvor er cirklen, naar kuglen rammer? Regn bevaegelsens laengde med.
            start = max(now() + .002, g.fri)
            k = 3
            for _ in range(3):
                T = max(start + k * P - P, g.skudtid + g.v.interval) + SKUD
                a, b = tilstand(T)
                x, y = hjulet.sted(i, a, nav)
                k = len(g.v.plan(x - 640, y - 360)[0])
            ex, ey = x - 640, y - 360
            g.flyt(ex, ey)
            nav = (nav[0] - ex, nav[1] - ey)
            if math.hypot(ex, ey) < 60 and (n or i == 0):
                skudt = True
                break
            # Maal igen, naar kameraet staar stille
            f = s.billede(g.slut + SET)
            for _ in range(5):
                t = s.t
                a, b = tilstand(t)
                rx, ry = g.rekyl(t)
                S1 = [j for j in S if not (faldet and j == faldet[0] and faldet[1] < t + .05)]
                fund = [q for q in kikkert.find(f, "hjul", graense=.24)]
                r = hjulet.tilpas(fund, S1, a, (nav[0] + rx, nav[1] + ry)) if fund else None
                if r and (r[2] >= 2 or len(S1) == 1) and abs(r[1] - a) < .6:
                    break
                r = None
                f = s.billede()
            if r is None:
                s.log("hjul uklart", i, len(fund))
                continue
            if faldet and faldet[1] < t:
                S = [j for j in S if j != faldet[0]]
                faldet = None
            dt = max(.05, t - tid)
            om = b + .35 * (r[1] - a) / dt
            th = a + .8 * (r[1] - a)
            tid = t
            ny = (r[0][0] - rx, r[0][1] - ry)
            s.log("hjul", i, "nav", round(ny[0]), round(ny[1]), "model", round(nav[0]), round(nav[1]),
                  "th", round(math.degrees(a), 1), round(math.degrees(r[1]), 1), "om", round(om, 2), r[2])
            nav = ny
        if not skudt:
            return None
        g.skyd()
        s.log("skudt hjul", i)
        if faldet:
            a, b = hjulet.frem(S, th, om, max(0., faldet[1] - tid))
            th, om, tid = a, b, max(tid, faldet[1])
            S = [j for j in S if j != faldet[0]]
        faldet = (i, g.skudtid + SKUD)
    return nav


def sted(s, g, navn, q):
    """Log skivens plads i forhold til, hvor kikkerten aabnede."""
    s.log("plads", navn, round(g.pos[0] + q[0] - 640), round(g.pos[1] + q[1] - 360))


# Pladser set fra bordet i forhold til forreste hoejre bullseye (billedpunkter i kikkert)
# Middel af de maalte pladser.
BH, NAV, FV, BV = (-288, -82), (-1522, -73), (-2370, 45), (-2520, -80)
ALT = (170, 60, 1110, 660)
# Den forreste skive er stadig paa vej ned, naar den bageste findes. Feltet holder den ude
FELT = dict(BH=(520, 245, 760, 470), FV=(380, 200, 900, 520), BV=(410, 250, 870, 465))


def spil(s, f):
    t0 = loeb(s, f)
    g = Sigte(s, KIKKERT)
    h, f1 = None, None
    while now() < t0 + 3.6:
        f1 = s.billede()
        n = north(f1)
        if n:
            h = -angle(n)
        if s.t > t0 + 2.15 + .36 and aaben(f1):
            break
    else:
        return False
    s.log("retning", h)
    s.log("kikkert aaben", round(s.t - t0, 3))
    q = vent_skive(s, "for_", (170, 60, 1110, 660), .25, .24)
    if q is None and h is not None:
        g.flyt((70.2 - h) * 56.5, 0)
        q = vent_skive(s, "for_", (170, 60, 1110, 660), .6, .24, fra=g.slut + SET)
    if q is None:
        s.log("ingen forreste hoejre"); return False
    sted(s, g, "FH", q)
    fh = q[0] - 640 + g.pos[0], q[1] - 360 + g.pos[1]
    if not skiven(s, g, "for_", q[0], q[1], q[2], (16, 26)):
        return False

    def til(p, dx=0, dy=0):
        g.flyt(fh[0] + p[0] + dx - g.pos[0], fh[1] + p[1] + dy - g.pos[1])

    def tag(navn, slags, p, tol, fald):
        """Find og skyd papskiven ved p. Slipper den ud af syne, proeves der en gang til."""
        for n in range(2):
            til(p)
            q = vent_skive(s, slags, ALT if n else FELT[navn], .8, .24,
                           fra=max(g.slut + SET, g.skudtid + SKUD + .12 if fald else 0.))
            if q:
                sted(s, g, navn, q)
                if skiven(s, g, slags, q[0], q[1], q[2], tol):
                    return True
        s.log("opgivet", navn)
        return False

    if not tag("BH", "bag", BH, (9, 16), True):
        return False
    til(NAV, 0, -118)
    nav = hjul(s, g, (640, 478))
    if not nav:
        return False
    sted(s, g, "NAV", nav)
    if not tag("FV", "for_", FV, (16, 26), False):
        return False
    if not tag("BV", "bag", BV, (9, 16), True):
        return False
    s.log("slut01", round(now() - t0, 2))
    return True
