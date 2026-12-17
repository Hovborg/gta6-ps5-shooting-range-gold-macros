"""Read the player's own local references at the original 720p scale."""
import cv2 as cv
import numpy as np
import lokale_filer as local

from .fields import path_point
from .hud import active
from .images import image
from .kompas import north as primary_north, north_icon, finish_north_icon
from .syn import icon


def crop_reference(name, width, height):
    frame = cv.imread(str(local.REFS / "griffin" / "loop" / name))
    if frame is None or frame.shape != (height, width, 3):
        raise ValueError(f"Expected a {width} × {height} colour crop in {name}")
    return frame


def north(f):
    point = primary_north(f)
    if point:
        return point
    # In bright sunlight the lower rim gives a stronger N than the upper one.
    rim = cv.cvtColor(f[692:713, 7:315], cv.COLOR_BGR2GRAY)
    _, score, _, (x, y) = cv.minMaxLoc(cv.matchTemplate(rim, finish_north_icon(), cv.TM_CCOEFF_NORMED))
    if score > .86:
        return (x + 14 - 160, 664 - (y + 699), round(score, 3))
    return None


def clusters(f):
    roi=f[539:660,11:310]
    raw=cv.inRange(roi,(0,0,158),(125,109,255))
    z=cv.distanceTransform(raw,cv.DIST_L2,5)
    peaks=(z>=cv.dilate(z,np.ones((7,7),np.uint8))-.05)&(z>=3.9)&(z<9.5)
    pts=[]
    for y,x in zip(*np.where(peaks)):
        p=int(x)-149,125-int(y)
        if z[y,x]<4.8 and not (z[max(0,y-16):y+17,max(0,x-16):x+17].max()>5.35):continue
        if abs(p[0])<=140 and 12<p[1]<115 and all((a-p[0])**2+(b-p[1])**2>=64 for a,b in pts):
            pts.append(p)
    return sorted(pts)


def white(frame):
    return cv.GaussianBlur((frame.min(2) > 165).astype(np.float32), (3, 3), 0)


def edges(frame):
    return cv.Canny(cv.cvtColor(frame, cv.COLOR_BGR2GRAY), 60, 135)


class References:
    def __init__(self):
        restart = image("advanced-restart.png")
        start = image("advanced-start.jpg")
        finish = image("advanced-complete.jpg")
        self.title = icon(restart, (1075, 111, 1259, 141))
        self.selection = icon(restart, (940, 165, 1257, 247))
        self.startkort = icon(start, (129, 581, 180, 688))
        self.end_title = icon(finish, (562, 75, 717, 99))
        self.word = edges(finish[109:151, 546:734])
        self.prompt = white(crop_reference("advanced-shotgun.png", 91, 24))
        if self.prompt.std() < .05 or self.word.std() < 15:
            raise ValueError("Check the shotgun prompt and COMPLETE references")
        if min(north_icon().std(), finish_north_icon().std()) < 4:
            raise ValueError("Check the compass references")
        if not self.menu(restart) or not self.entry(start) or not self.complete(finish):
            raise ValueError("Check the Loop Advanced restart, start and result references")

    def menu(self, f):
        b, g, r = cv.split(f[111:141, 1075:1259])
        pink = (r > 182) & (b > 81) & (g < 160)
        return (np.count_nonzero(pink) > 160 and self.title(f) > .915
                and self.selection(f) > .83 and np.mean(f[176:196, 972:1010]) > 112)

    def entry(self, f):
        n = north(f)
        if not n or n[:2] not in ((-99, 117), (-125, 117)) or active(f):
            return False
        pt = path_point(f)
        if pt is None:
            # Exclude isolated pink highlights near the outside of the map.
            mask = np.zeros_like(f)
            mask[555:692, 31:287] = f[555:692, 31:287]
            pt = path_point(mask)
        return bool(pt and abs(pt[0] + 3) <= 4 and 17 <= pt[1] <= 26 and self.startkort(f) > .90)

    def shotgun(self, f):
        m = cv.matchTemplate(white(f[380:715, 300:1120]), self.prompt, cv.TM_CCOEFF_NORMED)
        return float(m.max()) > .80

    def complete(self, f):
        # The white text can overlap bright sky. Match outlines and the level title.
        if self.end_title(f) <= .81:
            return False
        m = cv.matchTemplate(edges(f[104:160, 530:750]), self.word, cv.TM_CCOEFF_NORMED)
        return float(m.max()) > .35
