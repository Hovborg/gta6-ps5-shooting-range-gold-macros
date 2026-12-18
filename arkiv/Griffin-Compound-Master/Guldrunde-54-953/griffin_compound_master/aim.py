"""Track the single scoring ring on each Compound Master target."""
import copy
import math

from . import midtpost, pletter, skivefind
from .templates import reader, templates
from .tracking import MasterPost
from .sigte import BREMS, HAGL, PISTOL, Vaaben

# Recoil samples are (seconds after R2, horizontal offset, vertical offset).
pistol = copy.deepcopy(PISTOL)
pistol.interval = .335
pistol.rekyl = [
    (.20, 0, 0), (.27, -1, 2), (.32, 0, 14), (.37, 1, 11), (.42, 2, 8),
    (.47, 3, 6), (.52, 3, 5), (.57, 3, 5), (.64, 0, 0),
]
pistol.ro, pistol.sikker = .37, .44
rifle = Vaaben("Duke 556", PISTOL.loft, PISTOL.trin, 720., .26, [
    (.19, 0, 0), (.27, -2, 4), (.32, -2, 4), (.38, -2, 1),
    (.45, 0, 1), (.48, 0, 0), (.55, 0, 0),
], BREMS)
rifle.ro, rifle.sikker = .33, .34
shotgun = copy.deepcopy(HAGL)
shotgun.rekyl = [
    (.18, 0, 0), (.22, 0, 16), (.27, -1, 24), (.32, -4, 27), (.37, -3, 24),
    (.42, -2, 15), (.47, -1, 3), (.52, -1, -6), (.57, -2, -11), (.62, 0, -11),
    (.67, 0, -8), (.72, 0, -4), (.77, 0, -2), (.82, 0, 0), (.9, 0, 0),
]
shotgun.interval, shotgun.ro, shotgun.sikker = 1.05, .59, .76
focused = copy.deepcopy(rifle)
focused.loft *= .61
focused.trin *= .61


def configure():
    pletter.Y1 = 590
    skivefind.find = reader(templates())


class MissingRing(RuntimeError):
    """Retry the same target when the latest frame lacks a confirmed centre."""


class Post(MasterPost):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.g.skyd = self.fire

    def se(self, f, t):
        # A close target can lose its arrow. Discard the old arrow offset first.
        for m in self.m:
            m.off = {}
        if not super().se(f, t):
            return False
        for m in self.m:
            if m.set != t or (not m.off and m.valg != "k" and m.kval):
                continue
            m.valg = "h"
            offset = m.off.get("h")
            if offset:
                m.last_ring = t, m.pil, offset
            elif hasattr(m, "last_ring"):
                # The reticle can obscure a recent match on this same target.
                stamp, arrow, previous = m.last_ring
                if (t-stamp < .72 and math.dist(arrow, m.pil) < 205
                        and math.hypot(m.pil[0]+previous[0], m.pil[1]+previous[1]) < 64):
                    offset = previous
            m.mid = offset[:2] if offset else (0., .70*self.hk/(m.Y+42))
            m.vh = self.v + (m.pil[1]+m.mid[1])*m.k
            m.midset = t if offset else -1.
            m.kval = offset[2] if offset else 0.
        return True

    def en(self, m):
        if self.navn == "01" and m.nr == self.orden[3] and self.g.skudtid > 0:
            self.s.til(self.g.skudtid + .57)
            self.billede()
        if self.navn == "07" and m.nr == self.orden[-1] and getattr(self.s, "fok", None):
            # Wait for the nearer target to fall during Focus.
            self.s.til(self.g.skudtid + .95)
            self.billede()
        for attempt in range(3):
            try:
                return super().en(m)
            except MissingRing:
                if attempt == 2:
                    raise
                self.billede(.16)

    def fire(self):
        target = self.nu
        if not target or target.midset != self.s.t or target.valg != "h" or not target.kval:
            raise MissingRing(f"No confirmed scoring ring at {self.navn}")
        self.s.log("confirmed", self.navn, target.nr, round(target.kval, 2))
        midtpost.Ladt.skyd(self.g)
