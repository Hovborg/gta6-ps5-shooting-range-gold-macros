"""One Griffin Maze Advanced attempt from Restart Challenge with HDMI feedback."""
import cv2 as cv

from . import duke, hvidtekst, kompasloeb, kortpost, midtpost, navigation, sigte, vej
from . import spil as maze
from .advanced_screens import FocusWait, References
from .capture import Round
from .gl import now
from .verden import path_point

__all__ = ["References", "run"]


class Post(midtpost.MidtPost):
    """Keep the first head lock when the torso enters the aim window."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.navn == "02":
            self.taet = .205
            self.kor = ((1, 6, 20, .89),)

    def flyt(self, ex, ey, q=1.):
        if self.navn in ("01", "02") and ex * ex + ey * ey < 3.35 ** 2:
            return 0
        return super().flyt(ex, ey, q)

    def se(self, f, t):
        a = self.nu
        hold = a and a.valg == "h" and self.navn == "01"
        ok = super().se(f, t)
        if hold and ok and a.valg == "k" and a.set == t and a.mid == (0., 0.):
            x, y = a.pil
            d = self.hk / (a.Y + midtpost.KB) * a.sforhold * a.k
            if abs(y - d) < 13 and abs(x) < 14:
                a.pil = (x, y - d)
                a.valg = "h"
                a.vh -= d * a.k
        return ok


def pickup(f):
    return hvidtekst.hvid(cv.convertScaleAbs(f, alpha=1.20))


# loop_player gives this attempt its own module namespace. The offsets are
# for the captured HDMI route, including the compass and position estimators.
maze.MidtPost = Post
maze.kan_tages = pickup
navigation.LAG = vej.LAG = kompasloeb.LAG = .197
for module in (sigte, midtpost, kortpost):
    module.SET = .201
    module.SKUD = .215


def post01(s):
    maze.skyd_post(s, maze.PISTOL, "01", maze.A, [0, 1, 2, 3], ud=25., taet=.175,
                   kor=((0, 40, 80, .85), (1, 20, 40, .8)))


def shotgun(s):
    targets = maze.kort_skiver(s, 4, timeout=.50)
    maze.skyd_post(s, maze.HAGL, "03", [(x, y, "k") for x, y in targets],
                   list(range(len(targets))), p=(0, 0), ud=95., hk=11100., taet=.27,
                   kor=((0, 10, 45, 1.10), (0, 56, 180, 1.21)))
    s.op("l2")


def rifle(s):
    duke.sigt(s, "04", fokus=True)


def finish_start(s):
    # At 05 the pink marker can be pinned to the right edge. Its direction is
    # useful but its distance is not. Give it half a second to move inwards.
    deadline = now() + .5
    while True:
        f = s.billede()
        if not maze.active(f) or maze.roede(f):
            raise RuntimeError("Check the HUD and remaining targets at 05")
        if maze.maerke(f) is not None:
            return None
        if now() >= deadline:
            marker = path_point(f)
            heading = maze.kompas(f)
            if marker and marker[0] >= 134 and heading is not None and abs(heading - 171.) < 20:
                return (200, 285)
            raise RuntimeError("No confirmed finish marker at 05")


def finish(s):
    start = finish_start(s)
    s.pl = maze.gaa(s, maze.R6, [(200, 285), (190, 262), (186, 235), (180, 205),
                                (167, 184), (140, 168), (100, 157), (60, 146), (0, 130)],
                    [(999, -160.)], start=start, tid=5., L=28., stop=False, naar=lambda f, rest: s.plads.p[0] < 100)
    if s.pl.p[0] >= 100:
        raise RuntimeError("Did not reach the gap at the finish")
    crossed = maze.loeb_i_maal(s, -156., (-200., -140.), lambda f: not maze.active(f), 5.)
    s.stick("left", 0, 0)
    if not crossed or s.vent(s.refs.complete, 5.) is None:
        raise RuntimeError("No new Maze Advanced COMPLETE screen")


STEPS = (maze.ben1, post01, maze.ben2, maze.post02, maze.ben3, shotgun,
         maze.ben4, rifle, duke.fem, finish)


def route(s):
    s.haeld = 0.
    s.on_course = True
    for step in STEPS:
        step(s)
        # Do not head to the next pickup until its marker is visible.
        if (step in (post01, maze.post02, shotgun) and maze.maerke(s.billede()) is None
                and s.vent(lambda f: maze.maerke(f) is not None, .6) is None):
            raise RuntimeError("Missing next station marker")


def run(client, refs):
    # Each controller context has its own 100-second timeout. Only restart
    # once, even when recharging Focus takes more than one context.
    focus = FocusWait()
    for phase in range(2):
        with Round(client, refs) as s:
            if phase == 0:
                if s.vent(refs.menu, 2.5) is None:
                    raise RuntimeError("Highlight Restart Challenge on Maze Advanced")
                s.tryk("cross")
            if s.vent(refs.entry, 12., fra=now() + (2. if phase == 0 else 0.)) is None:
                raise RuntimeError("Maze starting line not confirmed")
            s.on_course = True
            if focus.wait(s, 65.):
                break
    else:
        raise RuntimeError("Focus did not recharge behind the starting line")
    with Round(client, refs) as s:
        if s.vent(refs.ready, 2.) is None:
            raise RuntimeError("Check Focus and the starting line")
        route(s)
    print("Maze Advanced COMPLETE. Check the time and medal on screen.")
    return True
