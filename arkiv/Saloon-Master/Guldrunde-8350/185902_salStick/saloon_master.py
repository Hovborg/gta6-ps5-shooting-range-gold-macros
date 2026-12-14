"""Clock, score and three camera views for Saloon Master at Rodgers Ranch."""
from functools import lru_cache

import cv2 as cv
import numpy as np

from frames import BASE, ms
from hunting_sticks import Record, guard
from saloon_hud import panel
from session import Session


class Round(Session):
    def __init__(self):
        super().__init__('saloonMaster')
        self.started = False
        self.began = ms()
        self.inputs = []

    def guard(self):
        guard()

    save = Record.save

    def read(self, frame):
        h = panel(frame.bgr)
        bullseyes, penalties = self.s.counts(frame)
        return h.score, h.multiplier, h.time_ms, bullseyes, penalties


@lru_cache(maxsize=60)
def photo(d,i):
    a=cv.imread(str(BASE/d/f'h{i}.jpg'))
    if a is None:
        raise FileNotFoundError((d,i))
    if a.shape != (720, 1280, 3):
        raise ValueError(f'Expected a 1280 × 720 reference in {d}/h{i}.jpg')
    return a


GOLD=8000
REF='184606_salStick'
LEFT='184739_salStick'

@lru_cache(maxsize=12)
def pattern(d,n):
    return cv.cvtColor(photo(d,n),cv.COLOR_BGR2GRAY)


RIGHT='184943_salStick'
CAMS=[(RIGHT,32,-197,-121),(LEFT,60,274,-133),(REF,60,0,0)]
def align(g,hint=None):
    ranked=CAMS if hint is None else sorted(CAMS,key=lambda r:abs(r[2]-hint[0]))
    for d,i,z,w in ranked:
        r=pattern(d,i)
        votes=[]
        for x,y in [(632,208),(739,208),(557,189),(618,260),(782,255),(497,183),(671,237),
                    (830,181),(921,222),(533,313),(679,150),(525,242),(762,338)]:
            if d==REF:y+=120
            if hint is None:
                l,u,rgt,btm=160,60,1176,605
            else:
                qx,qy=x+hint[0]-z,y+hint[1]-w
                l,u,rgt,btm=max(125,qx-85),max(68,qy-74),min(1178,qx+148),min(627,qy+118)
            if rgt-l<64 or btm-u<43:continue
            q,(px,py)=cv.minMaxLoc(cv.matchTemplate(g[u:btm,l:rgt],r[y:y+43,x:x+64],cv.TM_CCOEFF_NORMED))[1::2]
            if q<.76:continue
            xx,yy=px+l-x+z,py+u-y+w
            votes.append((xx,yy,q))
            group=[a for a in votes if abs(a[0]-xx)<14 and abs(a[1]-yy)<11]
            if len(group)>=3 or (len(group)>=2 and min(a[2] for a in group)>.865):
                return int(np.median([a[0] for a in group])),int(np.median([a[1] for a in group])),round(max(a[2] for a in group),3)
    if hint is not None:return align(g)
