"""Check the difficulty, selected command, starting line and new result."""
import cv2 as cv
import lokale_filer as local
import numpy as np

from .gl import now
from .kompas import finish_north_icon, north_icon
from .kontrol import edges
from .navigation import drej_til
from .screens import References as MazeScreens
from .syn import icon


def frame(name):
    f = cv.imread(str(local.REFS / "griffin" / "maze-advanced" / name))
    if f is None or f.shape != (720, 1280, 3):
        raise ValueError(f"Expected a 1280 × 720 frame in {name}")
    return f


def focus_level(f):
    for y in (27, 46):
        b, g, r = cv.split(f[y:y + 6, 43:170].astype(np.int16))
        lit = ((b > 165) & (b - g > 45) & (r - g > 15)).mean(0) > .5
        empty = ((abs(b - 120) < 20) & (abs(g - 89) < 18) & (abs(r - 99) < 19)).mean(0) > .5
        if (lit | empty).mean() > .86:
            return round(float(lit.mean()), 3)
    return None


class References(MazeScreens):
    def __init__(self):
        menu = frame("restart.png")
        result = frame("complete.jpg")
        self.title = icon(menu, (1065, 111, 1259, 141))
        self.selection = icon(menu, (940, 165, 1257, 247))
        self.end_title = icon(result, (569, 74, 711, 98))
        self.word = cv.GaussianBlur(edges(result[109:151, 546:734]), (5, 5), 0)
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check the two minimap N references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check the Maze Advanced restart and COMPLETE frames")

    def paused(self, f):
        # The right-aligned Advanced title starts 30 pixels after Intermediate.
        b, g, r = cv.split(f[111:141, 1065:1259])
        columns = np.flatnonzero(((r > 182) & (b > 81) & (g < 160)).sum(axis=0) >= 3)
        return (len(columns) > 60 and 43 <= columns[0] <= 51 and columns[-1] >= 183
                and self.title(f) > .90)

    def menu(self, f):
        return (self.paused(f) and self.selection(f) > .83
                and np.mean(f[176:196, 972:1010]) > 112)

    def ready(self, f):
        # A full meter fades out while waiting behind the line.
        level = focus_level(f)
        return self.entry(f) and (level is None or level > .982)


class FocusWait:
    def __init__(self):
        self.last_nudge = None
        self.nudged = False

    def wait(self, s, timeout):
        start = now()
        if self.last_nudge is None:
            self.last_nudge = start
        count = 0
        while now() - start < timeout:
            f = s.billede(now() + .08)
            if not s.refs.entry(f):
                raise RuntimeError("Lost Maze starting line")
            value = focus_level(f)
            count = count + 1 if value is None or value > .982 else 0
            if count >= 4:
                if self.nudged:
                    drej_til(s, -13., tid=1.5, taet=2.)
                    s.sov(.35)
                return True
            if now() - self.last_nudge > 12:
                self.last_nudge = now()
                self.nudged = True
                for x in (.65, -.65):
                    s.stick("right", x, 0)
                    s.sov(.05)
                    s.stick("right", 0, 0)
                    s.sov(.12)
        return False
