"""Local 720p Hook references and visual gates."""
import cv2 as cv
import numpy as np
import lokale_filer as local

from .hud import active
from .kompas import north_icon, finish_north_icon
from .kontrol import edges
from .syn import icon
from .verden import kompas, maerke


def frame(name):
    image = cv.imread(str(local.REFS / "griffin" / "hook" / name))
    if image is None or image.shape != (720, 1280, 3):
        raise ValueError(f"Expected a 1280 × 720 frame in {name}")
    return image


class References:
    def __init__(self):
        menu = frame("restart.png")
        result = frame("complete.jpg")
        self.title = icon(menu, (1108, 111, 1259, 141))
        self.selection = icon(menu, (940, 165, 1257, 247))
        self.end_title = icon(result, (565, 75, 716, 98))
        self.word = edges(result[109:151, 546:734])
        self.l1 = cv.imread(str(local.REFS / "griffin" / "hook" / "l1.png"), cv.IMREAD_GRAYSCALE)
        if self.l1 is None or self.l1.shape != (22, 27) or self.l1.std() < 15:
            raise ValueError("Check the 27 × 22 white L1 pickup icon")
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check the compass references")
        if self.word.std() < 15 or not self.menu(menu) or not self.complete(result):
            raise ValueError("Check the Hook Beginner restart and COMPLETE frames")

    def menu(self, f):
        b, g, r = cv.split(f[111:141, 1108:1259])
        pink = (r > 182) & (b > 81) & (g < 160)
        return (np.count_nonzero(pink) > 160 and self.title(f) > .915
                and self.selection(f) > .83 and np.mean(f[176:196, 972:1010]) > 112)

    @staticmethod
    def entry(f):
        heading = kompas(f)
        if heading is None or abs(heading - .6) > 4 or active(f):
            return False
        marker = maerke(f, heading)
        return bool(marker and abs(marker[0] - 21) < 5 and abs(marker[1] - 37) < 6)

    def pickup(self, f):
        # The L1 icon turns grey when the weapon is out of reach.
        grey = cv.cvtColor(f[380:716, 300:1120], cv.COLOR_BGR2GRAY)
        match = cv.matchTemplate(grey, self.l1, cv.TM_CCOEFF_NORMED)
        _, score, _, (x, y) = cv.minMaxLoc(match)
        if score < .80 or np.percentile(grey[y:y+22, x:x+27], 80) < 200:
            return False
        x, y = x + 300, y + 380
        b, g, r = cv.split(f[y-2:y+24, x+50:x+78])
        return np.count_nonzero((r > 200) & (g < 150) & (b > 120)) > 40

    def complete(self, f):
        if self.end_title(f) <= .81:
            return False
        area = edges(f[104:160, 530:750])
        return float(cv.matchTemplate(area, self.word, cv.TM_CCOEFF_NORMED).max()) > .35
