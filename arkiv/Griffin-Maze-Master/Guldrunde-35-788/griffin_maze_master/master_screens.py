"""Read the shorter Master title and match COMPLETE separately from its time."""
import cv2 as cv
import lokale_filer as local
import numpy as np

from .advanced_screens import References as HDMIScreens
from .kompas import alternates, finish_north_icon, north_icon
from .kontrol import edges
from .syn import icon

# The sunlit start can wash out the primary N at the top of the map.
# Require both reference positions to agree in the existing compass reader.
alternates.append(finish_north_icon())


def frame(name):
    f = cv.imread(str(local.REFS / "griffin" / "maze-master" / name))
    if f is None or f.shape != (720, 1280, 3):
        raise ValueError(f"Expected a 1280 × 720 frame in {name}")
    return f


class References(HDMIScreens):
    def __init__(self):
        menu = frame("restart.png")
        result = frame("complete.jpg")
        self.title = icon(menu, (1065, 111, 1259, 141))
        self.selection = icon(menu, (940, 165, 1257, 247))
        self.end_title = icon(result, (578, 74, 702, 98))
        self.word = cv.GaussianBlur(edges(result[109:151, 546:734]), (5, 5), 0)
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check the two minimap N references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check the Maze Master restart and COMPLETE frames")

    def paused(self, f):
        # The right-aligned pink Master title starts near x=1134 in a 720p frame.
        b, g, r = cv.split(f[111:141, 1065:1259])
        columns = np.flatnonzero(((r > 182) & (b > 81) & (g < 160)).sum(axis=0) >= 3)
        return (len(columns) >= 50 and 65 <= columns[0] <= 73 and columns[-1] >= 183
                and self.title(f) > .90)
