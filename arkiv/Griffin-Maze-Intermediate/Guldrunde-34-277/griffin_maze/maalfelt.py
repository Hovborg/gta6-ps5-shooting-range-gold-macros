"""Find det lyseroede maalfelt i billedet, og loeb hen imod det. Kortets prik er upraecis paa over ca. 150 enheders afstand."""
import math

import cv2 as cv
import numpy as np

from .gl import P, now
from .verden import kompas


def lyseroed(f):
    """Den synlige del af maalfeltet ved jorden -> (venstre, hoejre kolonne) eller None. Figuren kan staa midt for det."""
    g = cv.blur(f[406:450], (5, 5)).astype(np.int16)
    b, gr, r = g[..., 0], g[..., 1], g[..., 2]
    k = ((r - gr > 25) & (b - gr > 8) & (r - b > 8)).mean(0) > .4
    k = cv.morphologyEx(k.astype(np.uint8)[None], cv.MORPH_OPEN, np.ones((1, 9), np.uint8))[0]
    x = np.nonzero(k)[0]
    return None if len(x) < 14 else (int(x[0]), int(x[-1]))


def retning(f, h):
    """Kompasretningen mod midten af den synlige del, eller None"""
    z = lyseroed(f)
    return z and h + math.degrees(math.atan((.5 * (z[0] + z[1]) - 640) / 960))


def loeb_i_maal(s, r, graenser, slut, tid=4.):
    """Loeb i retning r, og ret ind efter maalfeltet. slut(f): maalet er naaet. Kameraet staar stille. -> bool"""
    t0, n, spor, h = now(), 0, [], None
    s.stick("right", 0, 0)
    while now() < t0 + tid:
        s.til(t0 + n * P)
        n += 1
        f = s.billede()
        if slut(f):
            s.log("maalfelt", spor)
            return True
        heading = kompas(f)
        if heading is not None:
            h, last = heading, now()
        if h is None or now() - last > .8:
            raise RuntimeError("Lost compass on the way to the finish")
        v = retning(f, h)
        if v is not None and graenser[0] <= v <= graenser[1]:
            r = v
        if not spor or now() - t0 > spor[-1][0] + .15:
            spor.append((round(now() - t0, 2), round(r, 1), v is not None, round(h, 1)))
        v = math.radians(r - h)
        s.stick("left", math.sin(v), -math.cos(v))
    s.log("maalfelt", spor)
    return False
