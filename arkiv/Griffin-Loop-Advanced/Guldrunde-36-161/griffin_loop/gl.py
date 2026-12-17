"""Single-attempt clock, frame reader and tracked controller input."""
import threading
import time

import cv2 as cv
import numpy as np
from lokale_filer import guard

from .bro import Direct, idle, NoView

P = 1 / 29.97
now = time.perf_counter


class Kamera:
    """Keep only the latest distinct frame. Yield briefly for scheduled input."""

    def __init__(self, pad):
        self.ps = pad
        self.cond = threading.Condition()
        self.slut = threading.Event()
        self.sidst = self.fejl = self.send = None
        self.n = 0
        self.traad = threading.Thread(target=self._laes, daemon=True)

    def _laes(self):
        try:
            while not self.slut.is_set():
                a = now()
                q = self.send
                if q is not None and q - .0105 < a < q + .030:
                    self.slut.wait(.0004)
                    continue
                w, h, raw = self.ps.frame()
                if (w, h) != (1280, 720) or len(raw) != 1280 * 720 * 3:
                    raise NoView("Expected 1280 × 720 RGB")
                if self.sidst and raw == self.sidst[2]:
                    self.slut.wait(.0015)
                    continue
                with self.cond:
                    self.n += 1
                    self.sidst = (a, self.n, bytes(raw))
                    self.cond.notify_all()
                self.slut.wait(.0015)
        except BaseException as exc:
            with self.cond:
                self.fejl = exc
                self.cond.notify_all()

    def ny(self, efter_n=-1, efter_t=0., timeout=.8):
        end = max(now(), efter_t) + timeout
        with self.cond:
            while True:
                guard()
                if self.fejl:
                    raise self.fejl
                frame = self.sidst
                if frame and frame[1] > efter_n and frame[0] > max(efter_t, now() - .105):
                    break
                if now() >= end:
                    raise NoView("No fresh frame")
                self.cond.wait(.012)
        stamp, number, raw = frame
        rgb = np.frombuffer(raw, np.uint8).reshape(720, 1280, 3)
        return stamp, number, cv.cvtColor(rgb, cv.COLOR_RGB2BGR)


class Spil:
    """Use the verified client for both video and input. Never record the screen."""

    def __init__(self, client, refs):
        self.pad = Direct(client)
        self.refs = refs
        self.start = now()
        self.haendelser = []
        self.resultat = {}
        self.stik = {"left": (0., 0.), "right": (0., 0.)}
        self.nede = set()
        self._tjek = 0.
        self.planlagt = []
        self.kam = Kamera(self.pad)
        self.n = -1

    def __enter__(self):
        if self.pad.size() != (1280, 720):
            raise NoView("Expected 1280 × 720")
        idle(self.pad)
        self.kam.traad.start()
        return self

    def __exit__(self, *exc):
        self.kam.slut.set()
        try:
            self.pad.close()
        finally:
            self.kam.traad.join(1.7)

    def log(self, *r):
        self.haendelser.append([round(now() - self.start, 4), *r])

    def op_senere(self, k, t):
        self.planlagt.append((t, k))
        self.planlagt.sort()

    def check(self):
        t = now()
        while self.planlagt and self.planlagt[0][0] <= t:
            self.op(self.planlagt.pop(0)[1])
        if t - self._tjek > .02:
            self._tjek = t
            guard()
            if self.kam.fejl:
                raise self.kam.fejl
            if t - self.start > 100:
                raise NoView("Run timed out")
            if self.kam.sidst and t - self.kam.sidst[0] > .8:
                raise NoView("Video stopped")

    def sov(self, s):
        slut = now() + s
        while True:
            self.check()
            r = slut - now()
            if r <= 0:
                return
            time.sleep(min(r, .004))

    # ---- input
    def stick(self, hvilken, x, y, log=True):
        x = max(-1., min(1., float(x)))
        y = max(-1., min(1., float(y)))
        if self.stik[hvilken] == (x, y):
            return
        self.check()
        self.pad.stick(hvilken, x, y)
        self.stik[hvilken] = (x, y)
        if log:
            self.log(hvilken, round(x, 4), round(y, 4))

    def ned(self, k):
        self.check()
        if k not in self.nede:
            self.pad.press(k)
            self.nede.add(k)
            self.log("+" + k)

    def op(self, k):
        if k in self.nede:
            self.pad.release(k)
            self.nede.discard(k)
            self.log("-" + k)

    def tryk(self, k, s=.083):
        self.ned(k)
        try:
            self.sov(s)
        finally:
            self.op(k)

    # ---- takt: hver staavaerdi holdes et helt antal spilbilleder
    def til(self, t, send=False):
        if send:
            self.kam.send = t
        while True:
            self.check()
            r = t - now()
            if r <= 0:
                return
            time.sleep(min(.008, r - .001) if r > .002 else 0)
            if r > .02:
                self.check()

    def spil(self, seq, hvilken="right", t0=None, slut=True):
        """Send en vaerdi (x,y) pr. spilbillede. Returnerer tidspunktet for slutningen."""
        t = now() if t0 is None else t0
        foerst = True
        for x, y in seq:
            ny = self.stik[hvilken] != (max(-1., min(1., float(x))), max(-1., min(1., float(y))))
            self.til(t, ny)
            if foerst:
                # Kom det foerste udslag for sent afsted, flyttes resten med. Ellers kan spillet springe det over
                self.check()
                t = max(t, now())
                foerst = False
            self.stick(hvilken, x, y)
            self.kam.send = None
            t += P
        if slut:
            self.til(t, True)
            self.stick(hvilken, 0, 0)
            self.kam.send = None
        return t

    # ---- billeder
    def billede(self, efter=0.):
        """Naeste nye billede, eventuelt foerst hentet efter tidspunktet efter (perf_counter)."""
        while self.planlagt and self.planlagt[0][0] < max(efter, now() + .012):
            self.til(self.planlagt[0][0] + .0005)
        self.check()
        self.t, self.n, self.f = self.kam.ny(self.n, efter)
        return self.f

    def vent(self, test, timeout, to=True, fra=0.):
        """Vent paa, at test(billede) er sand (to gange i traek, hvis to). Returnerer billedet eller None."""
        slut = now() + timeout
        sidst = False
        while now() < slut:
            f = self.billede(fra)
            if test(f):
                if sidst or not to:
                    return f
                sidst = True
            else:
                sidst = False
        return None
