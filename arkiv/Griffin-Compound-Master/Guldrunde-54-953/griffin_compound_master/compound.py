"""One Compound Master run with PsConnector input and external 1080p60 HDMI."""

import cv2 as cv

from . import aim, hud, hvidtekst, kortpost, markers, midtpost, navigation, verden
from . import spil as maze
from .bro import NoView
from .capture import Round
from .compound_screens import References as Screens, aiming
from .gl import now
from .route import route

RESUME = ("options", .083)


class References(Screens):
    def __init__(self):
        super().__init__()
        aim.configure()


def pickup(f):
    panel = f.copy()
    panel[330:690, 300:1276] = cv.convertScaleAbs(f[330:690, 300:1276], alpha=1.45)
    return hvidtekst.hvid(panel)


# The archive loader isolates these readers for one attempt.
maze.kan_tages = pickup
midtpost.sigter = aiming
navigation.find = markers.position
verden.clusters = kortpost.clusters = markers.clusters
verden.path_point = markers.path_point


class CompoundRound(Round):
    def billede(self, efter=0.):
        try:
            return super().billede(efter)
        except NoView as exc:
            if str(exc) == "Unexpected screen change during Maze Advanced":
                raise NoView("Unexpected screen change during Compound Master") from exc
            raise


def charge(s, seconds):
    start = nudge = now()
    count = 0
    while now() - start < seconds:
        frame = s.billede()
        if hud.active(frame):
            raise RuntimeError("Timer started while waiting for Focus")
        if now() - nudge > 1.3 and verden.kompas(frame) is not None and not s.refs.waiting(frame):
            raise RuntimeError("Lost starting line")
        count = count + 1 if s.refs.ready(frame) else 0
        if count >= 45:
            return True
        if now() - nudge > 12:
            if not s.refs.waiting(frame):
                raise RuntimeError("Cannot confirm the starting line")
            nudge = now()
            for x in (1, -1):
                s.stick("right", x, 0)
                s.sov(.05)
                s.stick("right", 0, 0)
                s.sov(.12)
            navigation.drej_til(s, 116., tid=.86, taet=2.)
    return False


def prepare(client, refs):
    # Reopen capture only between charge windows to respect the 100 s session limit.
    for phase, seconds in enumerate((65., 65., 70.)):
        with CompoundRound(client, refs) as s:
            if phase == 0:
                if s.vent(refs.menu, 2.) is None:
                    raise RuntimeError("Highlight Map at the Compound Master starting line")
                s.tryk(*RESUME)
            if s.vent(refs.waiting, 3., fra=now() + (.78 if phase == 0 else 0.)) is None:
                raise RuntimeError("Compound Master starting line not confirmed")
            s.on_course = True
            if charge(s, seconds):
                navigation.drej_til(s, 116., tid=1.5, taet=2.)
                s.sov(.4)
                return
    raise RuntimeError("Focus did not recharge behind the starting line")


def run(client, refs):
    prepare(client, refs)
    with CompoundRound(client, refs) as s:
        if s.vent(refs.ready, 2.) is None:
            raise RuntimeError("Check Focus and the starting line")
        s.on_course = True
        route(s)
    print("Compound Master COMPLETE. Check the time and medal on screen.")
    return True
