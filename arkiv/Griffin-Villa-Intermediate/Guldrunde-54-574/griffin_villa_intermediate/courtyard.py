"""Match each target to an arrow and verify the minimap count after firing."""

import cv2 as cv
import numpy as np

from . import tracking as hurtig
from .tracking import Spor
from .vision import kort, pile, crop
from .sigte import Vaaben, PISTOL, BREMS
from .gl import now

rif = Vaaben(
    "rifle",
    PISTOL.loft * 1.23,
    PISTOL.trin * 1.23,
    1050,
    0.26,
    [(0.2, 0, 0), (0.32, 0, 0), (0.48, 0, 0)],
    BREMS,
)
gruppe = [(0, 28), (-2, 23), (4, 36), (3, 27)]
ref = [crop(f"t{i}", 41, 43) for i in range(1, 5)]
skiver = [(460, 184, 8, 61), (531, 207, 5, 39), (640, 245, 0, 18), (920, 181, 6, 54), (959, 247, 0, 20)]
skabeloner = [crop(f"t{i}", 37, 37) for i in range(5, 10)]
ni_sol = crop("t9-sun", 37, 37)
ni_alt = crop("t9-alt", 37, 37)


def flyt(s, dx, dy, pap=True, factor=1):
    seq, _ = rif.plan(dx, dy, felter=[(dx, dy)] if pap else [], q=factor)
    s.log("mod", dx, dy, len(seq))
    end = s.spil(seq)
    return s.billede(end + 0.205)


def lokal(f, x, y, b):
    u, w = max(0, int(x - b - 23)), max(0, int(y - b - 23))
    a = f[w : int(y + b + 24), u : int(x + b + 24)]
    return [
        (u + i, w + j, q)
        for i, j, q in pile(a)
        if q >= 0.78 and abs(i + u - x) <= b and abs(j + w - y) <= b
    ]


def find2(f, n, x, y, radius, reference=None):
    q = []
    for i, j, v1 in lokal(f, x, y, radius):
        if not (50 < i < 1225 and 20 < j < 505):
            continue
        dx, dy = skiver[n][2:]
        a, b = i + dx, j + dy
        crop = cv.cvtColor(f[b - 32 : b + 33, a - 26 : a + 27], cv.COLOR_BGR2GRAY)
        if crop.shape != (65, 53):
            continue
        _, k, _, (x1, y1) = cv.minMaxLoc(
            cv.matchTemplate(crop, skabeloner[n] if reference is None else reference, cv.TM_CCOEFF_NORMED)
        )
        q.append((round(np.hypot(i - x, j - y)), i, j, round(k, 2), x1 - 8, y1 - 14))
    if not q:
        return None
    return min(q, key=lambda z: z[0] - z[3] * 145)


def spilfelt(s, n, anden, tx, ty, radius, spor):
    f = s.f
    a, b = skiver[n][2:] if anden else gruppe[n]
    ref1 = skabeloner[n] if anden else ref[n]
    # Ved ny skive i gården søges de synlige pile fra venstre.
    felter = []

    def soeg(z):
        felter.append(z.shape[:2])
        return pile(z)

    def filterpil(obs):
        return [(x, y, k) for x, y, k in obs if k >= 0.78 and 65 < x < 1215 and 20 < y < 513]

    pts = filterpil(
        hurtig.venstre(soeg, f, (160, 1140, 30, 490)) if anden else hurtig.naer(soeg, f, tx, ty, radius)
    )
    s.log("venstre" if anden else "naer", n, felter)

    def vaelg(pts):
        if anden:
            mulige = sorted((x, y) for x, y, k in pts if k > 0.80 and 160 < x < 1140 and 30 < y < 490)
            if n == 3 and len(mulige) == 2 and mulige[1][0] - mulige[0][0] < 46:
                # Nummer 9 står bag nummer 8. Vurder begge mod 8's hoved.
                par = sorted(mulige, key=lambda p: p[1])
                fund = [find2(f, n, i, j, 6) for i, j in par]
                s.log("overlap8", par, fund)
                if (
                    52 <= par[1][1] - par[0][1] <= 110
                    and fund[0]
                    and fund[0][3] > 0.72
                    and (not fund[1] or fund[1][3] < 0.5)
                ):
                    return par[0]
                return None
            return mulige[0] if mulige else None
        return min(
            ((x, y) for x, y, k in pts if np.hypot(x - tx, y - ty) <= radius),
            key=lambda p: np.hypot(p[0] - tx, p[1] - ty),
            default=None,
        )

    p = vaelg(pts)
    if not p and (720, 1280) not in felter:
        pts = filterpil(soeg(f))
        p = vaelg(pts)
    if not p:
        return
    x, y = p
    if anden and n == 4:
        # De tre belysninger vurderes på det aktuelle hoved, ikke den faldende skive.
        z = cv.cvtColor(f[y - 2 : y + 43, x - 22 : x + 23], cv.COLOR_BGR2GRAY)
        if min(z.shape) < 37:
            return
        ref1 = max(
            (ref1, ni_sol, ni_alt),
            key=lambda a: cv.minMaxLoc(cv.matchTemplate(z, a, cv.TM_CCOEFF_NORMED))[1],
        )

    def maal(j=n, skal=1):
        if j != n or skal != 1:
            return
        if anden:
            q = find2(f, n, x, y, 6, ref1)
            if not q:
                return
            _, i, l, k, u, w = q
            if abs(u) > 6 or abs(w) > 10:
                return
            x1, y1 = i + a + u, l + b + w
        else:
            z = cv.cvtColor(f[y + 5 : y + 56, x - 24 : x + 25], cv.COLOR_BGR2GRAY)
            _, k, _, loc = cv.minMaxLoc(cv.matchTemplate(z, ref1, cv.TM_CCOEFF_NORMED))
            x1, y1 = x + a, y + b
        return dict(h=(x1, y1), v=round(k, 3), j=n, n=1)

    def fuld():
        nonlocal pts, x, y
        hit = maal()
        if (not hit or hit["v"] < 0.62) and (720, 1280) not in felter:
            pts = filterpil(soeg(f))
            p = vaelg(pts)
            if not p:
                return
            x, y = p
            hit = maal()
        return hit

    nabo = any((i, j) != (x, y) and np.hypot(i - x, j - y) < 100 for i, j, _ in pts)
    hit = spor.find(ref1, s.t, x, y, 2 * b, nabo, fuld, maal)
    s.log("spor", n, x, y, hit, spor.fuld, spor.hurtig, spor.tvivl)
    if hit:
        return hit["h"][0] - 640, hit["h"][1] - 360, hit["v"]


def femskala(s):
    pts = [
        p
        for p in hurtig.venstre(pile, s.f, (160, 1140, 30, 490))
        if p[2] > 0.80 and 160 < p[0] < 1140 and 30 < p[1] < 490
    ]
    if not pts:
        return
    x, y, _ = min(pts)
    g = cv.cvtColor(s.f[y : y + 140, x - 50 : x + 50], cv.COLOR_BGR2GRAY)
    opslag = []
    for k in (0.92, 1.0, 1.05, 1.10, 1.16, 1.21, 1.27, 1.33, 1.39):
        z = cv.resize(skabeloner[0], None, fx=k, fy=k)
        _, sc, _, (u, w) = cv.minMaxLoc(cv.matchTemplate(g, z, cv.TM_CCOEFF_NORMED))
        dx, dy = u + len(z) // 2 - 50, w + len(z) // 2
        if abs(dx - 8 * k) < 5 and abs(dy - 61 * k) < 7:
            opslag.append((sc, k, dx, dy, z))
    if not opslag:
        return
    sc, k, dx, dy, z = max(opslag, key=lambda a: a[0])
    if sc < 0.70:
        return
    skiver[0] = (x, y, dx, dy)
    r0 = (len(z) - 37) // 2
    if r0 >= 0:
        skabeloner[0] = z[r0 : r0 + 37, r0 : r0 + 37]
    s.log("femskala", k, sc, dx, dy)


def ram(s, n, x, y, radius, anden=False, q=1.0, naeste=None):
    spor = Spor()
    if anden and n == 0:
        femskala(s)
    a, b = skiver[n][2:] if anden else gruppe[n]
    nr = n + 5 if anden else n + 1
    s.billede()
    for j in range(9):
        fund = spilfelt(s, n, anden, x, y, radius, spor)
        for vent in (0.095, 0.115, 0.145, 0.145):
            if fund and fund[2] > 0.5:
                break
            s.billede(now() + vent)
            spor.nulstil()
            if len(kort(s.f)) != (5 if anden else 4) - n:
                s.log("kort_genmaal", nr, kort(s.f))
                fund = None
                continue
            fund = spilfelt(s, n, anden, x, y, radius, spor)
        if not fund:
            return False
        dx, dy, k = fund
        s.log("sigtefejl", nr, dx, dy, k)
        if abs(dx) <= 4 and abs(dy) <= 4 and k > 0.50:
            s.mark("sigte" + str(nr), s.f)
            s.log("bekraeft", nr, dx, dy, k)
            s.tryk("r2", 0.085)
            if naeste:
                seq, _ = rif.plan(*naeste, felter=[])
                s.sov(0.046)
                s.log("tidlig", nr, naeste)
                # Drej kun kameraet. Aflæs kortet før næste sigte.
                slut = s.spil(seq)
                f = s.billede(slut + 0.015)
                if len(kort(f)) != (4 if anden else 3) - n:
                    f = s.billede(slut + 0.115)
            else:
                f = s.billede(now() + (0.393 if anden else 0.253))
            for _ in range(4):
                if len(kort(f)) == (4 if anden else 3) - n:
                    break
                s.log("kort_efter", nr, kort(f))
                f = s.billede(now() + 0.052)
            s.mark("traef" + str(nr), f)
            c = len(kort(f))
            if naeste:
                s.billede(slut + 0.205)
            if not naeste and c == 1 and not getattr(spor, "gentaget", False):
                # Sidste mål står stadig på kortet. Nyt sigte og ny kontrol.
                spor.gentaget = True
                spor.nulstil()
                x, y, radius = 640 - a, 360 - b, 70
                s.log("genmaal_sidste", nr)
                continue
            return c == (4 if anden else 3) - n
        if abs(dx) + abs(dy) < 4 and anden and n == 4 and j < 5:
            s.billede(now() + 0.13)
            spor.nulstil()
            continue
        if k < 0.37 or abs(dx) + abs(dy) < 4 or j == 8:
            return False
        if anden and n == 0 and j == 0 and -222 <= dx <= -193 and -141 <= dy <= -111 and k > 0.84:
            # Én beregnet ankomst, ny måling før skud.
            s.log("fem_direkte", dx, dy)
            bane = (
                [(-1.0, 0)] * 7
                + [(0, 0)] * 2
                + [(-0.323, -0.946)] * 7
                + [(0, 0)] * 2
                + [(0.172, -0.985)] * 9
                + [(0, -1)] * 5
            )
            slut = s.spil(bane)
            s.billede(slut + 0.21)
        elif nr != 5 and abs(dx) <= 42 and abs(dy) <= 18:
            seq, _ = rif.plan(dx, dy, hurtigt=0.78, felter=[(dx, dy)], q=1.10)
            s.log("kort_sigte", nr, dx, dy, len(seq))
            slut = s.spil(seq)
            s.billede(slut + 0.212)
        elif anden and n == 0 and abs(dx) > 140 and abs(dy) > 80:
            flyt(s, dx, 0, False, 1.58)
        else:
            flyt(s, dx, dy, True, 1.52 if anden and n == 0 and abs(dx) < 9 and abs(dy) > 7 else q)
        x, y, radius = 640 - a, 360 - b, min(135, 25 + round(np.hypot(dx, dy) * 0.44))
    return False
