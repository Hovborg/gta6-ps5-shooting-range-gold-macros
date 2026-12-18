"""One Compound Advanced attempt using a 1080p60 HDMI feed and PsConnector."""
import cv2 as cv

from . import aim, hvidtekst, kontrol, kortpost, navigation, verden, vej
from . import spil as maze
from .bro import NoView
from .capture import Round
from .compound_screens import References as Screens
from .gl import now
from .route import route
from .screens import FocusWait

__all__ = ["References", "run"]


class References(Screens):
    def __init__(self):
        super().__init__()
        aim.configure()


def pickup(f):
    return hvidtekst.hvid(cv.convertScaleAbs(f, alpha=1.19))


def map_colors(f):
    # Only normalise the HDMI red dots for the two minimap readers.
    roi = f[535:710, :310]
    mask = cv.inRange(roi, (0, 0, 180), (129, 135, 255))
    out = f.copy()
    out[535:710, :310][mask != 0] = (60, 65, 240)
    return out


def position(anchors, f, heading, estimate=None):
    if callable(anchors.get("m")):
        anchors = dict(anchors, m=anchors["m"](f))
    return vej.find(anchors, f, heading, estimate)


def clusters(f):
    return kontrol.clusters(map_colors(f))


def path_point(f):
    return kontrol.path_point(map_colors(f))


# Each attempt has its own modules. Keep the original turn and recoil constants.
maze.kan_tages = pickup
navigation.find = position
verden.clusters = kortpost.clusters = clusters
verden.path_point = path_point


class CompoundRound(Round):
    def billede(self, efter=0.):
        try:
            return super().billede(efter)
        except NoView as exc:
            if str(exc) == "Unexpected screen change during Maze Advanced":
                raise NoView("Unexpected screen change during Compound Advanced") from exc
            raise


def prepare(client, refs):
    # Bound each controller context to less than the shared 100 s timeout.
    # Re-open capture as needed while charging, without another menu action.
    focus = FocusWait()
    for phase, seconds in enumerate((65., 65., 70.)):
        with CompoundRound(client, refs) as s:
            first = phase == 0
            if first:
                if s.vent(refs.menu, 2.5) is None:
                    raise RuntimeError("Highlight Restart Challenge on Compound Advanced")
                s.tryk("cross")
            if s.vent(refs.waiting, 12., fra=now() + (2. if first else 0.)) is None:
                raise RuntimeError("Compound Advanced starting line not confirmed")
            s.on_course = True
            if focus.wait(s, seconds):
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
    print("Compound Advanced COMPLETE. Check the time and medal on screen.")
    return True
