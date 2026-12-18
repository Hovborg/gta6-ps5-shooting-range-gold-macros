"""Track the single scoring ring on each Compound Advanced target."""
import copy
import math
from functools import lru_cache

import cv2 as cv
import numpy as np

from . import midtpost, pletter, skivefind
from .compound_screens import frame
from .sigte import BREMS, HAGL, PISTOL, Vaaben

# Recoil samples are (seconds after R2, horizontal offset, vertical offset).
pistol = copy.deepcopy(PISTOL)
pistol.interval = .335
pistol.rekyl = [
    (.20, 0, 0), (.24, -3, 3), (.29, -3, 14), (.34, -1, 12), (.39, 0, 9),
    (.44, 2, 5), (.49, 3, 4), (.54, 3, 3), (.58, 0, 0),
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
focused = copy.deepcopy(shotgun)
focused.loft *= .61
focused.trin *= .61


def templates():
    # The first pair gives one example of each target. Keep the ring three
    # pixels above the centre of each 85 × 91 crop at the reference scale.
    gray = cv.cvtColor(frame("targets.png"), cv.COLOR_BGR2GRAY)
    refs = [gray[y-45:y+46, x-42:x+43].copy() for x, y in ((608, 68), (912, 111))]
    if min(ref.std() for ref in refs) < 3:
        raise ValueError("Check both targets in targets.png")
    return refs


def reader(refs):
    @lru_cache(maxsize=240)
    def template(j, n):
        return cv.resize(refs[j], (2*n+1, 2*n+1), interpolation=cv.INTER_AREA)

    def find(f, x, scale, y0=10, y1=560, dx=45, *args, **kwargs):
        # The shared tracker predicts the search area from the minimap or arrow.
        a = max(0, int(x - dx - 1.04 * scale))
        b = min(1280, int(x + dx + 1.04 * scale))
        c = max(0, int(y0 - 2 * scale))
        d = min(720, int(y1 - .12 * scale))
        if min(d-c, b-a) < 10:
            return None
        gray = cv.cvtColor(f[c:d, a:b], cv.COLOR_BGR2GRAY)
        if a < 646 and b > 634 and c < 366 and d > 354:
            u, v = 640 - a, 360 - c
            region = gray[max(0, v-12):v+13, max(0, u-12):u+13]
            if region.size:
                cv.circle(gray, (u, v), 5, int(np.median(region)), -1)
        best = None
        for n in {max(9, round(scale*k)) for k in (.33, .39, .45, .51)}:
            if min(gray.shape) <= 2*n:
                continue
            for j in (0, 1):
                scores = cv.matchTemplate(gray, template(j, n), cv.TM_CCOEFF_NORMED)
                _, quality, _, (px, py) = cv.minMaxLoc(scores)
                cx, cy = px + a + n, py + c + n - 6*n/85
                if quality < .72 or abs(cx-x) > dx + max(3., .49*scale):
                    continue
                if not y0 - 1.42*scale < cy < y1 - .68*scale:
                    continue
                if best is None or quality > best["v"]:
                    best = dict(v=quality, h=(cx, cy, quality), k=None, s=scale)
        return best
    return find


def configure():
    # The per-attempt package isolates the shared tracker from other courses.
    pletter.Y1 = 590
    skivefind.find = reader(templates())


class Post(midtpost.MidtPost):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.g.skyd = self.fire

    def se(self, f, t):
        # Discard the arrow correction before reading a close target directly.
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
                # The reticle can cover a ring just measured on this same target.
                stamp, arrow, previous = m.last_ring
                if (t - stamp < .98 and math.dist(arrow, m.pil) < (312 if self.navn == "05" else 42)
                        and math.hypot(m.pil[0]+previous[0], m.pil[1]+previous[1]) < 16):
                    offset = previous
            m.mid = offset[:2] if offset else (0., .70*self.hk/(m.Y+42))
            m.vh = self.v + (m.pil[1] + m.mid[1])*m.k
            m.midset = t if offset else -1.
            m.kval = offset[2] if offset else 0.
        return True

    def fire(self):
        target = self.nu
        if not target or target.midset != self.s.t or target.valg != "h" or not target.kval:
            raise RuntimeError(f"No confirmed scoring ring at {self.navn}")
        self.s.log("confirmed", self.navn, target.nr, round(target.kval, 2))
        midtpost.Ladt.skyd(self.g)
