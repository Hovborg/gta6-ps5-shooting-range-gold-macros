"""Loop Advanced. Start on the highlighted Restart Challenge tile."""
import hashlib
import json
from pathlib import Path

from . import c01
from .adspost import Post
from .faelles import baand
from .gl import Spil, now
from .kompasloeb import Loeb
from .kontrol import References
from .kortpost import KortPost
from .sigte import PISTOL, HAGL
from .vej import gaa
from .verden import roede, maerke
from .hud import active


def second_leg():
    data = Path(__file__).with_name("til-2.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != "e771ed91b9a9b3c50f196a8d89aedffe67a1e54f4a2fd3e8d10e22f7b3fdfa7c":
        raise ValueError("Unexpected movement tape for 02")
    return json.loads(data)


def drej(s, retning, haev=0., tid=.42, ben=()):
    """Drej det frie kamera til en retning paa det skraa kompas (kompas.angle, ikke rigtige grader)."""
    l = Loeb(s)
    l.koer(list(ben), [(0., retning, haev)], slut=tid)
    return l


# ---------------------------------------------------------------- 02
def ben2(s):
    s.op("l2")
    drej(s, 15.8, tid=.40)
    s.billede()
    baand(s, s.tape)


def post02(s):
    s.ned("l2")
    drej(s, -45., -1., tid=.5)
    p = Post(s, PISTOL, "02", 5)
    if p.klar(2.5) is None or p.koer(bekraeft=False) != 5:
        raise RuntimeError("Check pistol pickup and targets at 02")
    s.p = p


# ---------------------------------------------------------------- 03
R3 = dict(m=None, r=[(0, 0)])


def ben3(s):
    """Loebet begynder 0,07 s efter det sidste skud ved 02. Skiven ved 03 er (0, 0). Den staar bag muren til hoejre."""
    s.til(s.p.g.skudtid + .071)
    if s.p.kurs is None:
        raise RuntimeError("Missing compass at 02")
    s.log("slut2", round(s.p.retning(), 1))
    s.op("l2")
    s.pl = gaa(s, R3, [(-293, -38), (-245, -14), (-205, 8), (-186, 32)], [(999, 53.), (75, 94.)], [(.5, "l3", .083)],
               start=(-345, -45), sigt=0.)


def post03(s):
    s.ned("l2")
    q = s.p = KortPost(s, PISTOL, "03", [(0, 0, "h")], [0], p=s.pl.p)
    for n in range(4):
        if q.klar(1.5) is None:
            raise RuntimeError("No target at 03")
        if q.m[0].midset == q.sidst:
            break
        # Muren daekker: et skridt til venstre
        s.log("skridt03", n)
        s.stick("left", -.7, 0)
        s.sov(.22)
        s.stick("left", 0, 0)
    else:
        raise RuntimeError("Target at 03 is still behind cover")
    n = q.koer(8., laas=True, ud=41.8)
    s.resultat.setdefault("poster", {})["03"] = n
    if n < 1:
        raise RuntimeError("Post 03 er ikke ryddet")


# Pladser i kortenheder (oest, nord). m = den lyseroede prik, r = postens roede prikker. Se vej.py.
# Pladserne, figuren skal staa paa, er soelvturens.
R4 = dict(m=(0, 0), r=[(-26, 87), (0, 102), (-8, 158), (47, 136), (45, 79)])
R5 = dict(m=(0, 0))         # skiverne kommer foerst frem, naar haglgevaeret er taget
R6 = dict(m=None, r=[(0, 0)])
R8 = dict(m=(0, 0))
# Skiverne med den roede midtes slags: h = i hovedet, k = i kroppen (set paa soelvturens billeder)
T4 = [(-26, 87, "h"), (0, 102, "k"), (-8, 158, "k"), (47, 136, "k"), (45, 79, "h")]
T5 = [(33, 67, "h"), (76, 113, "k"), (53, 48, "h"), (96, 77, "k"), (131, 33, "k")]
T6 = [(0, 0, "h")]
T7 = [(74, -89, "h"), (42, -55, "h"), (36, -109, "h"), (20, -69, "h"), (-2, -113, "h"), (-7, -70, "h")]
R7 = dict(m=(11, -27), r=[q[:2] for q in T7])
L3 = (.09, "l3", .083)
LAD = (.6, "square", .083)


def skyd_post(s, navn, vaaben, T, orden, p=None, ud=None, haev=0., tid=12.):
    """Skyd posten. ud: naeste loebs retning. Der stoppes, hvis posten ikke er ryddet."""
    q = s.p = KortPost(s, vaaben, navn, T, orden, p=p)
    n = 0
    if q.klar(2.5) is not None:
        n = q.koer(tid, ud=ud, haev=haev)
    s.resultat.setdefault("poster", {})[navn] = n
    if n < len(T):
        raise RuntimeError(f"Post {navn} er ikke ryddet: {n} af {len(T)}")


# ---------------------------------------------------------------- 04
def ben4(s):
    s.op("l2")
    s.pl = gaa(s, R4, [(-168, -118), (-143, -80), (-104, -42), (-25, 14)], [(999, 42., 8.)], [L3, LAD],
               start=(-202, -170), sigt=0.)


def post04(s):
    s.ned("l2")
    s.billede()
    skyd_post(s, "04", PISTOL, T4, [4, 3, 1, 2, 0], s.pl.p, ud=28.)


# ---------------------------------------------------------------- 05
def ben5(s):
    s.op("l2")
    s.pl = gaa(s, R5, [(-60, 22), (-18, -1)], [(999, 28.)], [L3], start=(-87, 40), sigt=0.)


def post05(s):
    """Tag haglgevaeret paa bordet, naar teksten for det er fremme. Skiverne kommer frem 0,8 s efter trykket.

    L2 bremser figuren. Uden den glider hun 60 enheder forbi bordet."""
    s.ned("l2")
    fremme = lambda f: len(roede(f)) >= 4
    for n in range(5):
        if s.vent(lambda f: s.refs.shotgun(f) or fremme(f), .9 if n == 0 else .35, to=False) is None:
            s.op("l2")
            s.pl = gaa(s, R5, [(-18, -1)], [(999, 28.)], start=tuple(s.pl.p), tid=.9, sigt=0.)
            s.ned("l2")
            continue
        if fremme(s.f):
            break
        if n:
            s.op("l2")              # foerste gang proeves det med L2 nede
            s.sov(.07)
        s.ned("l1")
        s.op_senere("l1", now() + .083)
        t = now()
        s.sov(.035)
        s.ned("l2")
        # Teksten forsvinder 0,3 s efter trykket, naar vaabnet bliver taget. Staar den der stadig, proeves der igen
        s.vent(lambda f: fremme(f) or (s.t > t + .55 and s.refs.shotgun(f)), 1.7, to=False)
        s.log("taget05", n, round(now() - t, 2), fremme(s.f))
        if fremme(s.f):
            break
    if not fremme(s.billede()):
        raise RuntimeError("Shotgun pickup at 05 not confirmed")
    skyd_post(s, "05", HAGL, T5, [0, 1, 2, 3, 4], None, ud=110.)


# ---------------------------------------------------------------- 06
def ben6(s):
    s.op("l2")
    s.pl = gaa(s, R6, [(170, 165), (183, 105), (207, 50), (200, 10), (172, -13)], [(999, -165., 2.), (110, -140., 2.), (60, -90., 2.)],
               [L3, (.25, "square", .083)], start=(187, 215), sigt=0.)


def post06(s):
    s.ned("l2")
    s.billede()
    skyd_post(s, "06", HAGL, T6, [0], s.pl.p, ud=-125.)


# ---------------------------------------------------------------- 07
# Rammen er soelvturens plads ved 07 = (0, 0). Den lyseroede prik ligger bag afspaerringen i (11, -27), og muren med 07
# paa slutter i ca. (17, 38). Pladsen ved 06 er (27, 106).
def ben7(s):
    s.op("l2")
    p = s.p.p if s.p.p is not None else (172, -13)
    s.pl = gaa(s, R7, [(8, 64), (0, 38), (0, 0)], [(999, 132., 3.)], [L3], start=(p[0] - 167, p[1] + 122), sigt=0.)


def post07(s):
    s.ned("l2")
    s.billede()
    skyd_post(s, "07", HAGL, T7, [1, 0, 3, 2, 5, 4], None, ud=-126., tid=14.)


# ---------------------------------------------------------------- maal
def ben8(s):
    """Til maalet, der er (0, 0). Pladsen ved 07 er (226, 157). Loeb videre, til resultatet er paa skaermen."""
    s.op("l2")
    p = s.p.p if s.p.p is not None else (0, 0)
    s.pl = gaa(s, R8, [(166, 127), (76, 62), (0, 0), (-40, -30)], [(999, -126.)], [L3], start=(p[0] + 226, p[1] + 157),
               stop=False, tid=5., naar=lambda f, _: s.refs.complete(f))

    # Stop movement as soon as the result appears. A missed text match must
    # never start another crossing on a result screen.
    if not s.refs.complete(s.f):
        s.vent(s.refs.complete, .8, to=False)
    if not s.refs.complete(s.f):
        if maerke(s.f) is None or not active(s.f):
            raise RuntimeError("Finish marker unavailable")
        gaa(s, R8, [(0, 0), (25, 18)], [(999, -126.)], start=tuple(s.pl.p),
            stop=False, tid=1.6, naar=lambda f, _: s.refs.complete(f))
    s.stick("left", 0, 0)
    if not s.refs.complete(s.f) and s.vent(s.refs.complete, 2., to=False) is None:
        raise RuntimeError("No Loop Advanced result screen")


TRIN = (ben2, post02, ben3, post03, ben4, post04, ben5, post05, ben6, post06, ben7, post07, ben8)


def run(client, refs):
    tape = second_leg()
    with Spil(client, refs) as s:
        s.tape = tape
        if s.vent(refs.menu, 2.5) is None:
            raise RuntimeError("Highlight Restart Challenge on Loop Advanced")
        s.tryk("cross")
        start = s.vent(refs.entry, 9., fra=now() + 3.3)
        if start is None:
            raise RuntimeError("Start area not confirmed")
        if not c01.spil(s, start):
            raise RuntimeError("Check the scope, cards and wheel at 01")
        s.sov(.08)
        for step in TRIN:
            step(s)
    print("Loop Advanced COMPLETE. Check the time and medal on screen.")
