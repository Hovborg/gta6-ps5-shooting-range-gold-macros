"""One Compound Intermediate attempt from Map at the original start line."""

import cv2 as cv

from . import hvidtekst, kompasloeb, kortpost, midtpost, navigation, sigte, vej
from . import spil as maze
from .bro import NoView
from .capture import Round
from .compound_screens import References, brighten
from .gl import now
from .route import route

__all__ = ["RESUME", "References", "run"]
RESUME = ("options", 0.083)

# The loader isolates these shared readers and timings for each attempt.
navigation.LAG = vej.LAG = kompasloeb.LAG = 0.197
for module in (sigte, midtpost, kortpost):
    module.SET = 0.201
    module.SKUD = 0.215


def pickup(f):
    return hvidtekst.hvid(cv.convertScaleAbs(f, alpha=1.20))


def position(anchors, f, heading, estimate=None):
    # The first pink dot marks the start until the timer appears.
    if callable(anchors.get("m")):
        anchors = dict(anchors, m=anchors["m"](f))
    return vej.find(anchors, f, heading, estimate)


class CompoundRound(Round):
    def billede(self, efter=0.0):
        try:
            self.f = brighten(super().billede(efter))
        except NoView as error:
            if str(error) == "Unexpected screen change during Maze Advanced":
                raise NoView("Unexpected screen change during Compound Intermediate") from error
            raise
        return self.f


def attempt(s):
    if s.vent(s.refs.menu, 2.0) is None:
        raise RuntimeError("Pause on Map at the Compound Intermediate starting line")
    s.tryk(*RESUME)
    if s.vent(s.refs.ready, 3.0, fra=now() + 0.78) is None:
        raise RuntimeError("Check the original starting line and Focus")
    s.on_course = True
    s.haeld = 0.0
    route(s)
    if s.vent(s.refs.complete, 5.0) is None:
        raise RuntimeError("No Compound Intermediate COMPLETE screen")


def run(client, refs):
    maze.kan_tages = pickup
    maze.active = refs.active
    navigation.find = position
    with CompoundRound(client, refs) as s:
        attempt(s)
    print("Compound Intermediate COMPLETE. Check the time and medal on screen.")
    return True
