"""Compound pause menu, starting position, final objective and result."""

import cv2 as cv
import lokale_filer as local
import numpy as np

from . import hud, verden
from .advanced_screens import focus_level
from .kompas import alternates, finish_north_icon, north_icon
from .syn import icon

alternates.append(finish_north_icon())


def frame(name):
    image = cv.imread(str(local.REFS / "griffin" / "compound-intermediate" / name))
    if image is None or image.shape != (720, 1280, 3):
        raise ValueError(f"Expected a 1280 × 720 frame in {name}")
    return image


def brighten(f):
    return cv.convertScaleAbs(f, alpha=1.51) if f[::2, ::2].max() < 206 else f


class References:
    def __init__(self):
        menu = frame("map.png")
        result = frame("complete.jpg")
        finish = frame("finish.jpg")
        self.title = icon(menu, (1022, 111, 1259, 141))
        self.selection = icon(menu, (22, 144, 341, 187))
        self.end_title = icon(result, (521, 73, 759, 99))
        self.word = icon(result, (546, 107, 734, 154))
        self.prompt = icon(finish, (566, 679, 715, 703))
        self.hits = icon(finish, (1111, 565, 1211, 590))
        self.penalties = icon(finish, (1124, 603, 1211, 625))
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check the two minimap N references")
        if not self.menu(menu) or not self.complete(result):
            raise ValueError("Check Map and COMPLETE for Compound Intermediate")
        if not self.finish(finish) or self.complete(finish):
            raise ValueError("Check the Reach the finish reference")

    def paused(self, f):
        b, g, r = cv.split(f[111:141, 1022:1259].astype(np.int16))
        cols = np.flatnonzero(((r > 120) & (b > 55) & (r - g > 32)).sum(0) >= 3)
        return len(cols) > 90 and 6 <= cols[0] <= 16 and cols[-1] >= 225 and self.title(f) > 0.89

    def menu(self, f):
        return (
            self.paused(f)
            and self.selection(f) > 0.83
            and f[155:177, 165:225].mean() > 99
            and f[176:196, 972:1010].mean() < 99
        )

    def active(self, f):
        return hud.active(f) or (self.hits(f) > 0.69 and self.penalties(f) > 0.72)

    def complete(self, f):
        # Ignore the medal and time so a different score still stops the attempt.
        return self.end_title(f) > 0.81 and self.word(f) > 0.80

    def ready(self, f):
        # Entering through the table and restarting have different headings.
        heading = verden.kompas(f)
        if heading is None or abs(heading - 126) >= 5 or self.active(f):
            return False
        p = verden.maerke(f, heading)
        level = focus_level(f)
        return bool(p and np.hypot(p[0] - 49, p[1] + 24) < 9 and (level is None or level > 0.982))

    def finish(self, f):
        return (
            self.prompt(f) > 0.72 and self.active(f) and verden.maerke(f) is not None and not verden.roede(f)
        )
