"""Read the Advanced menu and the start and end of a new attempt."""
import cv2 as cv
import lokale_filer as local
import numpy as np

from . import hud, verden
from .kompas import alternates, finish_north_icon, north_icon
from .kontrol import edges
from .screens import References as MazeScreens, charged
from .syn import icon

alternates.append(finish_north_icon())


def frame(name):
    f = cv.imread(str(local.REFS / "griffin" / "compound-advanced" / name))
    if f is None or f.shape != (720, 1280, 3):
        raise ValueError(f"Expected a full 1280 × 720 frame in {name}")
    return f


class References(MazeScreens):
    def __init__(self):
        menu = frame("restart.png")
        result = frame("complete.jpg")
        self.title = icon(menu, (1022, 111, 1259, 141))
        self.selection = icon(menu, (940, 165, 1257, 247))
        self.end_title = icon(result, (536, 73, 744, 99))
        self.word = cv.GaussianBlur(edges(result[109:151, 546:734]), (5, 5), 0)
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check both minimap N references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check the Compound Advanced restart and COMPLETE frames")

    def paused(self, f):
        # The right-aligned difficulty label is longer on Intermediate.
        b, g, r = cv.split(f[111:141, 1022:1259].astype(np.int16))
        cols = np.flatnonzero(((r > 120) & (b > 55) & (r - g > 32)).sum(0) >= 3)
        return len(cols) > 90 and 35 <= cols[0] <= 45 and cols[-1] >= 225 and self.title(f) > .89

    def menu(self, f):
        return (self.paused(f) and self.selection(f) > .83
                and f[176:196, 972:1010].mean() > 112
                and f[155:177, 165:225].mean() < 99)

    def waiting(self, f):
        h = verden.kompas(f)
        if h is None or abs(h - 120) > 12 or hud.active(f):
            return False
        marker = verden.maerke(f, h)
        return bool(marker and np.hypot(marker[0] - 51, marker[1] + 25) < 7)

    def ready(self, f):
        return self.waiting(f) and charged(f)

    def finish(self, f):
        return hud.active(f) and verden.maerke(f) is not None and not verden.roede(f)
