"""Local Maze references and pre-start checks at 1280 × 720."""
import cv2 as cv
import numpy as np
import lokale_filer as local

from .gl import now
from .hud import active
from .kompas import north_icon, finish_north_icon
from .kontrol import edges
from .syn import icon
from .verden import kompas, maerke


def frame(name):
    image = cv.imread(str(local.REFS / "griffin" / "maze" / name))
    if image is None or image.shape != (720, 1280, 3):
        raise ValueError(f"Expected a 1280 × 720 frame in {name}")
    return image


def fyldt(f):
    """-> hvor fuld Focus-bjaelken er (0-1), eller None, naar den ikke vises"""
    for y in (27, 47):
        r = f[y:y + 5, 44:205].astype(np.int16)
        b, g, q = r[..., 0], r[..., 1], r[..., 2]
        lys = ((b > 200) & (g < 155) & (b - g > 70) & (q - g > 8)).mean(0) > .5
        tom = ((abs(b - 122) < 16) & (abs(g - 85) < 14) & (abs(q - 96) < 16)).mean(0) > .5
        if (lys | tom).mean() > .9:
            return float(lys.mean())
    return None


def charged(f):
    level = fyldt(f)
    # A full meter fades away while standing behind the starting line.
    return level is None or level > .985


class FocusWait:
    """Keep the idle camera away even across two bounded viewer sessions."""

    def __init__(self):
        self.last_nudge = None

    def wait(self, s, timeout):
        start = now()
        if self.last_nudge is None:
            self.last_nudge = start
        count = 0
        while now() - start < timeout:
            f = s.billede()
            if active(f):
                raise RuntimeError("Timer started while waiting for Focus")
            on_line = s.refs.waiting(f)
            count = count + 1 if on_line and charged(f) else 0
            if count >= 45:
                return True
            if now() - self.last_nudge > 12:
                if not on_line:
                    raise RuntimeError("Lost starting line")
                self.last_nudge = now()
                for x in (1, -1):
                    s.stick("right", x, 0)
                    s.sov(.05)
                    s.stick("right", 0, 0)
                    s.sov(.12)
        return False


class References:
    def __init__(self):
        menu = frame("restart.png")
        result = frame("complete.jpg")
        self.title = icon(menu, (1065, 111, 1259, 141))
        self.selection = icon(menu, (940, 165, 1257, 247))
        self.end_title = icon(result, (547, 73, 733, 99))
        self.word = cv.GaussianBlur(edges(result[109:151, 546:734]), (5, 5), 0)
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check the two minimap N references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check the Maze Intermediate restart and COMPLETE frames")

    def menu(self, f):
        b, g, r = cv.split(f[111:141, 1065:1259])
        pink = (r > 182) & (b > 81) & (g < 160)
        columns = np.flatnonzero(pink.sum(axis=0) >= 3)
        return (len(columns) > 70 and 13 <= columns[0] <= 21 and columns[-1] >= 183
                and self.title(f) > .915
                and self.selection(f) > .83 and np.mean(f[176:196, 972:1010]) > 112)

    @staticmethod
    def waiting(f):
        # The idle-camera nudges change heading, but the world position is fixed.
        h = kompas(f)
        if h is None or abs(h + 13) > 25 or active(f):
            return False
        m = maerke(f, h)
        return bool(m and abs(m[0] + 7) < 6 and abs(m[1] - 52) < 6)

    def entry(self, f):
        h = kompas(f)
        return h is not None and abs(h + 13) <= 8 and self.waiting(f)

    def ready(self, f):
        return self.entry(f) and charged(f)

    def complete(self, f):
        # Edges survive light skies where a white-pixel mask cannot see the word.
        if self.end_title(f) <= .81:
            return False
        area = cv.GaussianBlur(edges(f[104:160, 530:750]), (5, 5), 0)
        return float(cv.matchTemplate(area, self.word, cv.TM_CCOEFF_NORMED).max()) > .52
