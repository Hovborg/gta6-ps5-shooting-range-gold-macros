"""Seven stations and the exit. Each leg uses its own minimap coordinates."""

import math

from . import aim, hud, kortpost, navigation, verden
from . import spil as maze
from .compound_screens import level
from .gl import now


def targets(s, count, timeout=.65):
    points = maze.kort_skiver(s, count, timeout)
    if len(points) != count:
        raise RuntimeError(f"Expected {count} target markers")
    return points


def shoot(s, number, points, delay, weapon=aim.pistol, order=None, exit_angle=None, **options):
    name = f"{number:02d}"
    group = [(x, y, "h") for x, y in points]
    options.setdefault("hk", 14400 if number <= 2 else 10300 if number in (5, 6) else 14300)
    post = aim.Post(s, weapon, name, group, order or list(range(len(group))),
                    p=(0, 0), tidligst=now()+delay, **options)
    if post.klar(2.2) is None:
        raise RuntimeError(f"No stable sight picture at {name}")
    count = post.koer(9., ud=exit_angle)
    s.haeld -= math.degrees(post.v / kortpost.U)
    maze.status(s, "ud"+name)
    if count != len(group) or any(not m.skud for m in post.m):
        raise RuntimeError(f"Unconfirmed targets at {name}")
    s.resultat[name] = count
    s.op("l2")


def collect(s, tag, count, **kw):
    if not maze.saml_op(s, tag.navn, lambda f: len(verden.roede(f)) >= count, tag=tag, **kw):
        raise RuntimeError(f"Pickup failed at {tag.navn}")


def pistol(s):
    tag = maze.Tag(s, "Duke 1922")
    first = {"m": lambda f: (0, 0) if hud.active(f) else (72, -150)}
    maze.loeb(s, first, [(106, -167), (123, -155), (144, -111), (126, -88), (80, -54), (35, -26)],
              [(999, 116., 2.), (274, 25., 3.), (169, -67., 13.)], [maze.L3],
              start=(21, -125), tid=4.2, L=20., naar=tag)
    maze.status(s, "bord")
    collect(s, tag, 3, plads=(-14, 6), timeout=4.4)
    maze.status(s, "taget")
    group = targets(s, 5)
    if min(y for x, y in group) < 49:
        s.spil([(-1, 0)]*13, "left")
        s.sov(.31)
        group = targets(s, 5)
    near = sorted(range(5), key=lambda i: math.hypot(*group[i]))
    left, right = sorted(near[:2])
    x, y, z = sorted(near[2:])
    gap = kortpost.skaerm(group[left], -69)[0] - kortpost.skaerm(group[x], -69)[0]
    order = ([x, left] if gap > 80 else [left, x]) + [y, right, z]
    shoot(s, 1, group, .35, order=order, exit_angle=-12., taet=.18,
          kor=((0, 4, 48, .85), (1, 5, 50, .91), (0, 48, 450, .90), (1, 50, 160, .8)))
    navigation.drej_til(s, 35., haev=-1., tid=.88, taet=5.)
    s.ned("l2")
    s.sov(.20)
    shoot(s, 2, targets(s, 2), .38, taet=.175, kor=((0, 4, 50, .92), (1, 5, 50, 1.31)))
    s.sov(.3)
    maze.status(s, "modhagl")


def shotgun(s):
    tag = maze.Tag(s, "Kozlov KVGA-12")
    s.haeld = 9.
    path = [(-310, -19), (-275, 19), (-244, 17), (-198, -47), (-168, -57), (-148, -23),
            (-127, 9), (-92, 8), (-70, -20), (-43, -32), (-11, -9)]
    maze.loeb(s, {"m": (0, 0)}, path,
              [(999, 38., 7.), (362, 136., 5.), (244, 16., 4.), (169, 107., 5.), (70, 26., 8.)],
              [maze.L3], start=(-366, -95), tid=7.8, L=19., naar=tag)
    maze.status(s, "hagl")
    marker, heading = verden.maerke(s.f), verden.kompas(s.f)
    if (not tag.n and marker and heading is not None and abs(verden.rem(heading-25)) < 23
            and 46 < marker[0] < 96 and marker[1] < 9):
        s.spil([(.84, .55)]*15, "left")
        s.sov(.22)
        maze.status(s, "karm")
    heading = verden.kompas(s.f)
    if heading is not None and abs(verden.rem(heading-25)) > 24:
        navigation.drej_til(s, 25., tid=.87)
    collect(s, tag, 2, plads=(14, 0), timeout=4.2, sigt=.22)
    maze.status(s, "haglfuld")
    if targets(s, 2)[0][0] < 30:
        s.spil([(-1, 0)]*21, "left")
        s.sov(.28)
    shoot(s, 3, targets(s, 2), .5, aim.shotgun, taet=.16)
    s.sov(.35)
    maze.status(s, "trappe")
    landing(s, 4)
    s.haeld = 9.
    window = {"m": (0, 0), "r": [(62, 221), (117, 195), (161, 169)]}
    maze.loeb(s, window, [(-91, -60), (-64, -39), (-18, -16)], [(999, 28., 7.), (117, 31., -10.)],
              [maze.L3], start=(-117, -109), tid=3.4, L=19., sigt=6.)
    s.ned("l2")
    s.sov(.32)
    maze.status(s, "vindue4")
    if targets(s, 3)[0][0] > 102:
        s.spil([(.78, -.63)]*17, "left")
        s.sov(.27)
        maze.status(s, "karm4")
    shoot(s, 4, targets(s, 3), .32, aim.shotgun, taet=.16)
    s.sov(.32)
    maze.status(s, "efter4")


def landing(s, station):
    first = station == 4
    h = -157. if first else -154.
    navigation.drej_til(s, h, haev=2. if first else 13., tid=1.28, taet=5.)
    if s.vent(lambda f: (p := verden.maerke(f)) and p[1] < -73, .75) is None:
        raise RuntimeError(f"Missing stair marker at {station}")
    s.haeld = 4.
    maze.status(s, f"fod{station}")
    path = ([(63, 101), (49, 54), (27, 1), (-22, 19), (-14, 50)] if first else
            [(79, 100), (75, 64), (52, 8), (26, -31), (-21, -17), (-25, 13)])

    def changed(f):
        p = verden.path_point(f)
        return bool(p and (p[1] < -22 or p[1] >= 49))

    def marker(f):
        # The next pink marker should not pull the estimate off the landing.
        return None if changed(f) and hasattr(s, "plads") and s.plads.p[1] < 50 else (0, 0)

    def reached(f, remaining):
        heading = verden.kompas(f)
        return remaining < 62 and heading is not None and -25 < heading < 55 and changed(f)

    maze.loeb(s, {"m": marker}, path, [(999, h, 7.), (112, -64., 10.), (62, 26., 9.)],
              [maze.L3], start=(71, 159) if first else (55, 146), tid=3.65, L=18., naar=reached)
    navigation.drej_til(s, 27., tid=.8, taet=5.)
    s.sov(.16)
    maze.status(s, f"repos{station}")
    if s.vent(lambda f: (p := verden.maerke(f)) and p[1] > 45, .55) is None:
        raise RuntimeError(f"Landing not confirmed at {station}")


def rifle(s):
    landing(s, 5)
    tag = maze.Tag(s, "Duke 556")
    s.haeld = 9.
    maze.loeb(s, {"m": (0, 0)}, [(-7, -57), (-6, -12)], [(999, 25., 1.), (68, -9., -12.)],
              [maze.L3], start=(-32, -117), tid=2.6, L=18., naar=tag)
    maze.status(s, "bord5")
    collect(s, tag, 2, plads=(0, 6), timeout=3.6)
    maze.status(s, "duke")
    targets(s, 2)
    s.op("l2")
    s.haeld = -12.
    maze.loeb(s, {"r": [(-13, 228), (18, 234)]}, [(50, 2), (73, 80)],
              [(999, -13., -11.), (60, -22., -14.)], start=(0, 0), tid=2.15, L=16., sigt=2.)
    s.ned("l2")
    s.sov(.35)
    maze.status(s, "kant5")
    shoot(s, 5, targets(s, 2), .32, aim.rifle, exit_angle=16., taet=.16,
          kor=((0, 90, 325, .88), (1, 3, 35, 1.3)))
    navigation.drej_til(s, 69., haev=-.3, tid=.89, taet=5.)
    s.spil([(-.33, -.94)]*11, "left")
    s.ned("l2")
    s.sov(.47)
    maze.status(s, "kant6")
    shoot(s, 6, targets(s, 2), .32, aim.rifle, taet=.16, kor=((0, 90, 325, .88), (1, 3, 95, 1.3)))


def roof(s):
    navigation.drej_til(s, 171., haev=19., tid=1.3, taet=5.)
    if s.vent(lambda f: (p := verden.maerke(f)) and p[1] < -70, .85) is None:
        raise RuntimeError("Missing roof marker")
    s.haeld = 4.
    maze.loeb(s, {"m": (0, 0)}, [(1, 105), (17, 48), (9, 2)], [(999, 177., 4.), (79, -143., 4.)],
              [maze.L3], start=(12, 162), tid=2.65, L=16.,
              naar=lambda f, rest: rest < 70 and bool(verden.roede(f)))
    maze.status(s, "tag")
    s.haeld = 4.
    maze.loeb(s, {"r": [(-290, -21), (-240, 14), (-301, 6), (-260, 41)]},
              [(-49, -99), (-91, -92), (-137, -82)], [(999, -152., 4.), (143, -69., 14.)],
              [maze.L3], start=(0, 0), tid=3., L=18., sigt=1.)
    s.ned("l2")
    s.sov(.36)
    maze.status(s, "tag7")
    group = targets(s, 4, 1.1)
    near = sorted(range(4), key=lambda i: math.hypot(*group[i]))
    x, y, z = sorted(near[1:])
    maze.fokus(s, True)
    s.sov(.23)
    shoot(s, 7, group, .15, aim.focused, order=[x, y, near[0], z], taet=.16)
    # On a failed station let the controller context release all inputs.
    if (level(s.f) or 0.) > .08:
        maze.fokus(s, False)
    s.sov(.29)
    maze.status(s, "modmaal")


def finish(s):
    navigation.drej_til(s, -114., haev=-9., tid=.95, taet=5.)
    if s.vent(s.refs.finish, 1.1) is None:
        raise RuntimeError("Missing finish marker or targets still visible")
    maze.status(s, "sidste")
    path = [(192, 26), (206, -6), (173, -52), (145, -42), (77, -6), (37, -2), (0, 0)]
    navigation.gaa(s, {"m": (0, 0)}, path,
                   [(999, -136., -6.), (202, -151., -6.), (154, -65., -9.), (82, -108., -9.)],
                   tid=4.7, L=17., stop=False, naar=lambda f, rest: s.plads.p[0] < 61 or not hud.active(f))
    if hud.active(s.f):
        maze.loeb_i_maal(s, -110., (-163., -48.), lambda f: not hud.active(f), 3.7)
    s.stick("left", 0, 0)
    s.stick("right", 0, 0)
    if s.vent(s.refs.complete, 5.) is None:
        raise RuntimeError("No new Compound Master COMPLETE screen")


def route(s):
    s.haeld = 0.
    for step in (pistol, shotgun, rifle, roof, finish):
        step(s)
