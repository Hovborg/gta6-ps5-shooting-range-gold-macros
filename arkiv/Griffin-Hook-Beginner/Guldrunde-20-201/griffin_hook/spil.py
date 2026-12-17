"""One attempt at Griffin Hook Beginner from Restart Challenge."""
from . import hjulet, hjulpost, kikkert, kikpost
from .gl import Spil, now
from .hud import active
from .kortpost import KortPost
from .screens import References
from .sigte import PISTOL, HAGL
from .vej import gaa
from .verden import kompas, roede

L3 = (.08, "l3", .083)


# ---------------------------------------------------------------- 01 og 02
# Alt er i rammen A: post 01's venstre skive er (0, 0). Pistolen ligger i (81, -238), startstregens prik i (61, -260).
A = [(0, 0, "k"), (26, 19, "k"), (57, 29, "k")]
B = [(327, -114, "k"), (335, -144, "k"), (329, -173, "k")]
PISTOLEN, STREG, S0 = (81, -238), (61, -260), (40, -297)
RA = dict(m=lambda f: PISTOLEN if active(f) else STREG, r=[q[:2] for q in A])


class Tag:
    """Tag et vaaben i loeb: tryk L1, saa snart maerket er hvidt, og igen hvis det stadig er hvidt 0,4 s efter."""

    def __init__(self, s, navn, stands=False):
        self.s, self.navn, self.stands = s, navn, stands
        self.n, self.t = 0, -9.

    def __call__(self, f, rest=None):
        s = self.s
        if s.t > self.t + .40 and s.refs.pickup(f):
            s.ned("l1")
            s.op_senere("l1", now() + .066)
            self.t = now()
            self.n += 1
            s.log("tager", self.navn, self.n)
            return self.stands
        return False


def ben1(s):
    """Lige mod pistolen, L1 naar den kan naas, og saa gennem aabningen til pladsen, hvor baade 01 og 02 kan ses."""
    tag = Tag(s, "pistol", True)
    gaa(s, RA, [(72, -252), (90, -190)], [(999, 20.)], [L3], start=S0, tid=3., L=20., stop=False, naar=tag)
    if not tag.n:
        raise RuntimeError("Pistolen kunne ikke tages")
    tag.stands = False
    s.pl = gaa(s, RA, [(50, -232), (46, -205), (50, -178), (64, -136)], [(999, 1.), (90, -12.)], [L3], tid=4., L=26., sigt=0., naar=tag)


def post01(s):
    s.ned("l2")
    q = s.p = KortPost(s, PISTOL, "01", A, [2, 1, 0], p=s.pl.p)
    if q.klar(3.) is None:
        raise RuntimeError("Post 01 er ikke klar")
    s.resultat["01"] = q.koer(10., ud=81.)


def post02(s):
    p = s.p.p
    q = s.p = KortPost(s, PISTOL, "02", B, [0, 1, 2], p=p)
    if q.klar(3.) is None:
        raise RuntimeError("Post 02 er ikke klar")
    s.resultat["02"] = q.koer(10., ud=45.)
    s.op("l2")


# ---------------------------------------------------------------- 03
RIFFEL = (220, 45)
RR = dict(m=RIFFEL)


def saml_op(s, navn, fremme, timeout=3., sigt=.035):
    """Staar ved bordet: tryk L1, naar vaabnet kan tages, og vent, til fremme(f) er sand.

    sigt: saa laenge efter L1 trykkes L2. Holder hun en riffel, skal hun foerst have byttet: ellers aabner kikkerten,
    og saa forsvinder baade kortet og teksten for vaabnet."""
    tag, slut = Tag(s, navn), now() + timeout
    while now() < slut:
        f = s.billede()
        if tag.n and fremme(f):
            s.log("taget", navn, tag.n, round(s.t - tag.t, 2))
            s.ned("l2")
            return True
        if tag.n and now() > tag.t + sigt:
            s.ned("l2")
        if s.t > tag.t + .40 and s.refs.pickup(f):
            if tag.n:
                s.op("l2")          # foerste gang proeves det, som hun staar
                s.sov(.07)
            tag(f)
    return False


def ben3(s):
    """Forbi den sorte mur mellem 01 og 03 og hen foran bordet med riflen."""
    s.pl = gaa(s, RR, [(95, -125), (172, -62), (205, -18), (214, 24)], [(999, 47.), (120, -11.)], [L3], start=s.p.p, tid=5., sigt=0.)
    s.ned("l2")                     # L2 bremser. Uden den glider hun 60 enheder videre efter loeb med L3
    s.billede()
    if not saml_op(s, "riffel", lambda f: len(roede(f)) >= 2):
        raise RuntimeError("Riflen kunne ikke tages")
    s.billede()


# Offset from the wheel hub in scope pixels, left body and right head.
VENSTRE = (-250, -141)
HOVED = (308, -248)         # hoejre papskives hoved
hjulet.R, hjulet.C = 123.5, 20.7


def post03(s):
    """To papskiver og hjulet med fem plader. Riflen har samme kikkert som paa Loop."""
    g = kikpost.aabn(s)
    if g is None:
        raise RuntimeError("Kikkerten aabnede ikke")
    f = s.billede()
    fund = kikkert.find(f, "hjul", graense=.20)
    r = hjulet.tilpas(fund, [0, 1, 2, 3, 4], 0., (520, 454)) if len(fund) >= 2 else None
    nav = (r[0][0] - 640, r[0][1] - 360) if r and r[2] >= 2 else (-120, 94)
    s.log("nav", [round(v) for v in nav], r and r[2])
    ved = lambda q: (nav[0] + q[0], nav[1] + q[1])
    q = kikpost.skyd(s, g, "hoejre", ved(HOVED), "h")
    if not q:
        raise RuntimeError("Cannot locate the right target at 03")
    nav = q[0] - HOVED[0], q[1] - HOVED[1]
    # Hjulet: sigt foerst paa den oeverste plade
    g.flyt(nav[0] - g.pos[0], nav[1] - hjulet.R - g.pos[1])
    n = hjulpost.skyd(s, g, (640, 360 + hjulet.R))
    if not n:
        raise RuntimeError("Unconfirmed wheel at 03")
    nav = n[0] - 640 + g.pos[0], n[1] - 360 + g.pos[1]
    if not kikpost.skyd(s, g, "venstre", ved(VENSTRE)):
        raise RuntimeError("Cannot locate the left target at 03")
    s.til(g.skudtid + .10)
    s.op("l2")


# ---------------------------------------------------------------- 04 og maalet
HAGLET = (415, 25)
RH = dict(m=HAGLET)
D = [(446, 163, "k"), (461, 117, "k"), (498, 154, "k"), (514, 123, "k")]
# Maalet er (0, 0). Pladsen ved bordet er ca. (-88, 80)
RM, MAALET = dict(m=(0, 0)), (507, -92)


def ben4(s):
    """Gennem gangen mellem 03's mur og den sorte mur og hen foran bordet med haglgevaeret."""
    if s.vent(lambda f: kompas(f) is not None and not roede(f), 1.2) is None:
        raise RuntimeError("Post 03 er ikke ryddet")
    s.pl = gaa(s, RH, [(262, 6), (312, 8), (372, 0), (431, -12)], [(999, 60.), (110, -10.)], [L3], start=tuple(s.pl.p), tid=5., sigt=0.)
    s.op("l2")                      # L2 bremser, men riflens kikkert maa ikke naa at aabne
    s.billede()
    if not saml_op(s, "hagl", lambda f: len(roede(f)) >= 3, sigt=.40):
        raise RuntimeError("Haglgevaeret kunne ikke tages")


def post04(s):
    q = s.p = KortPost(s, HAGL, "04", D, [0, 1, 2, 3], p=s.pl.p)
    if q.klar(3.) is None:
        raise RuntimeError("Post 04 er ikke klar")
    s.resultat["04"] = q.koer(12., ud=75.)
    s.op("l2")


def maal(s):
    """Uden om 04-murens hoejre ende og gennem maalet ved det roede flag."""
    x, y = s.p.p[0] - MAALET[0], s.p.p[1] - MAALET[1]
    if not active(s.billede()):
        raise RuntimeError("Missing HUD before the finish")
    s.pl = gaa(s, RM, [(-78, 28), (-42, -4), (2, -6), (60, -6)], [(999, 75.)], [L3], start=(x, y), stop=False, tid=4.,
               naar=lambda f, rest: not active(f))
    s.stick("left", 0, 0)
    if s.vent(s.refs.complete, 5.) is None:
        raise RuntimeError("No Hook Beginner result screen")


TRIN = (ben1, post01, post02, ben3, post03, ben4, post04, maal)


def run(client, refs):
    with Spil(client, refs) as s:
        if s.vent(refs.menu, 2.5) is None:
            raise RuntimeError("Highlight Restart Challenge on Hook Beginner")
        s.tryk("cross")
        if s.vent(refs.entry, 12., fra=now() + 2.) is None:
            raise RuntimeError("Start area not confirmed")
        for step in TRIN:
            step(s)
    print("Hook Beginner COMPLETE. Check the time and medal on screen.")
    return True
