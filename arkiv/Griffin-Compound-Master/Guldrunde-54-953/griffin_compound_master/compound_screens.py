"""Check the Master menu, position, Focus meter and new result at 1280 × 720."""

import cv2 as cv
import lokale_filer as local
import numpy as np

from . import hud, midtpost, verden
from .kompas import alternates, finish_north_icon, north_icon
from .kontrol import edges
from .screens import References as MazeScreens, fyldt
from .syn import icon

alternates.append(finish_north_icon())
_original_sight = midtpost.sigter


def reference(name, shape=(720, 1280), gray=False):
    mode = cv.IMREAD_GRAYSCALE if gray else cv.IMREAD_COLOR
    frame = cv.imread(str(local.REFS / "griffin" / "compound-master" / name), mode)
    if frame is None or frame.shape[:2] != shape or frame.std() < 3:
        raise ValueError(f"Check {name}, expected {shape[1]} × {shape[0]} pixels with visible detail")
    return frame


def meter(f):
    panel = f[:68].copy()
    if panel[22:61, 46:190, 0].max() < 196:
        panel = cv.convertScaleAbs(panel, alpha=1.51)
    b, g, red = cv.split(f[:68].astype(np.int16))
    panel[(b > 94) & (b-g > 34) & (red-g > 6) & (red < b-16)] = (210, 112, 148)
    return panel


def level(f):
    return fyldt(meter(f))


def aiming(f):
    return _original_sight(meter(f))


class References(MazeScreens):
    def __init__(self):
        menu = reference("map.png")
        result = reference("complete.jpg")
        self.title = icon(menu, (1022, 111, 1259, 141))
        self.selection = icon(menu, (22, 144, 341, 187))
        self.end_title = icon(result, (536, 73, 744, 99))
        self.word = cv.GaussianBlur(edges(result[109:151, 546:734]), (5, 5), 0)
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check both minimap N references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check Map and COMPLETE for Compound Master")

    def paused(self, f):
        # The right-aligned difficulty label starts farther right on Master.
        b, g, r = cv.split(f[111:141, 1022:1259].astype(np.int16))
        cols = np.flatnonzero(((r > 120) & (b > 55) & (r - g > 32)).sum(0) >= 3)
        return len(cols) > 90 and 57 <= cols[0] <= 67 and cols[-1] >= 225 and self.title(f) > .89

    def menu(self, f):
        return (self.paused(f) and self.selection(f) > .83
                and f[155:177, 165:225].mean() > 99
                and f[176:196, 972:1010].mean() < 99)

    def waiting(self, f):
        heading = verden.kompas(f)
        if heading is None or abs(heading - 116) > 14 or hud.active(f):
            return False
        marker = verden.maerke(f, heading)
        return bool(marker and np.hypot(marker[0] - 51, marker[1] + 26) < 8)

    def ready(self, f):
        value = level(f)
        # A full meter fades out at the starting line.
        return self.waiting(f) and (value is None or value > .985)

    def finish(self, f):
        return hud.active(f) and verden.maerke(f) is not None and not verden.roede(f)
