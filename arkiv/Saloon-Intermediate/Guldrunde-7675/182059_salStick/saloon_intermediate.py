"""Round log and results for Saloon Intermediate at booth 4."""
from frames import capture, ms
from hunting_sticks import Record, guard, wait as sleep
from saloon_hud import panel, result_pause
from session import Session

GOLD = 7500


class Round(Session):
    def __init__(self):
        super().__init__('saloonIntermediate')
        self.started = False
        self.began = ms()
        self.inputs = []

    def guard(self):
        guard()

    save = Record.save


def finish(c,p):
    p.release_all()
    if getattr(c,'stale',False):return
    sleep(.356)
    f=capture(p)
    c.pics['end']=f
    for i in range(52):
        c.guard()
        if c.s.hud(f):
            h=panel(f.bgr)
            if not (h.time_ms and h.time_ms<2350 or h.score and h.score>=GOLD):
                p.tap('options',.085)
                sleep(.884)
                f=capture(p)
                c.pics['pause']=f
                print('pause',c.s.paused(f),flush=True)
                return
        elif c.s.end_screen(f):
            if not c.s.bottom(f):
                p.tap('up',.065);sleep(.546)
                f=capture(p)
            if c.s.end_screen(f):
                c.pics['final']=f
                p.tap('options',.084);sleep(.904)
                f=capture(p);c.pics['resultPause']=f
                print('result pause',result_pause(f),flush=True)
                return
        elif result_pause(f) or c.s.paused(f) or c.s.paused_restart(f):break
        sleep(.225)
        f=capture(p)
    c.pics['check']=f
