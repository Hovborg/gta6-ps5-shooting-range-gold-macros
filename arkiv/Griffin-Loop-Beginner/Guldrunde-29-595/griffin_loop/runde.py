"""Griffin Loop Beginner. Synchronous decisions, asynchronous pictures and storage."""
from math import dist
import numpy as np
from .kompas import delta, angle
from .kompas import north, get_pose
from .fields import stick, path_point
from .hud import hud_stage, active
from .rute import POSTS
from .afgang4 import variant
from .syn import points, closed, safe_hud, same
from .post import Station
from .bro import NoView


class Lost(RuntimeError):
    """No known safe next action at the current post."""


class Round:
    def __init__(self, io, refs):
        self.io, self.refs = io, refs
        self.site = None
        self.state = None
        self.stations = []
        self.after_line = False

    def phase(self, state):
        self.state = state
        self.io.log("state",state,self.site)

    def approach(self, start):
        io,site = self.io,self.site
        self.phase("ankomst")
        # Sample as soon as the fixed inputs have ended. Later 'pic' rows are
        # historical observations, not delays or more movement commands.
        after = start + {1:2.22,2:2.85,4:3.26,5:1.55,7:2.86}[site]
        threshold = start + {1:2.36,2:3.34,4:3.58,5:1.98,7:3.35}[site]
        prev = None
        tried = set()
        until = threshold+1.34
        while io.now()<until:
            f = io.frame(after)
            if safe_hud(f) and (hud_stage(f) or len(points(f))==POSTS[site][0]):
                io.mark(f"ankomst{site}",f)
                return
            pose = get_pose(f) if safe_hud(f) else None
            cmd = self.refs.approach(site,prev,pose,f) if io.now()>=threshold else None
            prev = pose
            signature = (cmd[0],cmd[1] if cmd[0]=="step" and site in (2,5) else 0) if cmd else None
            if cmd and signature not in tried:
                io.mark(f"naer{site}",f)
                io.log("approach",site,pose,cmd)
                tried.add(signature)
                after = io.pulse(*cmd)+(.39 if cmd[0]=="step" else .28)
                until = after+(1.85 if cmd[0]=="l1" else 1.08)
                prev = None
            else:
                after = io.last+.043
        io.mark(f"stop{site}",f)
        io.log("arrival_failed",site,active(f),hud_stage(f),points(f),get_pose(f),north(f),path_point(f))
        raise Lost(f"Ubekræftet ankomst ved {site:02}")

    def obstruction(self, s, f):
        io = self.io
        g = io.frame(io.last+.060)
        if not (safe_hud(g) and self.refs.blocked7(g)>.90 and north(g)
                and self.refs.blocked7(f)>.90 and len(points(g))==1
                and dist(points(g)[0],(10,51))<4 and not path_point(g)
                and abs(delta(-angle(north(g)),153.4))<3):
            raise Lost("Uafklaret udsyn ved 07")
        io.mark("skjult7",g)
        io.button("l2",False)
        io.sleep(.22)
        # Recheck after the zoom change, while standing still.
        h = io.frame(io.now())
        if not (safe_hud(h) and len(points(h))==1 and not path_point(h) and north(h)
                and dist(points(h)[0],(10,51))<6 and abs(delta(-angle(north(h)),153.4))<4):
            raise Lost("Udsynet ændrede sig ved 07")
        end = io.pulse("step",.48,-.92,.32)
        a = io.frame(end+.38)
        b = io.frame(io.last+.07)
        if not all(safe_hud(v) and len(points(v))==1 and north(v)
                   and abs(delta(-angle(north(v)),153.4))<5 and
                   24<=points(v)[0][0]<=46 for v in (a,b)):
            raise Lost("Placering efter korrektion ved 07")
        s.shifted = True
        s.moves = 0
        io.button("l2",True)
        return io.now()+.425

    def station(self, blocked=False):
        io,site = self.io,self.site
        self.phase("post")
        s = Station(site,self.refs)
        if blocked and site in (1,4,7):
            s.located = True
            s.remaining = int(blocked)
            s.presses = s.total-s.remaining
        io.button("l2",True)
        held = True
        try:
            after = io.now()+(.405 if site in (1,2) else .375)
            progress = after
            while io.now()-progress<1.6:
                f = io.frame(after)
                cmd = s.decide(f,io.last)
                if not s.moves and not s.presses and not getattr(s,"pictured",False):
                    io.mark(f"udsyn{site}",f)
                    s.pictured = True
                io.log("view",site,s.remaining,s.marks,s.cards,cmd)
                if cmd[0]=="observe":
                    after = io.last+.037
                    continue
                io.mark(f"post{site}",f)
                if cmd[0]=="camera":
                    wait = .178 if cmd[1]>.19 or site==1 else .153
                    after = io.pulse(*cmd)+wait
                elif cmd[0]=="obstructed":
                    after = self.obstruction(s,f)
                elif cmd[0]=="confirm":
                    # Support one more try if the HUD explicitly retains a marker.
                    # Never walk away on the count of controller inputs alone.
                    start = io.now()
                    io.pulse("r2",.064)
                    s.sent(start)
                    io.log("confirmed_input",site,s.remaining,cmd[2],s.anchor)
                    if s.remaining==1:
                        io.button("l2",False)
                        held = False
                        after = start+.167
                        previous = None
                        while io.now()-start<1.33:
                            g = io.frame(after)
                            pose = closed(g)
                            if pose:
                                io.mark(f"slut{site}",g)
                                self.departure(s,pose,g)
                                self.stations.append(site)
                                return
                            # The overlay has closed but a marker is still there.
                            if (io.now()-start>.64 and not s.repeated and safe_hud(g)
                                    and not path_point(g) and north(g) and len(points(g))==1
                                    and previous and dist(points(g)[0],previous)<3):
                                io.log("remaining",site,points(g))
                                io.button("l2",True)
                                held = True
                                after = io.now()+.435
                                s.moves = 0
                                break
                            previous = points(g)[0] if safe_hud(g) and len(points(g))==1 else None
                            after = io.last+.016
                        if not held:
                            raise Lost(f"Uklar afslutning ved {site:02}")
                    elif cmd[1]:
                        io.sleep(.049)
                        end = io.pulse(*cmd[1])
                        after = max(end+.175,start+s.interval-.070)
                    else:
                        after = start+.224
                else:
                    raise ValueError(cmd)
                progress = io.now()
            io.mark(f"stop{site}",f)
            raise Lost(f"Ingen sikker fremdrift ved {site:02}")
        finally:
            if held:
                io.button("l2",False)

    def departure(self, s, a, frame):
        io,site = self.io,self.site
        self.phase("afgang")
        after = io.last+.018
        turns = steps = 0
        anchor = s.anchor
        until = io.now()+1.25
        while io.now()<until:
            f = io.frame(after)
            b = closed(f)
            decision = self.refs.exit(site,a,b,anchor)
            route = None
            if site==4 and decision[0] in ("step","ready"):
                route = variant(a,b)
                decision = ("ready",) if route else ("unknown",)
            if (site==5 and decision[0]=="ready" and b["h"]<75.3 and b["p"][0]<130 and
                    turns<2 and anchor and anchor[0]>=56):
                decision = ("turn",77.43-b["h"])
            if site==7 and same(a,b):
                # The finish text can disappear late in the game. The map
                # pair and the absence of red points are still mandatory.
                if (b["edge"] and decision[0]=="wait" and anchor and
                    dist(b["p"],self.refs.edge7["p"])<=4.5 and
                    abs(delta(b["h"],self.refs.edge7["h"]))<=2 and
                    dist(anchor,(-6,-58))<14 and not steps):
                    decision = ("step",.465,.89,.185)
                if decision[0]=="ready" and not (
                        max(m(f) for m in self.refs.final7)>.65 or
                        (anchor and -24<anchor[0]<23 and -85<anchor[1]<-40)):
                    raise Lost("Målmarkør uklar")
            io.log("gate",site,a,b,anchor,decision)
            after = io.last+.018
            a = b
            if decision[0]=="wait":
                continue
            io.mark(f"afgang{site}",f)
            if decision[0]=="ready":
                # The two verified observations are the release condition.
                # No fixed wait after confirmed completion.
                if site==4:
                    io.legs[5] = io.legs.to5[route]
                    io.log("route4",route,b["p"],b["h"])
                io.log("closed",site,s.presses)
                return
            if decision[0]=="turn":
                err = decision[1]
                if turns>=2 or (turns and abs(err)>(15 if site==2 else 11)):
                    break
                turns += 1
                axis = err*(4.5 if abs(err)<23 else 7.6)
                if site==2 and 48<=abs(err)<=64:
                    axis = float(np.copysign(326,err))
                if site==5 and 2<=err<8:
                    axis = err*5.7+6
                if site==2 and 64<abs(err)<=88:
                    axis = float(np.copysign(np.interp(abs(err),[64,68,78,88],
                                                       [359,405,497,579]),err))
                if site==7 and abs(err)<33:
                    axis = err*3.36
                    if 9<=err<=15:
                        axis = 52.
                x,y,t = stick(float(np.clip(axis,-697,697))*1.065,0,2.50)
                after = io.pulse("camera",t,x,y)+(.285 if site==2 else .208)
            elif decision[0]=="step" and not steps:
                steps += 1
                after = io.pulse(*decision)+.33
                anchor = None
            else:
                break
            a = None
            until = after+1.15
        raise Lost(f"Ikke klar til afgang ved {site:02}")

    def course(self, resume=None, passed=False):
        if resume is not None and not passed:
            self.site = resume
            self.station()
        for self.site in POSTS:
            if resume is not None and self.site<=resume:
                continue
            self.phase("løb")
            start = self.io.leg(self.site)
            self.approach(start)
            self.station()
        self.site = 8
        self.phase("END")
        self.io.leg(8)
        self.after_line = True
