"""Travel between target groups using timed legs, compass and visual checkpoints."""

import math
import cv2 as cv
import numpy as np

from . import gl, kompasloeb as kl, verden as v
from .gl import now
from .navigation import drej_til
from .vision import kort, pile, oversigt
from .courtyard import flyt, ram
from .upstairs import skive10, parret


def loeb(s, t=15, ro=0.86):
    s.stick("left", 0, -1)
    s.sov(0.07)
    s.tryk("l3", 0.078)
    s.sov(t * gl.P - 0.148)
    s.stick("left", 0, 0)
    s.ned("l2")
    oversigt(s, "klar1", ro)


def et(s, t=26):
    loeb(s, t, 0.62)
    if len(kort(s.f)) != 4:
        f = s.billede(now() + 0.115)
        if not kort(f) and s.refs.ready(f) and abs((v.kompas(f) or 0) - 104.5) < 2:
            s.spil([(0, -1)] * 6, "left")
            f = oversigt(s, "streg2", 0.41)
        if len(kort(f)) != 4:
            return
    h = v.kompas(s.f)
    if h is None or abs(h - 103) > 10:
        return
    s.spil([(1, 0)] * max(8, min(12, 9 + round((104.5 - h) / 3.7))))
    f = oversigt(s, "foerste", 0.225)
    if not ram(s, 0, 806, 258, 345, q=0.89, naeste=(-522, -168)):
        return
    for n, mod in enumerate([(-244, 146), (-251, 49), None], 1):
        if not ram(s, n, 640, 330, 180, naeste=mod):
            return
    return True


def kursen(s, h, tol=2.2, tid=0.95):
    if "l2" in s.nede:
        s.op("l2")
        s.billede(now() + 0.245)
    if v.kompas(s.billede()) is None and s.vent(lambda z: v.kompas(z) is not None, 0.22) is None:
        return False
    drej_til(s, h, tid=tid, taet=1.6)
    actual = v.kompas(s.billede(now() + 0.125))
    if actual is None and s.vent(lambda z: v.kompas(z) is not None, 0.22) is not None:
        actual = v.kompas(s.f)
    s.log("kurs", h, actual)
    return actual is not None and abs(v.rem(h - actual)) <= tol


def sprint(s, ben, navn):
    t = now()
    n = 0
    for i, (l, x) in enumerate(ben):
        s.stick("left", x, -math.sqrt(1 - x * x))
        if i == 0:
            s.sov(0.07)
            s.tryk("l3", 0.078)
        n += l
        s.til(t + n * gl.P)
    s.stick("left", 0, 0)
    s.ned("l2")
    return oversigt(s, navn, 0.62)


def passage(s):
    if kort(s.f):
        return
    if v.kompas(s.f) is None and s.vent(lambda z: v.kompas(z) is not None, 0.22) is None:
        return
    if abs(v.kompas(s.f) - 82) > 9:
        return
    if not kursen(s, 91.8, 2.4) and not kursen(s, 91.8, 3.8):
        return
    h = v.kompas(s.billede(now() + 0.115))
    if h is None or abs(h - 91.8) > 3.8:
        return
    a = math.sin(math.radians(91.8 - h))
    s.log("passage", h, a)
    f = sprint(s, [(94, a), (30, 0.086 + a)], "gaard")
    return len(kort(f)) == 5 and len([p for p in pile(f) if p[2] > 0.8]) >= 4


def fem(s):
    if len(kort(s.f)) != 5:
        return
    s.log("uden_focus")
    for i, nxt in enumerate([(110, 15), (105, 21), (297, -33), (0, 39), None]):
        if not ram(s, i, 640, 330, 180, True, 1.0, naeste=nxt):
            return
    return True


def ben(s, maal, tol=1.1):
    if kursen(s, maal, tol, 1.08):
        return True
    if v.kompas(s.f) is None or abs(v.rem(maal - v.kompas(s.f))) > 9:
        return False
    return kursen(s, maal, tol, 0.73)


def bue(f):
    g = cv.cvtColor(f[150:402, 240:815], cv.COLOR_BGR2GRAY)
    q = [
        float(x + 240 + w / 2)
        for x, y, w, h, t in cv.connectedComponentsWithStats((g < 31).astype("uint8"))[2][1:]
        if t > 3500 and 74 < w < 142 and 114 < h < 196 and 54 < y < 130
    ]
    return q[0] if len(q) == 1 else None


def gennem(s, a):
    t = now()
    s.stick("left", a, -math.cos(a))
    s.sov(0.07)
    s.tryk("l3", 0.078)
    s.til(t + 61 * gl.P)
    s.stick("left", 0.043 + a, -math.sqrt(1 - (0.043 + a) ** 2))
    s.til(t + 95 * gl.P)
    s.stick("left", -0.151 + a, -math.sqrt(1 - (-0.151 + a) ** 2))
    f = s.billede(t + 3.31)
    x = bue(f)
    if x is None:
        x = bue(s.billede(t + 3.38))
    if x is None or not 475 < x < 699:
        s.stick("left", 0, 0)
        oversigt(s, "bueukendt", 0.22)
        return False
    ek = max(-0.21, min(0.125, (x - 586) * 0.0034))
    u = -0.151 + a + ek
    s.log("bue", x, u)
    s.mark("doerbue", s.f)
    s.stick("left", u, -math.sqrt(1 - u * u))
    s.til(t + 132 * gl.P)
    s.stick("left", 0, 0)
    s.ned("l2")
    f = oversigt(s, "port", 0.62)
    if len(kort(f)) != 1:
        f = oversigt(s, "port2", 0.16)
    return len(kort(f)) == 1


def port(s):
    if kort(s.f) or not ben(s, 104.5, 2.85):
        return
    # Uændret frem til passagen. Lidt mindre højre og indad på sidste del.
    h = v.kompas(s.billede(now() + 0.245))
    if h is None or abs(h - 104) > 3:
        return
    a = math.radians(103.8 - h)
    s.log("afgang", h, a)
    return gennem(s, a)


def gaardret(s):
    if "l2" not in s.nede:
        s.ned("l2")
        oversigt(s, "kontrol", 0.72)
    h = v.kompas(s.f)
    if h is None or len(kort(s.f)) != 5:
        return
    if 90 < h <= 95:
        x, y = v.sted(kort(s.f)[0], h)
        s.log("direkte5", x, y)
        if not (140 < x < 196 and -25 < y < 16):
            return
    if 108 < h < 127:
        flyt(s, -round(20 * (h - 99)), -3, False)
        oversigt(s, "nykurs", 0.04)
    if v.kompas(s.f) is None or not 90 < v.kompas(s.f) < 105:
        return
    return fem(s)


def fodsted(f):
    # Markant lysere trappe, lige foran figuren. Måles kun fra nordgående kurs.
    a = cv.cvtColor(f[585:671, 85:247], cv.COLOR_BGR2GRAY)
    g = cv.GaussianBlur(a, (5, 5), 0)
    _, _, st, c = cv.connectedComponentsWithStats((g > np.median(g) + 11).astype("uint8"))
    q = [
        (round(x + 85), round(y + 585), w, h, l + 585 + h)
        for (u, l, w, h, are), (x, y) in zip(st[1:], c[1:])
        if 21 <= w <= 62 and 27 <= h <= 81 and are > 640
    ]
    if len(q) == 1:
        return q[0]


def trappe(s):
    if len(kort(s.f)) != 1:
        return
    y = kort(s.f)[0][1]
    if not 27 <= y <= 62:
        return
    if y <= 44:
        s.spil([(0, -1)] * (17 if y <= 37 else 12))
        s.billede(now() + 0.23)
    if not skive10(s):
        if getattr(s, "ti_fundet", False) or len(kort(s.f)) != 1:
            return
        oversigt(s, "kontrol10", 0.17)
        if not skive10(s):
            return
    h = v.kompas(s.billede())
    if h is None or abs(h - 110) > 14:
        return
    s.op("l2")
    # Use world headings to correct for the skewed minimap.
    kl.north = v.north
    kl.angle = lambda n: -v.retning(n)
    t = max(0.48, min(0.85, 0.59 + (y - 42) * 0.012))
    lob = kl.Loeb(s, h)
    fod_ok = top_ok = False

    def kontrol(dt):
        nonlocal fod_ok, top_ok
        f = s.f
        kurs = v.kompas(f)
        if not fod_ok and dt > t + 0.23:
            p = fodsted(f)
            if p and 132 <= p[0] <= 185 and kurs is not None and abs(kurs - 14) < 9 and not kort(f):
                s.log("fodsted", p, dt, kurs)
                s.mark("fod", f)
                fod_ok = True
            elif dt > t + 0.84:
                s.log("fodukendt", p, dt, kurs)
                return True
        if not top_ok and dt > t + 2.6 and len(kort(f)) == 2 and kurs is not None and abs(kurs - 14) < 10:
            s.mark("oven", f)
            s.log("oven", dt, kurs, kort(f))
            top_ok = True
        if dt >= t + 3.01 and not top_ok:
            return True
        return False

    lob.koer(
        [(0, 96, 1), (t, 14, 1), (t + 3.07, -80, 1)],
        [(0.17, 14, -8), (t + 3.04, -80, 0), (t + 3.55, -139, 0)],
        [(t + 0.13, "l3", 0.078)],
        t + 3.75,
        kontrol,
    )
    f = oversigt(s, "repos", 0.22)
    if not (fod_ok and top_ok and len(kort(f)) == 2):
        return
    if not ben(s, -139, 6):
        return
    return parret(s)


def banen(s):
    if v.kompas(s.f) is None:
        return
    if abs(v.kompas(s.f) - 104.5) > 1.5 and not ben(s, 104.5):
        return
    if not et(s, 30):
        return
    if not passage(s) and len(kort(s.f)) != 5:
        return
    if not gaardret(s):
        return
    if not port(s):
        return
    return trappe(s)
