"""On-screen checks for the Intermediate start, compass and HUD."""
import cv2 as cv
import numpy as np
from .images import image
from .syn import References as Base, icon, same, closed, world
from .kompas import north, get_pose, angle, delta, rotation
from .fields import path_point, cues, upper
from .hud import active, hud_stage, penalty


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

# A zero in the penalty row can disambiguate red scenery.
_zero = icon(image("hud.jpg"), (1233,605,1252,627))


def safe_hud(f):
    return active(f) and (not penalty(f) or _zero(f) > .9)


class References(Base):
    def __init__(self):
        retry = image("intermediate-retry.jpg")
        first = image("start.jpg")
        self.retry = icon(retry, (540,282,691,439))
        self.wall = icon(retry, (78,93,299,413))
        self.wall01 = icon(retry, (731,155,861,378))
        self.morning = icon(first, (466,127,900,464))
        self.night = icon(image("intermediate-night.jpg", optional=True), (466,127,900,464))
        self.face = icon(first, (8,40,208,239))
        self.red = icon(first, (605,235,723,352))
        self.level = icon(image("restart.png"), (1075,111,1259,141))
        # Base loads the shared station/compass data and validates our menu
        # and start through the overridden methods below.
        try:
            super().__init__()
        except ValueError as exc:
            if "for Loop Beginner" in str(exc):
                raise ValueError("Check the Intermediate menu, starting view and compass") from exc
            raise
        if not self.entry(retry) or north(retry)[:2] != (-125,117) or north(first)[:2] != (-99,117):
            raise ValueError("Check both Loop Intermediate starting views")

    def menu(self, f):
        return self.level(f) > .915 and super().menu(f)

    def entry(self, f):
        n = north(f)
        if not n or n[:2] not in ((-99,117),(-125,117)) or active(f):
            return False
        pose = get_pose(f)
        if not pose or abs(pose["p"][0]+3)>4 or not 17<=pose["p"][1]<=26:
            return False
        blue = cv.inRange(cv.cvtColor(f[445:719,178:535], cv.COLOR_BGR2HSV),
                          (79,24,26),(115,255,255))
        if cv.countNonZero(blue) < 1950:
            return False
        if n[:2] == (-125,117):
            return self.retry(f)>.44 and (self.wall(f)>.61 or self.wall01(f)>.72)
        parts = tuple(self.small(f))
        score = min(float(cv.matchTemplate(u, v, cv.TM_CCOEFF_NORMED)[0,0])
                    for u, v in zip(parts, self.start[-1]))
        return (self.night(f)>.83 or self.morning(f)>.91 or score>.65
                or (self.face(f)>.68 and self.red(f)>.58))


def summary(f):
    n=north(f)
    return dict(active=active(f),zone=hud_stage(f),penalty=penalty(f),angle=round(-angle(n),1) if n else None,
        pose=get_pose(f),marks=clusters(f),cues=cues(f),fields=upper(f,2))
