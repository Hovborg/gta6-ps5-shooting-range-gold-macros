"""Duke 556 Assault Rifle. Read the arrows and red centres under them at 04 and 05."""

import math

import cv2 as cv
import numpy as np

from . import midtpost, pletter
from . import spil as m
from .gl import now
from .navigation import drej_til
from .verden import path_point


def centre(f, x, y):
    # Små røde pletter lodret under pilen, med lysere pap omkring.
    X, Y = round(x), round(y)
    if not 25 < X < 1255 or Y > 501:
        return []
    b, g, red = cv.split(f[Y + 13 : Y + 100, X - 12 : X + 13].astype(np.float32))
    d = (red - cv.max(b, g)) / (red + 12)
    d[(red < 34) | (g - b > 0.45 * (red - b) + 5)] = 0
    d[:, :5] = 0
    d[:, -5:] = 0
    v = cv.blur(d, (3, 3))
    _, _, st, _ = cv.connectedComponentsWithStats((v > 0.10).astype("uint8"), 8)
    hits = []
    for a, h, w, t, count in st[1:]:
        if count < 6 or w > 15 or t > 19 or w < 2 or t < 3:
            continue
        mask = v[h : h + t, a : a + w].clip(0, 0.5)
        mom = cv.moments(mask)
        if mom["m00"] <= 0:
            continue
        u = a + mom["m10"] / mom["m00"] - 12
        z = h + mom["m01"] / mom["m00"] + 13
        if abs(u) > 4 or z < 19 or z > 84:
            continue
        if z < 39 or z > 45:
            hits.append((float(x), float(Y + z), round(float(z), 1)))
    return hits


def punkter(f):
    P = [(x, y) for x, y, _ in pletter.pile(f) if 120 < x < 1160 and 80 < y < 480]
    b, g, red = cv.split(f[130:471])
    mask = ((red > 105) & (cv.subtract(red, cv.max(b, g)) > 72)).astype("uint8")
    _, _, st, cen = cv.connectedComponentsWithStats(mask, 8)
    for (u, v, w, h, n), (x, y) in zip(st[1:], cen[1:]):
        y += 130
        if not (120 < x < 1160 and 11 <= w <= 16 and 5 <= h <= 10 and 38 <= n <= 76):
            continue
        if all(abs(a - x) > 8 or abs(b - y) > 8 for a, b in P) and pletter.pil(f, x, y) > 0.64:
            P.append((x, y))
    out = []
    for x, y in sorted(P):
        hits = centre(f, x, y)
        if any(10 < a - x < 34 and 0 < b - y < 10 for a, b in P):
            hits = [t for t in hits if 33 <= t[2] <= 40 or 71 <= t[2] <= 82] or [
                (x, y + 36, 36.0),
                (x, y + 76, 76.0),
            ]
        out.append((x, y, hits))
    return out


def sigt(s, station, fokus=False):
    s.ned("l2")
    f = s.vent(lambda a: len(punkter(a)) >= 1, 1.8, fra=now() + 0.50)
    if f is None:
        raise RuntimeError("Ingen pile " + station)
    f = s.billede(now() + 0.075)
    if fokus:
        m.fokus(s, True)
        f = s.billede(now() + 0.29)
    model = midtpost.paa_pap(m.PISTOL)
    previous = None
    t0 = now()
    shots = 0
    tom = 0
    while now() - t0 < 16:
        if not m.active(f):
            raise RuntimeError("HUD " + station)
        pile = punkter(f)
        if not pile:
            # TIME BONUS dækker undertiden pilen straks til højre for sigtet.
            f = s.billede(now() + 0.045)
            if not punkter(f):
                remaining = m.roede(f) if station == "05" else not m.ryddet04(f)
                if remaining and s.vent(lambda a: bool(punkter(a)), 0.92) is not None:
                    f = s.billede()
                    continue
                break
            continue
        if station == "05":
            # De tre skiver har kun hovedfelt. Gnister ved træf kan ligne en ekstra plet.
            pile = [
                (x, y, [h for h in hits if 19 <= h[2] <= 27] or [(x, y + 22, 22.0)]) for x, y, hits in pile
            ]
        if station == "04" and shots >= 3:
            # Fjerde pil fra venstre står 20 px lavere end sin nabo.
            # Når kanten af den forreste skive skjuler rødt, mål under pilen.
            for i, (x, y, hits) in enumerate(pile):
                if not hits and any(65 < u - x < 88 and 13 < y - v < 30 for u, v, _ in pile):
                    pile[i] = (x, y, [(x, y + 26.5, 26.5)])
        valg = [(xx - 640, yy - 360, z) for x, y, hits in pile for xx, yy, z in hits]
        if previous:
            X, Y, Z = previous
            # Efter en bevægelse kan den hvide prik dække det røde felt.
            for x, y, c in pile:
                if (
                    abs(x - 640 - X) < 14
                    and abs(y + Z - 360 - Y) < 12
                    and not any(abs(b - y - Z) < 9 for a, b, z in c)
                ):
                    valg.append((x - 640, y + Z - 360, Z))
        s.log("pile", station, [(round(x), round(y), [j[2] for j in c]) for x, y, c in pile])
        if not valg:
            tom += 1
            if tom <= 4:
                f = s.billede(now() + 0.093)
                continue
            raise RuntimeError("Mangler røde felter " + station)
        tom = 0
        ex, ey, z = min(valg, key=lambda p: math.hypot(p[0], p[1] * 2))
        s.log("duke", station, len(pile), round(ex, 1), round(ey, 1), z)
        e = math.hypot(ex, ey)
        slow = fokus and now() - t0 < 4.76
        mult = 1.39 if slow else (0.73 if station == "05" else 0.775)
        if e < 32:
            mult = 1.12 if slow else 0.94
        if e < 13:
            mult = 1.03 if slow else 0.66
        if e > 3.6:
            felt = [(a, b, 32, "k" if h > 40 else "h") for a, b, h in valg]
            seq, _ = model.plan(ex, ey, felter=felt, q=mult)
            if not seq:
                break
            end = s.spil(seq)
            if e > (7 if station == "05" else 11):
                previous = 0.0, 0.0, z
                f = s.billede(end + 0.198)
                continue
        if e <= 11:
            s.tryk("r2", 0.054)
            shots += 1
            previous = None
            f = s.billede(now() + 0.322)
            if shots > 13:
                break
            continue
    if fokus and now() - t0 < 5.02:
        m.fokus(s, False)
    s.op("l2")
    s.resultat["skud" + station] = shots
    f = s.billede(now() + 0.15)
    m.status(s, "efter" + station)
    if station == "04" and not m.ryddet04(f) and not m.ryddet04(s.billede(now() + 0.2)):
        raise RuntimeError("04 stadig aktiv")
    if station == "05":
        # Målprikken kan ligge på rammen. Afstanden er da ukendt, men retningen gyldig.
        def finish(a):
            return path_point(a) is not None and not m.roede(a)

        if not finish(f) and s.vent(finish, 0.55) is None:
            raise RuntimeError("05 stadig aktiv")


def fem(s):
    drej_til(s, 171.0, tid=1.35, taet=2.0)
    s.stick("left", -0.24, -1)
    s.sov(0.68)
    s.ned("l2")
    s.stick("left", 0, 0)
    sigt(s, "05")
