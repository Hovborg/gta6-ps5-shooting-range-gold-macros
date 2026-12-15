"""Visual checks for Griffin Loop Beginner. A missing optional match never qualifies."""
from math import dist
import json
from pathlib import Path
import cv2 as cv
import numpy as np

from .images import image, gray
from .fields import arrow, centers, path_point, cutouts, clusters
from .kompas import north, get_pose, north_icon, finish_north_icon, delta, angle, rotation
from .hud import active, hud_stage, penalty
from .rute import POSTS


def crop(f, box):
    if f is None:
        return None
    x,y,u,v = box
    return gray(f[y:v,x:u])


def similarity(f, template, box):
    if template is None:
        return 0.
    return float(cv.matchTemplate(crop(f,box),template,cv.TM_CCOEFF_NORMED)[0,0])


def icon(f, box):
    patch = crop(f,box)
    if patch is not None and np.ptp(patch) < 10:
        raise ValueError(f"Missing visual detail at {box}")
    return lambda v: similarity(v,patch,box)


def points(f):
    # This separates the four overlapping circles at 04. Red scenery outside
    # the course's small map field cannot nominate a game marker.
    return [(x,y) for x,y in clusters(f) if abs(x)<112 and 19<y<100]


def same(a,b):
    return (a and b and abs(delta(a["h"],b["h"])) <= 2.9
            and dist(a["p"],b["p"]) <= 4)


def safe_hud(f):
    return active(f) and not penalty(f)


def closed(f):
    return safe_hud(f) and not hud_stage(f) and not points(f) and get_pose(f)


def world(f, marks):
    n = north(f)
    if not n:
        return None
    h = -angle(n)
    return h, [rotation(p,h) for p in marks]


def at_post(site, f, marks):
    if len(marks) != POSTS[site][0] or not safe_hud(f) or (path_point(f) and not hud_stage(f)):
        return False
    pose = world(f,marks)
    if not pose:
        return False
    h, real = pose
    expected, limit, lo, hi = {
        1: ([(18,50),(59,12)], 17, 18, 67),
        2: ([(-23,52),(-2,66)], 17, -55, -12),
        4: ([(9,70),(16,54),(35,54),(37,38)], 19, 13, 57),
        5: ([(48,44),(64,22),(77,0)], 26, 12, 87),
        7: ([(47,-48),(25,-58),(3,-65)], 30, 115, 199)
    }[site]
    if site==7 and h<0:
        h += 360
    if site==1 and 17<h<30 and hud_stage(f) and all(
            dist(p,r)<9 for p,r in zip(real,[(15,53),(64,29)])):
        return True
    if site==2 and -41<=h<=-29 and hud_stage(f):
        if all(dist(p,r)<10 for p,r in zip(real,[(-39.5,41.9),(-18.5,55.5)])):
            return True
    if site==4 and 35<=h<=57 and hud_stage(f):
        if all(dist(p,r)<10 for p,r in zip(real,[(-2,88),(4,66),(24,64),(24,45)])):
            return True
    if site==5 and 8<=h<=22 and hud_stage(f):
        return all(dist(p,r)<12 for p,r in zip(real,[(61,45),(83,32),(108,14)]))
    if site==5 and 22<h<=42 and hud_stage(f):
        if all(dist(p,r)<11 for p,r in zip(real,[(63,32),(84,16),(104,-7)])):
            return True
    return lo <= h <= hi and all(dist(u,v)<=limit for u,v in zip(real,expected))


def optional(name):
    return image(name + ".jpg", optional=True)


def find_match(f, box, patch):
    if patch is None:
        return 0.
    return cv.minMaxLoc(cv.matchTemplate(crop(f, box), patch, cv.TM_CCOEFF_NORMED))[1]


class References:
    def __init__(self):
        for s in POSTS:
            cutouts(s)
        centers(1)
        arrow()
        north_icon()
        finish_north_icon()
        self.title = icon(image("restart.png"),(1091,112,1261,141))
        self.selection = icon(image("restart.png"),(940,165,1257,247))
        self.start = [tuple(self.small(image("start.jpg")))]
        if not self.menu(image("restart.png")) or not self.entry(image("start.jpg")):
            raise ValueError("Check restart.png, start.jpg and north.jpg for Loop Beginner")
        self.last7 = icon(optional("last7"), (600,265,685,389))
        barrel = [icon(optional(name),(553,215,754,456)) for name in ("barrel7","toende7")]
        self.blocked7 = lambda f:max(m(f) for m in barrel)
        self.pickup = {s:[icon(optional(name),(508,680,771,700)) for name in keys]
                       for s,keys in ((1,["prompt1"]),(2,["prompt2","table2"]),(5,["prompt5","check5"]))}
        self.pick2 = crop(optional("prompt2"),(934,509,955,528))
        self.nr2 = icon(optional("nr2"),(50,94,189,257))
        self.marker2 = crop(optional("taet2"),(572,442,594,461))
        self.table1 = icon(optional("ved1"),(482,681,798,700))
        self.icon1 = crop(optional("ved1"),(554,456,575,473))
        self.board1 = [icon(optional("post1b"),box) for box in ((385,202,481,338),(764,195,851,342))]
        self.corner1 = icon(optional("hj1"),(602,196,711,373))
        self.first1 = crop(optional("felt1"),(880,124,937,181))
        self.table2 = [(icon(v,(482,125,846,323)),icon(v,(505,677,782,701)))
                       for v in (optional("post2"),optional("post2b"))]
        self.pick5 = crop(optional("post5"),(466,498,509,517))
        self.skraa5 = icon(optional("skraa5"),(477,681,803,700))
        self.nr5 = icon(optional("nord5"),(863,53,1027,216))
        self.single4 = crop(optional("sidste4"),(568,319,605,357))
        self.board5 = icon(optional("post5"),(785,218,906,321))
        # Numeric map readings replace the private calibration screenshots.
        data = json.loads(Path(__file__).with_name("map.json").read_bytes())
        self.gates = {int(k):v for k,v in data["gates"].items()}
        self.near4, self.alt7, self.edge7 = data["near4"], data["alt7"], data["edge7"]
        self.anchor5, self.alt5 = data["anchor5"], data["alt5"]
        self.final7 = [icon(v,(598,685,680,701)) for v in
                       (image("finish.jpg"),optional("exit7"),optional("line7"))]

    @staticmethod
    def small(f):
        for box in ((85,85,354,521),(718,94,954,531),(350,196,625,668)):
            yield cv.resize(crop(f,box),(77,111),interpolation=cv.INTER_AREA)

    def entry(self, f):
        n = north(f)
        if not n or n[:2] != (-125,117) or active(f):
            return False
        # The exact start dot, even if sunlight creates another pink spot.
        mask = cv.inRange(f[625:653,140:169],(75,10,190),(244,165,255))
        _,_,st,ce = cv.connectedComponentsWithStats(mask)
        if not any(11<=w<=16 and 11<=h<=16 and 105<=area<=186 and dist(c,(15,15))<2
                   for (_,_,w,h,area),c in zip(st[1:],ce[1:])):
            return False
        # Lucia's blue outfit and the two fixed wooden partitions.
        blue = cv.inRange(cv.cvtColor(f[449:695,350:620],cv.COLOR_BGR2HSV),
                          (79,24,26),(115,255,255))
        if cv.countNonZero(blue) < 2250:
            return False
        parts = tuple(self.small(f))
        for refparts in self.start:
            a,b,c = [float(cv.matchTemplate(p,r,cv.TM_CCOEFF_NORMED)[0,0])
                     for p,r in zip(parts,refparts)]
            if (a>.69 and b>.60 and c>.20) or (a>.68 and b>.48 and c>.78):
                return True
        return False

    def menu(self, f):
        blue, green, red = cv.split(f[112:141,1091:1261])
        pink = (red > 182) & (blue > 81) & (green < 160)
        return (np.count_nonzero(pink) > 160 and self.title(f)>.91 and self.selection(f)>.83
                and np.mean(f[176:196,972:1010])>112)

    def row1(self,f):
        if self.first1 is None:
            return []
        hits = []
        for u,v in ((60,638),(654,1210)):
            _,score,_,(x,y) = cv.minMaxLoc(cv.matchTemplate(
                    crop(f,(u,70,v,260)),self.first1,cv.TM_CCOEFF_NORMED))
            if score>.82:
                hits.append((round(score,3),x+u+28,y+98))
        if len(hits)==2 and 571<hits[1][1]-hits[0][1]<693 and abs(hits[1][2]-hits[0][2])<12:
            return hits
        return []

    def last4(self,f):
        if self.single4 is None:
            return None
        dots = points(f)
        loc = world(f,dots)
        if not (safe_hud(f) and hud_stage(f) and loc and len(dots)==1 and
                not path_point(f) and dist(loc[1][0],(0,69))<10 and -20<loc[0]<26):
            return None
        _,score,_,(x,y) = cv.minMaxLoc(cv.matchTemplate(
            crop(f,(360,197,840,478)),self.single4,cv.TM_CCOEFF_NORMED))
        if score>.87 and abs(x+378-(640+(dots[0][0]-9)*7.4))<64:
            return (round(score,3),x+378,y+217)

    def approach(self, site, a, b, f):
        """One verified local adjustment. No search movement or free running."""
        if not same(a,b) or a["edge"] or b["edge"] or not safe_hud(f):
            return None
        h = b["h"]
        x,y = b["p"]
        if site==1 and 15<h<28 and dist((x,y),(2,25))<5 and self.table1(f)>.58:
            return ("step",.39,-.15,-.94)
        if site==1 and 14<=h<=30 and dist((x,y),(27,1))<6 and (
                self.pickup[1][0](f)>.70 or self.corner1(f)>.83):
            return ("step",.483,.57,.84)
        if site==1 and 17<=h<=23.8 and -9<=x<=23 and 4<=y<=26 and (
                self.pickup[1][0](f)>.70 or find_match(f,(235,265,1050,605),self.icon1)>.81):
            return ("l1",.092)
        if site==1 and -12<=x<=17 and 7<=y<=21 and 22<=h<=60:
            prompt = find_match(f,(235,265,1050,605),self.icon1)
            if (self.table1(f)>.75 or (prompt>.83 and max(m(f) for m in self.pickup[1])>.66)
                    or ((prompt>.86 or min(m(f) for m in self.board1)>.79)
                        and dist((x,y),(1,13))<5 and abs(h-40.24)<4)):
                return ("l1",.092)
        if site == 4 and 36<=h<=46 and min(dist(b["world"],r) for r in self.near4)<=8:
            if 24<=x<=30 and 30<=y<=40:
                return ("step",.368,.507,-.89)
            return ("step",.470,.73,-.728) if x>23 else ("step",.333,.45,-.92)
        if site==5 and 21<h<29 and dist((x,y),(-2,15))<6 and self.nr5(f)>.83:
            return ("l1",.095)
        if site==5 and 14<=h<=44 and -4<=x<=41 and 5<=y<=34 and max(
                self.skraa5(f),*(m(f) for m in self.pickup[5]))>.72:
            if x>=30:
                return ("step",.445,.91,-.32)
            if x>=21:
                return ("step",.36,.84,-.32)
            return ("l1",.095)
        if site==5 and 44<=h<=78 and -13<=x<=22 and 6<=y<=20:
            if self.skraa5(f)>.67 or max(p(f) for p in self.pickup[5])>.72:
                return ("l1",.095)
        if site==5 and 47<=h<=76 and 5<x<=18 and 9<=y<=29 and max(
                self.skraa5(f),*(p(f) for p in self.pickup[5]))>.57:
            if y>=21:
                return ("step",.425,.16,-.90)
            return ("l1",.095)
        if site==5 and 44<=h<=78 and -17<=x<=23 and 29<=y<=38 and self.skraa5(f)>.67:
            return ("step",.475,float(np.clip(.026*(x-3),-.46,.36)),-.92)
        if site==5 and 62<=h<=75 and -12<=x<=5 and 9<=y<=29:
            if y>=23:
                return ("step",.46,-.25,-.89)
            return ("l1",.095)
        if site==5 and 55<h<80 and -14<=x<=17 and 8<=y<=22 and self.board5(f)>.73:
            return ("l1",.095)
        if site==2 and -41<=h<=-24 and -6<=x<=38 and 10<=y<=36:
            symbol = find_match(f,(400,280,1230,572),self.pick2)
            if x<=27 and y<=28 and (symbol>.86 or find_match(f,(310,250,1090,585),self.marker2)>.86):
                if x>=18 and y>=21:
                    return ("step",.398,.62,-.69)
                if y>=22 and x<=8:
                    return ("step",.385,.12,-.91)
                return ("l1",.082)
            if x<5:
                return ("l1",.082) if y<24 and self.nr2(f)>.83 else None
            if (dist((x,y),(33,32))<6 and abs(h+35.35)<2.5
                    and any(w(f)>.60 for w,t in self.table2)):
                return ("step",.46,.75,-.64)
            if 12<=x<=27 and 10<=y<=26 and max(t(f) for w,t in self.table2)>.78:
                return ("l1",.082)
            score = symbol
            hint = max(p(f) for p in self.pickup[site])
            if (hint>=.78 and score>.84) or (hint>.73 and score>.87):
                return ("l1",.082)
        if site not in self.pickup:
            return None
        hint = max(p(f) for p in self.pickup[site])
        if site==5 and 37<h<88 and -24<=x<=27 and 8<=y<=36:
            score = find_match(f,(205,266,1080,607),self.pick5)
            if (score>.78 and hint>=.78) or (score>.84 and hint>.56 and
                   55<h<76 and -12<=x<=20 and 8<=y<=22):
                return ("l1",.092)
        if hint<.78:
            return None
        if site==1 and 6<=x<=16 and 8<=y<=15 and 18<=h<=68:
            return ("l1",.082)
        if site==5 and ((52<h<75 and -12<=x<=17 and 10<=y<=36) or
                        (43<h<52 and -8<=x<=1 and 14<=y<=22)):
            if y>=31 and x<0:
                return ("step",.463,-.50,-.861)
            if y>=23:
                return ("step",.329 if y<27 else .414,max(-.26,min(.26,.024*(x-3))),-.82)
            return ("l1",.095)
        return None

    def exit(self, site, a, b, anchor=None):
        """Two measurements after the game changes task. A pinned icon has no range."""
        if not same(a,b):
            return ("wait",)
        ref = self.gates[site]
        diff = delta(ref["h"],b["h"])
        if abs(diff)>5.5:
            return ("turn",diff) if abs(diff)<128 else ("unknown",)
        if site==5:
            if not anchor or abs(delta(angle(b["p"]),angle(ref["p"])))>9:
                return ("unknown",)
            if dist(anchor,self.anchor5)<=13:
                return ("ready",)
            for alt,mark,radius in self.alt5:
                if (abs(delta(b["h"],alt["h"]))<3 and dist(anchor,mark)<=radius
                        and abs(delta(angle(b["p"]),angle(alt["p"])))<4):
                    return ("ready",)
            return ("unknown",)
        if a["edge"] or b["edge"]:
            return ("wait",)
        vec = np.subtract(b["world"],ref["world"])
        d = float(np.linalg.norm(vec))
        if d<=14:
            return ("ready",)
        if site==7 and any(abs(delta(b["h"],p["h"]))<=3 and
                           dist(p["world"],b["world"])<=6 for p in self.alt7):
            return ("ready",)
        if d>40:
            return ("unknown",)
        x,y = rotation(vec,-b["h"])
        if site==2 and x>12 and abs(y)<10:
            return ("step",min(.48,.12+.013*d),.82,.56)
        return ("step",min(.48,.12+.013*d),.84*x/d,-.84*y/d)
