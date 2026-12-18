"""Follow the measured route, using compass turns and short timed steps in the corridors."""

import math

from . import kortpost, navigation, verden
from . import spil as m
from .aim import hurtig, syn
from .gl import now


def se(s, label, wait=0.0):
    f = s.billede(now() + wait)
    s.log("post", label, m.kompas(f), m.maerke(f), m.roede(f))
    return f


class Reached(Exception):
    """The pickup or finish was detected before the predicted stop."""


def banevej(s, n, sti, kamera, tid=3.0, start=None, ramme=None, sigt=None, tagger=None):
    s.log("TRIN", n)

    def reached(f, d):
        if tagger(f, d):
            raise Reached
        return False

    try:
        m.loeb(
            s,
            ramme or {"m": (0, 0)},
            sti,
            kamera,
            start=start,
            tid=tid,
            L=21.0,
            top=110.0,
            sigt=sigt,
            naar=reached if tagger else None,
        )
    except Reached:
        # Keep the timeout check for every other exit in the shared navigator.
        s.stick("right", 0, 0)
        s.stick("left", 0, 0)
        s.haeld = kamera[-1][2]


def over(s, n):
    s.op("l2")
    if s.vent(lambda a: verden.path_point(a) is not None, 0.75) is None:
        raise RuntimeError("Missing waypoint after " + n)
    return se(s, n + "vej")


def tag(s, n, t):
    if not m.saml_op(s, n, lambda f: bool(m.roede(f)), tag=t):
        raise RuntimeError("Mangler våben " + n)
    return se(s, n + "taget")


def ret(s, n, h, op=0, tid=1.35):
    s.log("TRIN", n)
    v = navigation.drej_til(s, h, op - s.haeld, tid=tid, taet=2.3)
    s.haeld = op
    if v is None or abs(m.rem(v - h)) > 12:
        raise RuntimeError("Kompas " + n)


def indgang(s):
    t = m.Tag(s, "Kalinga .50", True)
    banevej(
        s,
        "b1",
        [(-9, 6)],
        [(999, 121.0, 11.0)],
        tid=2.8,
        start=(-162, 97),
        ramme={"m": lambda f: (0, 0) if m.active(f) else None},
        tagger=t,
    )
    se(s, "bord1")
    tag(s, "Kalinga .50", t)


def gaa(s, *serier):
    for x, y, t in serier:
        s.stick("left", x, y)
        s.sov(t)
    s.stick("left", 0, 0)


def maal(s):
    s.haeld = 0.0
    banevej(
        s,
        "b11",
        [(112, -78), (85, -44), (17, -8), (-12, 6)],
        [(999, -37.0, -18.0), (102, -63.0, -18.0)],
        tid=2.65,
        tagger=lambda f, d: not m.active(f) and d < 65,
    )
    f = se(s, "doer", 0.13)
    if m.active(f) and m.maerke(f) is not None and math.hypot(*m.maerke(f)) < 60:
        gaa(s, (-1, -0.01, 0.85))

    s.stick("left", 0, 0)
    s.stick("right", 0, 0)


def route(s):
    indgang(s)

    # 01
    hurtig(s, "01", 2, vent=0.35)

    # 02
    s.haeld = 0.0
    banevej(
        s,
        "b2",
        [(-10, -52), (27, -116), (85, -153), (164, -141)],
        [(999, 145.0, -11.0), (145, 121.0, -8.0)],
        tid=3.12,
        start=(0, 0),
        ramme={"r": [(378, -226), (337, -300), (317, -322)]},
        sigt=0.0,
    )
    f = hurtig(s, "02", 3, vent=0.44, fokus=True)
    if verden.path_point(f) is None:
        f = se(s, "check02", 0.15)
        if verden.path_point(f) is None and m.roede(f):
            hurtig(s, "02", 1, vent=0.42)
            over(s, "02")

    # 03
    s.haeld = 0.0
    if m.kompas(s.f) is None:
        s.stick("right", -1, 0)
        s.sov(0.48)
        s.stick("right", 0, 0)
        s.sov(0.16)
    t = m.Tag(s, "Duke", True)
    if m.kompas(s.billede()) is None:
        s.stick("right", -0.94, 0)
        s.sov(0.32)
        s.stick("right", 0, 0)
        s.sov(0.16)
    banevej(
        s,
        "b3",
        [(49, -137), (93, -109), (116, -78), (96, -70), (51, -45), (12, -23)],
        [(999, 25.0, -6.0), (132, -61.0, -4.0)],
        tagger=lambda f, d: d < 55 and t(f, d),
        tid=3.75,
        start=(33, -162),
    )
    se(s, "bord3")
    tag(s, "Duke", t)
    f = hurtig(s, "03", 3, "r", vent=0.38)
    for k in range(3):
        if verden.path_point(f) is not None:
            break
        f = se(s, "check03", 0.12)
        if verden.path_point(f) is not None:
            break
        f = hurtig(s, "03", 1, "r", vent=0.39)
    over(s, "03")

    # 04
    s.haeld = 0.0
    if m.maerke(s.f) and m.maerke(s.f)[1] < 106 and m.maerke(s.f)[0] > -90:
        gaa(s, (0.89, 0.48, 0.75))
    banevej(
        s,
        "b4",
        [(134, -116), (154, -81), (119, -60), (-45, 27)],
        [(999, -60.0, 6.0), (107, -79.0, 1.0)],
        tid=3.95,
    )
    hurtig(s, "04", 2, "r", vent=0.50)

    # 05
    s.haeld = 0.0
    banevej(
        s,
        "b5",
        [(-141, 26), (-216, 67), (-271, 86)],
        [(999, -77.0, -10.0), (128, -68.0, -31.0)],
        tid=3.42,
        start=(0, 0),
        ramme={"r": [(-365, 105), (-354, 140)]},
    )
    f = hurtig(s, "05", 2, "r", vent=0.50)
    if any(math.hypot(*p) < 128 and p[0] < -65 for p in m.roede(f)):
        hurtig(s, "05", 1, "r", vent=0.37)

    # 06
    s.haeld = 0.0
    banevej(
        s,
        "b6",
        [(62, 111)],
        [(999, -49.0, -4.0)],
        start=(0, 0),
        ramme={"r": [(-41, 134), (-24, 171), (-4, 214)]},
        tid=1.48,
    )
    f = hurtig(s, "06", 3, "r", fokus=True, vent=0.42)
    if m.roede(f):
        raise RuntimeError("Rest ved gelænder")

    # 07
    s.haeld = 0.0
    ret(s, "hoejre", 55.0, 19.0, 1.89)
    gaa(s, (-0.18, -1, 0.94), (0.85, -0.56, 0.94))
    ret(s, "gangen", 137.0, 10.0)
    gaa(s, (-0.03, -1, 0.85), (0.70, -0.72, 0.54))
    ret(s, "op07", 152.0, 24.0)
    hurtig(s, "07", 1, "r", vent=0.52)
    # Når begge mål har været synlige står vi stadig inden for væggen.
    rest = max([x for x, y in m.roede(s.f)] + [0])
    gaa(s, (-0.17 if rest > 87 else 0, -1, 0.94 if rest > 87 else 0.59 if rest else 0.42))
    s.haeld = 0.0
    ret(s, "side", 43.0 if rest else 50.0, -1.0, 1.68)
    hurtig(s, "07b", 1, "r", vent=0.48)
    over(s, "07")

    # 08
    s.haeld = 0.0
    t = m.Tag(s, "Moreland", True)
    banevej(
        s,
        "b8",
        [(-266, 143), (-211, 159), (-160, 119), (-60, 67), (-5, 5)],
        [(999, 117.0, -23.0)],
        tagger=lambda f, d: d < 55 and t(f, d),
        tid=4.15,
        start=(-299, 107),
    )
    se(s, "bord8")
    tag(s, "Moreland", t)
    f = hurtig(s, "08", 3, "h", vent=0.43)
    for k in range(2):
        if not any(a > -20 for a, b in m.roede(f)) and not syn(f):
            break
        p = min(m.roede(f), key=lambda p: p[0], default=None)
        if p is not None and abs(kortpost.skaerm(p, m.kompas(f))[0]) > 425:
            s.haeld = 0.0
            ret(s, "resten", kortpost.midtfor(p), -3.0)
        f = hurtig(s, "08", 1, "h", vent=0.40)
    if any(a > -20 for a, b in m.roede(f)):
        raise RuntimeError("Skive ved Moreland")

    # 09
    s.haeld = 0.0
    s.tryk("square")
    ret(s, "hoejre", -145.0, -2.0)
    gaa(s, (0.05, -1, 1.83), (-0.05, -1, 0.89))
    ret(s, "sigte9", 166.0, 15.0)
    f = hurtig(s, "09", 1, "h", vent=0.55)
    if any(a > 0 for a, b in m.roede(f)):
        raise RuntimeError("Skive ved hjørne")

    # 10
    s.haeld = 0.0
    ret(s, "to", -85.0, -12.0, 1.93)
    gaa(s, (-0.90, -0.33, 0.93), (0.56, -0.88, 0.72))
    ret(s, "par", -58.0, -5.0)
    hurtig(s, "10", 2, "h", vent=0.57, fokus=True)

    if s.vent(s.refs.finish, 2.0) is None:
        raise RuntimeError("Check the targets and Reach the finish prompt")
    maal(s)
