"""Run one Villa Intermediate attempt from Restart Challenge. No automatic retry."""

import cv2 as cv
import numpy as np

from . import verden
from .bro import NoView
from .capture import Round
from .gl import now
from .kompas import north_icon, finish_north_icon
from .kontrol import edges
from .route import banen
from .screens import References as ChallengeScreens
from .syn import icon
from .vision import frame


class References(ChallengeScreens):
    def __init__(self):
        menu = frame("restart.png")
        result = frame("complete.jpg")
        start = frame("start.jpg")
        self.title = icon(menu, (1074, 111, 1259, 141))
        self.selection = icon(menu, (940, 165, 1257, 247))
        self.start_line = icon(start, (480, 687, 800, 718))
        self.end_title = icon(result, (547, 73, 733, 99))
        self.word = cv.GaussianBlur(edges(result[109:151, 546:734]), (5, 5), 0)
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check both minimap N references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check the Villa Intermediate restart and COMPLETE frames")
        if not self.ready(start):
            raise ValueError("Check the pink start line and minimap in start.jpg")

    def paused(self, f):
        b, g, r = cv.split(f[111:141, 1022:1259].astype(np.int16))
        cols = np.flatnonzero(((r > 120) & (b > 55) & (r - g > 32)).sum(0) >= 3)
        return len(cols) > 75 and 55 <= cols[0] <= 63 and cols[-1] >= 225 and self.title(f) > 0.90

    def menu(self, f):
        return (
            self.paused(f)
            and self.selection(f) > 0.83
            and f[176:196, 972:1010].mean() > 90
            and f[155:177, 165:225].mean() < 99
        )

    def ready(self, f):
        b, g, r = f[410:475, 605:755].mean((0, 1))
        u, w, k = f[632:637, 162:167].mean((0, 1))
        pink = r - g > 28 and r - b > 22 and k - w > 47 and u - w > 10
        return (self.start_line(f) > 0.70 or pink) and any(
            abs(x - 4) < 8 and abs(y - 31) < 7 for x, y in verden.clusters(f)
        )


class VillaRound(Round):
    def mark(self, name, frame):
        # Keep timing in memory. No game images are written.
        self.log("checkpoint", name, self.t - self.start)

    def billede(self, efter=0.0):
        try:
            return super().billede(efter)
        except NoView as exc:
            if str(exc) == "Unexpected screen change during Maze Advanced":
                raise NoView("Unexpected screen change during Villa Intermediate") from exc
            raise


def attempt(s):
    if s.vent(s.refs.menu, 2.0) is None:
        raise RuntimeError("Highlight Restart Challenge on Villa Intermediate")
    s.tryk("cross")
    if s.vent(s.refs.ready, 9.0, fra=now() + 1.0) is None:
        raise RuntimeError("Villa Intermediate starting line not confirmed")
    s.on_course = True
    if not s.refs.ready(s.billede(now() + 0.27)):
        raise RuntimeError("Lost the starting line")
    if not banen(s):
        raise RuntimeError("Villa route or target not confirmed")
    s.op("l2")
    if s.vent(s.refs.complete, 8.0) is None:
        raise RuntimeError("Villa Intermediate COMPLETE not confirmed")
    return True


def run(client, refs):
    with VillaRound(client, refs) as s:
        return attempt(s)
