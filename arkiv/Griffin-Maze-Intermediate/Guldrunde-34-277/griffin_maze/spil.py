"""One attempt on Griffin Maze Intermediate, starting at Restart Challenge."""
import math

import cv2 as cv

from .gl import Spil, now
from .hud import active
from .hvidtekst import hvid as kan_tages
from .kikpap import KikPost
from .kortpost import U
from .maalfelt import loeb_i_maal
from .midtpost import MidtPost
from .navigation import Drejer, drej_til, gaa
from .parpost import ParPost
from .screens import FocusWait, References
from .sigte import PISTOL, HAGL
from .verden import kompas, roede, maerke, rem


L3 = (.08, "l3", .083)
LAD = (.03, "square", .083)


def status(s, name):
    frame = s.billede()
    s.log("status", name, kompas(frame), roede(frame), maerke(frame))
    return frame


class Tag:
    """Tag et vaaben i loeb: tryk L1, saa snart maerket er hvidt, og igen hvis det stadig er hvidt 0,4 s efter."""

    def __init__(self, s, navn, stands=False):
        self.s, self.navn, self.stands = s, navn, stands
        self.n, self.t = 0, -9.

    def __call__(self, f, rest=None):
        s = self.s
        if s.t > self.t + .40 and kan_tages(f):
            s.ned("l1")
            s.op_senere("l1", now() + .066)
            self.t = now()
            self.n += 1
            s.log("tager", self.navn, self.n)
            return self.stands
        return False


def saml_op(s, navn, fremme, timeout=3., sigt=.035, tag=None, imens=None, plads=None):
    """Staar ved bordet: tryk L1, naar vaabnet kan tages, og vent, til fremme(f) er sand. L2 trykkes sigt sekunder efter
    (None: foerst naar vaabnet er taget). imens: (retning, haev) at dreje kameraet til, mens hun tager vaabnet.
    plads: hvor prikken skal ligge set fra hende; kan vaabnet ikke tages efter 0,5 s, gaar hun derhen."""
    tag, t0 = tag or Tag(s, navn), now()
    slut, q, ret = t0 + timeout, None, t0 + .5
    while now() < slut:
        f = s.billede()
        if tag.n and fremme(f):
            if q:
                s.stick("right", 0, 0)
            s.log("taget", navn, tag.n, round(s.t - tag.t, 2))
            s.ned("l2")
            return True
        if tag.n and sigt is not None and now() > tag.t + sigt:
            s.ned("l2")
        if not tag.n and "l2" in s.nede and now() > t0 + .25:
            s.log("slipper sigtet", navn)       # mens der sigtes, ligger teksten uden for det felt, der laeses
            s.op("l2")
        if tag.n and imens:
            q = q or Drejer(*imens)
            h = kompas(f)
            if h is not None:
                q.se(s.t, h)
            if q.m is not None:
                s.stick("right", *q.naeste(now()))
        if s.t > tag.t + .40 and kan_tages(f):
            if tag.n and "l2" in s.nede:
                s.op("l2")
                s.sov(.07)
            tag(f)
        elif plads and not tag.n and s.t > ret:
            h = kompas(f)
            m = maerke(f, h) if h is not None else None
            d = m and (m[0] - plads[0], m[1] - plads[1])
            if d and math.hypot(*d) > 5:
                v = math.radians(math.degrees(math.atan2(*d)) - h)
                s.log("retter ind", navn, [round(x) for x in d])
                s.op("l2")
                s.stick("left", math.sin(v), -math.cos(v))
                s.sov(min(.5, .06 + math.hypot(*d) / 100))
                s.stick("left", 0, 0)
                s.sov(.12)
            ret = now() + .35
    return False


def loeb(s, ramme, sti, kamera, *a, **k):
    """Som gaa, men kameraets haeldning er i grader fra startstedets (op positiv), saa den passer fra post til post."""
    s.pl = gaa(s, ramme, sti, [(q[0], q[1], q[2] - s.haeld) for q in kamera], *a, **k)
    s.haeld = kamera[-1][2]
    return s.pl


def skyd_post(s, vaaben, navn, T, orden, p=None, ud=None, timeout=12., **k):
    q = s.p = MidtPost(s, vaaben, navn, T, orden, p=p, **k)
    if q.klar(3.) is None:
        raise RuntimeError(f"Post {navn} er ikke klar")
    s.resultat[navn] = q.koer(timeout, ud=ud)
    s.haeld -= math.degrees(q.v / U)
    s.log("haeldning", round(s.haeld, 1))


# ---------------------------------------------------------------- 01
S0, STREG = (270, -257), (262, -205)
R1 = dict(m=lambda f: (0, 0) if active(f) else STREG)
A = [(-107, 31, "k"), (-65, 46, "k"), (-135, 95, "k"), (-90, 101, "k")]      # set fra pladsen ved bordet


def ben1(s):
    """Over stregen, til venstre om den hvide mur og lige frem til bordet med pistolen."""
    tag = Tag(s, "pistol")
    loeb(s, R1, [(250, -185), (228, -135), (200, -108), (127, -62), (55, -26), (8, -12)],
               [(999, -14., 0.), (290, -56., 0.), (150, -77., 7.)], [L3], start=S0, tid=5., L=26., naar=tag)
    if not active(status(s, "ved_pistol")):
        raise RuntimeError("Missing HUD after the start")
    if not saml_op(s, "pistol", lambda f: len(roede(f)) >= 3, tag=tag):
        raise RuntimeError("Pistolen kunne ikke tages")


def post01(s):
    skyd_post(s, PISTOL, "01", A, [0, 1, 2, 3], ud=25., kor=((0, 40, 80, .85), (1, 20, 40, .8)))


# ---------------------------------------------------------------- 02
# Ramme 2: den lyseroede prik foran post 02 er (0, 0). Pladsen ved 01's bord er ca. (-157, -163)
R2 = dict(m=(0, 0))
B = [(55, 156, "k"), (84, 169, "k"), (118, 163, "k"), (130, 131, "k"), (130, 92, "k")]      # set fra pladsen


def ben2(s):
    """Til hoejre om toenden ved bordet og langs 01-vaeggen. Genlad undervejs: 3 skud tilbage, 5 skiver."""
    s.op("l2")
    s.ladt = now() + 2.42
    loeb(s, R2, [(-120, -133), (-60, -66), (-6, -6)], [(999, 40., 4.), (110, 18., 5.)], [L3, LAD], start=(-157, -163), tid=4., L=30., sigt=0.)
    status(s, "ved_02")


def post02(s):
    # Foerste skud gaar foerst af 0,54-0,59 s efter L2, naar hun har loeftet pistolen
    skyd_post(s, PISTOL, "02", B, [0, 1, 2, 3, 4], ud=90., hk=10500., tidligst=max(s.ladt, now() + .52), kor=((1, 6, 20, .7),))
    s.op("l2")


# ---------------------------------------------------------------- 03
# Ramme 2 fortsat: bordet med haglgevaeret
HAGLET = (294, 13)
R3 = dict(m=HAGLET)


def ben3(s):
    """Uden om 02-vaeggens hoejre ende, mellem toenden og SHOTGUN-vaeggen og op til bordet. Gaar hun forbi, koster det 20 s."""
    loeb(s, R3, [(60, -77), (165, -75), (210, -70), (240, -40), (266, 20)], [(999, 92., 5.), (130, 30., 5.)], [L3], start=tuple(s.p.p), tid=5., L=30., sigt=0.)
    s.ned("l2")
    status(s, "ved_hagl")
    if not saml_op(s, "hagl", lambda f: len(roede(f)) >= 3):
        raise RuntimeError("Haglgevaeret kunne ikke tages")


def kort_skiver(s, n, timeout=1.5):
    """Skivernes pladser set fra figuren, som hun staar nu (middel af tre billeder), fra venstre mod hoejre."""
    R, slut = [], now() + timeout
    while now() < slut:
        f = s.billede()
        h = kompas(f)
        q = sorted(roede(f, h), key=lambda p: rem(math.degrees(math.atan2(*p)) - h)) if h is not None else []
        if len(q) == n and (not R or max(math.dist(a, b) for a, b in zip(R[-1], q)) < 8):
            R.append(q)
            if len(R) == 3:
                T = [tuple(sum(r[i][j] for r in R) / 3 for j in (0, 1)) for i in range(n)]
                s.log("skiver", [[round(v) for v in p] for p in T])
                return T
        else:
            R = [q] if len(q) == n else []
    raise RuntimeError("Unstable target markers at 03")


def post03(s):
    T = kort_skiver(s, 4)
    skyd_post(s, HAGL, "03", [(x, y, "k") for x, y in T], list(range(len(T))), p=(0, 0), ud=95., hk=11100., taet=.26, kor=((0, 10, 45, 1.5),))
    s.op("l2")


# ---------------------------------------------------------------- 04
# Ramme 4: riflens lyseroede prik er (0, 0). Gennemgangens rute: (-307, 6), (-113, 34), (-19, 26)
R4 = dict(m=(0, 0))


def ben4(s):
    """Tilbage uden om toenderne ved 03-vaeggens venstre ende, langs vaeggen mod oest og hen til bordet med riflen."""
    if s.vent(lambda f: kompas(f) is not None and maerke(f) is not None, 1.5) is None:
        status(s, "mangler03")
        raise RuntimeError("Post 03 er ikke ryddet")
    status(s, "fra03")
    loeb(s, R4, [(-288, 75), (-284, 38), (-266, 18), (-200, 12), (-114, 18), (-40, 20), (-14, 16)], [(999, 95., 5.), (150, 76., 6.5)],
         [(1.1, "l3", .083)], tid=4.5, L=28., sigt=0.)
    s.op("l2")
    status(s, "ved_riffel")
    if not saml_op(s, "riffel", lambda f: len(roede(f)) >= 5, sigt=None, imens=(73., 0.), plads=(40, -30)):
        raise RuntimeError("Riflen kunne ikke tages")
    f = s.billede()
    s.pl4 = plads04(roede(f))
    s.log("plads04", [round(float(v)) for v in s.pl4], "kamera", kompas(f))


# Kikkerten: 51,33 billedpunkter pr. grad. Hovederne set fra P0: (x, y, slags, hoved-krop, afstand).
# 4 og 7 staar skjult bag 3 og 6, til de er vaeltet
PPG, P0, BR0 = 51.33, (-32, 32), 78.5
D = {1: (-347, -91, "h", 102, 327), 2: (-139, -125, "h", 93, 381), 3: (82, -111, "h", 130, 277), 4: (102, -92, "h", 87, 417),
     5: (305, -147, "h", 84, 405), 6: (711, -103, "h", 122, 285), 7: (713, -112, "h", 87, 408), 8: (928, -93, "h", 98, 365)}


def enhed(g):
    return math.sin(math.radians(g)), math.cos(math.radians(g))


Q = {n: tuple(p + v[4] * e for p, e in zip(P0, enhed(BR0 + v[0] / PPG))) for n, v in D.items()}


def plads04(R):
    """Hendes plads ud fra de fire naere skiver paa kortet. De fjerne laeses op til 30 enheder forkert."""
    c = []
    for n in (1, 2, 3, 6):
        d = [(Q[n][0] - r[0], Q[n][1] - r[1]) for r in R]
        d = [p for p in d if math.dist(p, P0) < 22]
        if d:
            c.append(min(d, key=lambda p: math.dist(p, P0)))
    return tuple(sorted(p[i] for p in c)[len(c) // 2] for i in (0, 1)) if len(c) >= 2 else P0


def skabelon04(P):
    """Hovedernes pladser i kikkerten, naar hun staar i P."""
    T = {}
    for n, (x, y, a, hk, d) in D.items():
        r = Q[n][0] - P[0], Q[n][1] - P[1]
        T[n] = PPG * (math.degrees(math.atan2(*r)) - BR0), y, a, hk
    return T


def post04(s):
    T = skabelon04(s.pl4)
    h = kompas(s.f)
    # 7 og 4 tages til sidst, naar de skiver, der skjuler dem, er vaeltet, og roegen er lettet
    orden = [1, 2, 3, 5, 6, 8, 7, 4]
    for n in range(3):
        q = s.k = KikPost(s, "04", T, orden, {2: 30., 3: 45., 5: 28., 8: 7.}, laer=True)
        if not q.aabn((PPG * ((h if h is not None else 70.) + 2. - BR0), -60), timeout=1.6 if n == 0 else 3.2, r=250., delvis=n > 0):
            raise RuntimeError("Kikkerten aabnede ikke")
        if n == 0:
            fokus(s, True)
        s.resultat["04"] = q.koer({4: .7, 7: .9}, efter={8: lambda: fokus(s, False)})
        fokus(s, False)
        s.til(q.g.skudtid + .12)
        s.op("l2")
        s.ned("square")             # magasinet rummer 10, og der er 11 skiver paa 04 og 05
        s.op_senere("square", now() + .083)
        orden = mangler04(s, q.g.skudtid)
        if not orden:
            break
        if n == 2:
            raise RuntimeError("Still standing at 04 after three passes")
        s.log("staar endnu", "04", orden)
        h = drej_til(s, BR0 + T[orden[0]][0] / PPG - 2., tid=1.2, taet=2.)      # saa skiven er midt i kikkerten


def ryddet04(f):
    """Skiverne paa 05 vises foerst paa kortet, naar 04 er ryddet. Set fra riffelbordet ligger de i nederste hoejre hjoerne."""
    return int(cv.countNonZero(cv.inRange(f[630:716, 270:316], (0, 0, 158), (125, 109, 255)))) > 100


def mangler04(s, skudt):
    """Hvilke skiver viser kortet efter sidste skud? -> numre fra venstre mod hoejre"""
    foer, rene, slut = None, 0, now() + 1.6
    while now() < slut:
        f = s.billede(skudt + .42)
        h = kompas(f)
        if h is None:
            continue
        rene = rene + 1 if ryddet04(f) else 0
        if rene >= 2:
            return []
        R = sorted([round(v) for v in r] for r in roede(f, h))
        if R and R == foer:
            ud = []
            for r in R:
                c = [(abs(rem(math.degrees(math.atan2(*r)) - math.degrees(math.atan2(q[0] - s.pl4[0], q[1] - s.pl4[1])))), n)
                     for n, q in Q.items() if n not in ud]
                ud.append(min(c)[1])
            return sorted(ud, key=lambda n: D[n][0])
        foer = R
    raise RuntimeError("Cannot confirm station 04")


# ---------------------------------------------------------------- 05
# De tre skiver paa 05 kan rammes fra riffelbordet. Hovederne set derfra i kikkerten; sigtet
# staar i (0, 0), naar kompasset viser 171,5 grader, og flytter sig ca. 59 punkter pr. kompasgrad.
T5 = {1: (-178, -148, "l", 67), 2: (100, -80, "l", 79), 3: (267, -164, "l", 62)}


def post05(s):
    """Genladningen er begyndt. Drej mod syd imens, og skyd de tre skiver herfra."""
    if not ryddet04(status(s, "fra04")) and s.vent(ryddet04, .6) is None:
        raise RuntimeError("No targets for 05")
    rest = [1, 2, 3]
    for n in range(4):
        v = 171.5 + T5[rest[0]][0] / 59.
        if n == 0:
            drej_til(s, v, tid=1.3, taet=1.5)
            s.sov(.26)                              # kompasset halter; genladningen varer alligevel laengere
            h = kompas(s.billede())
            if h is not None and abs(h - v) > 1.6:
                drej_til(s, v, tid=.5, taet=1.2)
                s.sov(.2)
                s.billede()
        else:                                       # peg paa en skive, der staar endnu
            s.log("staar endnu", "05", rest)
            drej_til(s, v, tid=.8, taet=2.)
        h = kompas(s.f)
        q = s.k = ParPost(s, "05", T5, rest)
        if not q.aabn((59. * ((h if h is not None else v) - 171.5), -30.)):
            raise RuntimeError("Kikkerten aabnede ikke ved 05")
        q.raekke()
        s.resultat["05"] = sum(q.en(nr) for nr in q.orden)
        s.til(max(now(), q.g.skudtid + .12))
        s.op("l2")
        f = s.vent(lambda f: kompas(f) is not None and (maerke(f) is not None or roede(f)), 1.5)
        status(s, f"efter05_{n}")
        if f is not None and maerke(f) is not None:
            return
        rest = [k for k in (1, 2, 3) if k not in q.skudt] or [1, 2, 3]
    raise RuntimeError("Post 05 er ikke ryddet")


# ---------------------------------------------------------------- maal
R6 = dict(m=(0, 0))


def maal(s):
    """Use the map to reach the gap, then steer by the pink finish zone."""
    if not active(s.billede()):
        raise RuntimeError("Missing HUD before the finish")
    s.pl = gaa(s, R6, [(200, 285), (190, 262), (186, 235), (180, 205), (167, 184), (140, 168), (100, 157), (60, 146), (0, 130)],
               [(999, -160.)], tid=5., L=28., stop=False, naar=lambda f, rest: s.plads.p[0] < 100)
    if s.pl.p[0] >= 100:
        raise RuntimeError("Did not reach the gap at the finish")
    crossed = loeb_i_maal(s, -156., (-200., -140.), lambda f: not active(f), 5.)
    s.stick("left", 0, 0)
    if not crossed or s.vent(s.refs.complete, 5.) is None:
        raise RuntimeError("No new Maze Intermediate COMPLETE screen")


def fokus(s, til):
    """Focus (L3+R3, mens L2 holdes): spillets ur gaar .15 gange, mens hun sigter, skyder og lader i normalt tempo."""
    if til == bool(getattr(s, "fok", None)):
        return
    s.ned("l3"), s.ned("r3")
    s.sov(.082)
    s.op("l3"), s.op("r3")
    s.fok = now() if til else None
    s.log("fokus", til)


TRIN = (ben1, post01, ben2, post02, ben3, post03, ben4, post04, post05, maal)


def run(client, refs):
    # The Focus meter can take longer than one 100-second gameplay session.
    # Bound each part separately and require fresh frames at every handover.
    focus = FocusWait()
    for phase in range(2):
        with Spil(client, refs) as s:
            if phase == 0:
                if s.vent(refs.menu, 2.5) is None:
                    raise RuntimeError("Highlight Restart Challenge on Maze Intermediate")
                s.tryk("cross")
            check = refs.entry if phase == 0 else refs.waiting
            if s.vent(check, 12., fra=now() + (2. if phase == 0 else 0.)) is None:
                raise RuntimeError("Maze starting line not confirmed")
            if focus.wait(s, 60.):
                drej_til(s, -13., tid=1.5, taet=2.)
                s.sov(.4)
                break
    else:
        raise RuntimeError("Focus did not recharge behind the starting line")
    with Spil(client, refs) as s:
        if s.vent(refs.ready, 2.) is None:
            raise RuntimeError("Check Focus and the starting line")
        s.haeld = 0.
        for step in TRIN:
            step(s)
    print("Maze Intermediate COMPLETE. Check the time and medal on screen.")
    return True
