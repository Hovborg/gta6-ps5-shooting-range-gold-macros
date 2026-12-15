"""Stateful local recognition of the game's red bonus fields and gamepad timing."""
from math import hypot, dist
import numpy as np
from .fields import upper
from .fields import cues, stick, path_point
from .kompas import north, last_anchor
from .hud import hud_stage
from .rute import POSTS
from .syn import points, at_post, safe_hud


def camera(site, dx, dy, *, opening=False, adjoining=False, damp=False):
    """Pixel error -> bounded right-stick pulse, using the local PS5 calibration."""
    if abs(dx)<4:
        dx = 0
    if abs(dy)<4:
        dy = 0
    if opening:
        if site == 1 and 115<dx<485 and -242<dy<-155:
            x,y,t = stick(dx*1.065,dy*1.10,2.50)
            return ("camera",t,x,y)
        if site == 2 and abs(dx-99)<8 and abs(dy+38)<8:
            return ("camera",.163,.673,-.651)
        if site == 2 and -4<dx<23 and -70<dy<-49:
            return ("camera",.204,.225 if dx>12 else .126,-.923)
        if site == 4 and -53<dx<-27 and -73<dy<-56:
            return ("camera",.177,-.305,-.891)
        if site == 4 and abs(dx+85)<14 and abs(dy+72)<9:
            return ("camera",.198,-.402,-.846)
        if site == 5 and abs(dx-169)<16 and abs(dy-15)<10:
            return ("camera",.183,.917,.186)
        if site == 5 and -319<dx<-107 and abs(dy)<27:
            return camera(5,dx*(1.24 if dx<-228 else 1.175),dy*.84)
        if site == 7 and abs(dx+301)<19 and abs(dy+76)<10:
            return ("camera",.271,-.783,-.511)
    if adjoining and 132<=abs(dx)<=249:
        dx *= 1.103
    elif opening and site in (2,4,5,7):
        dx *= 1.08
    if site in (2,4,5,7) and not opening and not adjoining and abs(dx)<42 and abs(dy)<23:
        if abs(dy)<=POSTS[site][2] and abs(dx)>POSTS[site][2]:
            dy = 0
        elif abs(dy)<=18:
            dy *= .70 if abs(dy)<=10 else .62
    if damp:
        dx *= .70
        dy *= .70
    mag = hypot(dx,2.52*dy)
    if mag>306:
        x,y,t = stick(dx*1.065,dy*1.10,2.50)
        return ("camera",t,x,y)
    if mag<1:
        return None
    if mag<60:
        t = .100
        power = np.interp(mag,[0,8,15,22,38,47,60],[.33,.46,.54,.64,.74,.83,.91])
    elif mag<102:
        t = .132
        power = np.interp(mag,[60,84,102],[.795,.865,.93])
    else:
        t = np.interp(mag,[102,128,165,184,220,260,306],[.143,.157,.178,.188,.21,.234,.265])
        power = .936
    return ("camera",float(t),float(power*dx/mag),float(power*dy*2.52/mag))


def neighbour(site, remaining, cards, here):
    if site==1 or remaining<=1 or here[0]<=.64:
        return None
    side = POSTS[site][1]
    near = sorted((side*(u-here[1]), v-here[2], score) for score,u,v in cards
                  if side*(u-here[1])>35 and abs(v-here[2])<66 and score>.64)
    if not near:
        return None
    gap,dy,_ = near[0]
    # At 04 the gaps alternate. A missed intermediate card must not skip a field.
    lo,hi = ((45,112) if remaining in (4,2) else (122,205)) if site==4 else (122,254)
    if lo<=gap<=hi:
        if site==4 and gap<106:
            dy *= .60
        return camera(site,gap*side,dy,adjoining=True)
    return None


def choose(site, marks, fields):
    if not fields or not marks:
        return None
    direction = POSTS[site][1]
    if site==1:
        direct = [v for v in fields if v[0]>.64]
        if not direct:
            return None
        return max(direct,key=lambda q:q[1])
    strong = [v for v in fields if v[0]>.64]
    if site==4 and strong:
        if len(marks)==4:
            expected = 640+(marks[-1][0]-9)*8
            nearest = min(fields,key=lambda p:abs(p[1]-expected))
            if abs(nearest[1]-expected)<60 and abs(nearest[1]-640)>35:
                return nearest
        return max(strong,key=lambda q:q[1])
    if site in (2,5,7) and len(strong)==len(marks):
        return min(strong,key=lambda q:q[1])
    x = marks[0 if direction>0 else -1][0]
    estimate = 640+(x-9)*{2:8.7,4:7.8,5:7.8,7:7.3}[site]
    good = [a for a in fields if abs(a[1]-estimate)<96]
    if good:
        return min(good,key=lambda a:abs(a[1]-estimate)+(.0 if a[0]>.64 else 30))
    if len(strong)>=len(marks):
        return min(strong,key=lambda a:direction*a[1])
    # The compass can still be catching up with a long camera movement.
    if strong and abs(strong[0][1]-estimate)<154:
        return strong[0]
    return None


class Station:
    def __init__(self, site, refs):
        self.site = site
        self.refs = refs
        self.total,self.direction,self.tol,self.interval = POSTS[site]
        self.remaining = self.total
        self.located = False
        self.seen_row = self.seen_pair = self.across = self.shifted = False
        self.candidate = None
        self.anchor = None
        self.moves = self.presses = self.repeated = 0
        self.awaiting = False
        self.previous = None
        self.last = -100.
        self.cards = []
        self.marks = []

    def final_seven(self, f, x, y):
        # Require a positive view of the third column BEFORE the pair,
        # followed by two distinct, aligned HUD observations of the last one.
        old = self.candidate
        self.candidate = None
        if not (self.seen_row and self.seen_pair and self.remaining==1 and
                self.presses==2 and hud_stage(f) and not path_point(f)):
            return False
        icons = [(u,v) for u,v in cues(f) if 160<=v<=385]
        if len(icons)!=1 or len(self.marks)!=1:
            return False
        u,v = icons[0]
        a,b = self.marks[0]
        if not (6<=a<=12 and 48<=b<=58 and abs(x-640)<=6 and abs(y-360)<=8 and
                abs(u-x)<=1 and abs(v+48-y)<=1 and self.refs.last7(f)>=.84):
            return False
        self.candidate = (f,(a,b),x,y)
        return bool(old and not np.array_equal(old[0],f) and dist(old[1],(a,b))<=2
                    and max(abs(x-old[2]),abs(y-old[3]))<=2)

    def decide(self, f, now):
        """One new image per decision. Commands never stand in for game feedback."""
        site = self.site
        marks = self.marks = points(f)
        self.cards = []
        if not safe_hud(f) or not north(f):
            self.candidate = None
            return ("observe",)
        if not self.located:
            if not at_post(site,f,marks):
                return ("observe",)
            self.located = True
        elapsed = now-self.last
        if self.awaiting:
            if len(marks)==self.remaining-1 and marks and elapsed>=.215:
                self.awaiting = False
                self.remaining -= 1
                self.moves = self.repeated = 0
                self.previous = None
            elif elapsed<max(.74,self.interval) or not marks:
                return ("observe",)
            elif len(marks)==self.remaining and self.repeated<1:
                self.repeated += 1
                self.awaiting = False
            else:
                return ("observe",)
        if not marks or len(marks)!=self.remaining or (path_point(f) and not hud_stage(f)):
            self.candidate = None
            return ("observe",)
        cards = self.cards = [v for v in upper(f,site) if 76<v[1]<1204 and 80<v[2]<565]
        if site==1 and not self.moves and not self.presses and not any(
                v[0]>.64 and v[1]>640 for v in cards):
            pair = self.refs.row1(f)
            if pair:
                cards[:] = pair
        if site==4 and self.remaining==1 and not any(v[0]>.64 for v in cards):
            single = self.refs.last4(f)
            if single:
                cards[:] = [single]
        if not hud_stage(f) and not cards:
            return ("observe",)
        if site==7:
            if self.remaining==3 and self.presses==0:
                cols = [(x,y) for x,y in cues(f) if 120<y<395]
                if len(cols)==3 and any(abs(x-cols[-1][0])<10 and s>.64 for s,x,y in cards):
                    self.seen_row = True
            if self.remaining==2 and self.presses==1:
                self.seen_pair = True
        if (site==1 and self.remaining==1 and not self.across and hud_stage(f)
                and 42<=marks[0][0]<=75 and 32<=marks[0][1]<=60 and elapsed>.214):
            self.across = True
            return ("camera",.352,.97,0.)
        if (site==1 and self.remaining==1 and not self.across and
                -73<marks[0][0]<-25 and elapsed>.214):
            self.across = True
            return ("camera",.363,-.970,0.)
        best = choose(site,marks,cards)
        if (site==7 and self.remaining==3 and not self.moves and not self.presses
                and -68<=marks[0][0]<-46 and 42<=marks[0][1]<=63 and
                len(cards)>=2 and max(x for _,x,y in cards)<652 and
                all(205<y<369 for _,x,y in cards)):
            # Leftmost marker can extend past the crop. Recenter the row
            # and require a fresh visible match before any confirmation.
            self.moves += 1
            return camera(7,-423,-67,opening=True)
        if site==5 and self.previous and self.previous[0]>225 and self.remaining==3:
            direct = [c for c in cards if c[0]>.64]
            if direct and abs(min(direct,key=lambda c:c[1])[1]-640)<85:
                best = min(direct,key=lambda c:c[1])
        if not best:
            self.candidate = None
            return ("observe",)
        confidence,x,y = best
        dx,dy = x-640,y-360
        if abs(dx)<=self.tol and abs(dy)<=self.tol:
            if elapsed<self.interval:
                return ("observe",)
            if confidence<=.64:
                if site!=7 or not self.final_seven(f,x,y):
                    if (site==7 and self.remaining==1 and not self.shifted and
                            not self.seen_row and self.refs.blocked7(f)>.90 and
                            dist(marks[0],(10,51))<4 and elapsed>1.0):
                        return ("obstructed",)
                    return ("observe",)
            self.anchor = last_anchor(f)
            if site==5 and self.remaining==1 and self.anchor is None:
                return ("observe",)
            return ("confirm",neighbour(site,self.remaining,cards,best),confidence)
        self.candidate = None
        if elapsed<.28 or self.moves>=6:
            return ("observe",)
        reverse = self.previous and np.dot(self.previous,(dx,dy))<0
        self.previous = (dx,dy)
        cmd = camera(site,dx,dy,opening=not self.presses and not self.moves,
                     damp=bool(reverse and abs(dx)<60 and abs(dy)<38))
        if cmd:
            self.moves += 1
            return cmd
        return ("observe",)

    def sent(self, t):
        self.last = t
        self.awaiting = True
        self.presses += 1
        self.candidate = None
