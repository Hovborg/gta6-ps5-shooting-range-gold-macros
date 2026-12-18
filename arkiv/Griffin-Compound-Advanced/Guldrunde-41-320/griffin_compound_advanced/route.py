"""Compound Advanced waypoints in each station's local minimap coordinates."""
import math

from . import aim, hud, kortpost, navigation, verden
from . import spil as maze
from .gl import now
from .screens import fyldt

WINDOW = [(378, -227), (348, -251), (319, -317)]
FIVE = [(0, 0), (-51, 45), (21, 42), (-26, 90), (45, 86)]
MARKER = {"m": (0, 0)}


def targets(s, count):
    # Re-measure from the actual stop. The shared reader requires three stable frames.
    return maze.kort_skiver(s, count, .6)


def shoot(s, number, points, delay, weapon=aim.pistol, order=None, **options):
    name = f"{number:02d}"
    group = [(x, y, "h") for x, y in points]
    options.setdefault("hk", 14400 if number <= 4 else 14300)
    post = aim.Post(s, weapon, name, group, order or list(range(len(group))),
                    p=(0, 0), tidligst=now()+delay, **options)
    if post.klar(2.2) is None:
        raise RuntimeError(f"No stable sight picture at {name}")
    count = post.koer(9., ud=53. if number == 2 else None)
    s.haeld -= math.degrees(post.v / kortpost.U)
    maze.status(s, "ud" + name)
    if count != len(group) or any(not m.skud for m in post.m):
        raise RuntimeError(f"Unconfirmed targets at {name}")
    s.resultat[name] = count
    s.op("l2")


def collect(s, tag, count, **kw):
    if not maze.saml_op(s, tag.navn, lambda f: len(verden.roede(f)) >= count, tag=tag, **kw):
        raise RuntimeError(f"Pickup failed at {tag.navn}")


def pistol(s):
    tag = maze.Tag(s, "Duke 1922")
    first = {"m": lambda f: (0, 0) if hud.active(f) else (-151, 83)}
    maze.loeb(s, first, [(-65, 40), (-10, 6)], [(999, 116., 19.)],
              [maze.L3], start=(-202, 108), tid=2.7, L=26., naar=tag)
    maze.status(s, "bord")
    collect(s, tag, 2, plads=(14, -8))
    shoot(s, 1, [(91, -55), (60, -81)], .35,
          kor=((0, 4, 50, .87), (1, 5, 50, .84), (0, 200, 450, .90), (1, 180, 360, .82)))

    s.haeld = 16.
    maze.loeb(s, {"r": WINDOW}, [(-21, -69), (4, -110), (92, -132), (176, -148)],
              [(999, 156., 6.), (130, 113., 11.)], [maze.L3], start=(0, 0), tid=3.5, L=25., sigt=15.)
    s.sov(.23)
    maze.status(s, "vindue")
    shoot(s, 2, [(x-158, y+139) for x, y in WINDOW], .52, hk=13900, taet=.175,
          kor=((1, 8, 42, 1.14), (1, 42, 125, 1.41)))

    navigation.drej_til(s, 31., tid=.92, taet=4.)
    s.ned("l2")
    shoot(s, 3, [(120, 200)], .52, taet=.17, kor=((1, 6, 90, 1.55),))
    s.haeld = 4.
    maze.loeb(s, {"r": [(150, 373)]}, [(50, 72), (66, 105), (40, 153), (28, 218)],
              [(999, 28., 7.)], [maze.L3], start=(0, 0), tid=3.25, L=23., sigt=0.)
    maze.status(s, "gang")
    shoot(s, 4, [(92, 180)], .52, taet=.17, kor=((1, 6, 90, 1.55),))


def rifle(s):
    tag = maze.Tag(s, "Duke 556")
    s.haeld = 4.
    maze.loeb(s, MARKER, [(40, -175), (53, -131), (40, -109), (7, -85), (-3, -48), (5, -9)],
              [(999, 27., 4.), (220, -36., 4.), (141, 24., 1.)], [maze.L3],
              start=(-4, -239), tid=4.2, L=20., sigt=3., naar=tag)
    s.sov(.13)
    maze.status(s, "Duke")
    collect(s, tag, 3, plads=(5, 4), timeout=4.5)
    maze.status(s, "Duketaget")
    shoot(s, 5, targets(s, 3), .32, aim.rifle, taet=.18, kor=((0, 90, 325, .88), (1, 3, 35, .76)))

    s.haeld = 4.
    navigation.drej_til(s, -78., tid=.99, taet=5.)
    maze.status(s, "mod6")
    maze.loeb(s, {"r": FIVE}, [(369, -118), (310, -77), (215, -94), (162, -75), (139, -20)],
              [(999, -72., 4.), (170, -74., 12.)], [maze.L3], start=(406, -18), tid=5.1, L=24., sigt=0.)
    s.ned("l2")
    maze.status(s, "ved6")
    s.sov(.23)
    maze.status(s, "maal6")
    shoot(s, 6, targets(s, 5), .25, aim.rifle, kor=((0, 95, 325, .87), (1, 12, 120, 1.22)))


def shotgun(s):
    tag = maze.Tag(s, "Kozlov KVGA-12")
    s.haeld = 10.
    maze.loeb(s, MARKER, [(48, 53), (41, 19), (10, 0)], [(999, -172., 1.), (96, -65., 6.)],
              [maze.L3], start=(55, 112), tid=2.7, L=17., naar=tag)
    maze.status(s, "Kozlov")
    collect(s, tag, 2, plads=(-18, 5), imens=(-65, 0.))
    maze.status(s, "Kozlovtaget")
    pair = maze.kort_skiver(s, 2, .48)
    if pair[0][1] > 114:
        s.spil([(1, 0)] * 10, "left")
        s.sov(.23)
    shoot(s, 7, targets(s, 2), .5, aim.shotgun)

    navigation.drej_til(s, 123., tid=.98, taet=5.)
    maze.status(s, "mod8")
    if s.vent(lambda f: len(verden.roede(f)) == 1, 1.3) is None:
        raise RuntimeError("Missing target marker at 08")
    maze.status(s, "figur8")
    s.haeld = 5.
    maze.loeb(s, {"r": [(0, 0)]}, [(-226, 138), (-163, 117), (-105, 88)],
              [(999, 118., 3.), (110, 135., 8.)], [maze.L3], start=(-305, 171), tid=2.8, L=25., sigt=5.)
    s.ned("l2")
    s.sov(.22)
    maze.status(s, "ved8")
    shoot(s, 8, targets(s, 1), .18, aim.shotgun, taet=.18, kor=((1, 8, 96, 1.57),))
    s.sov(.3)
    maze.status(s, "trappe")


class AtStairs(Exception):
    """The measured x position can end the leg before the predicted coast."""


def stairs(s):
    def at_foot(f, remaining):
        if s.plads.p[0] > -14:
            raise AtStairs
        return False

    s.haeld = 4.
    try:
        maze.loeb(s, MARKER, [(-71, 2), (-17, -18), (9, -19)], [(999, 102., 0.), (103, -54., 6.)],
                  [maze.L3], start=(-143, 27), tid=2.2, L=17., naar=at_foot)
    except AtStairs:
        s.stick("right", 0, 0)
        s.stick("left", 0, 0)
        s.op("l3")
    s.sov(.25)
    maze.status(s, "bund")
    if s.vent(lambda f: (p := verden.maerke(f)) and p[0] < -95, 1.) is None:
        raise RuntimeError("Missing marker at the foot of the stairs")
    s.haeld = 4.
    anchors = dict(m=(0, 0), r=[(-150, -25), (-157, 15), (-116, 36)])
    maze.loeb(s, anchors, [(153, -82), (82, -43), (19, -13)], [(999, -64., 11.), (105, -73., 5.)],
              [maze.L3], start=(210, -113), tid=3.45, L=19., sigt=2.)
    s.ned("l2")
    s.sov(.28)
    maze.status(s, "top")
    last = targets(s, 3)
    maze.fokus(s, True)
    s.sov(.23)
    shoot(s, 9, last, .15, aim.focused, order=[2, 1, 0], taet=.16)
    if (fyldt(s.f) or 0.) > .08:
        maze.fokus(s, False)
    s.sov(.25)
    maze.status(s, "modmaal")


def finish(s):
    if s.vent(s.refs.finish, 1.1) is None:
        raise RuntimeError("Missing finish marker or targets still visible")
    maze.status(s, "sidste")
    navigation.gaa(s, MARKER, [(158, 140), (138, 92), (96, 52), (50, 40), (0, 0)],
                   [(999, -126., -5.), (175, -137., -3.)], tid=3.9, L=14., stop=False,
                   naar=lambda f, rest: s.plads.p[0] < 61 or not hud.active(f))
    if hud.active(s.f):
        maze.loeb_i_maal(s, -112., (-150., -87.), lambda f: not hud.active(f), 3.7)
    s.stick("left", 0, 0)
    s.stick("right", 0, 0)
    if s.vent(s.refs.complete, 5.) is None:
        raise RuntimeError("No new Compound Advanced COMPLETE screen")


def route(s):
    s.haeld = 0.
    for step in (pistol, rifle, shotgun, stairs, finish):
        step(s)
