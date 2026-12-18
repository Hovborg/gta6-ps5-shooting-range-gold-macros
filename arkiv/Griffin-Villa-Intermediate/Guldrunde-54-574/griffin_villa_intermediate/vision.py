"""Read the minimap, target arrows and locally supplied image crops at 720p."""

import cv2 as cv
import numpy as np
import lokale_filer as local

from . import verden as v
from .gl import now
from .kontrol import north as primary_north


def frame(name):
    f = cv.imread(str(local.REFS / "griffin" / "villa" / name))
    if f is None or f.shape != (720, 1280, 3) or f.std() < 3:
        raise ValueError(f"Expected a full 1280 × 720 frame in {name}")
    return f


def crop(name, width, height):
    f = cv.imread(str(local.REFS / "griffin" / "villa" / (name + ".png")), cv.IMREAD_GRAYSCALE)
    if f is None or f.shape != (height, width) or f.std() < 3:
        raise ValueError(f"Check the {width} × {height} crop in {name}.png")
    return f


def oversigt(s, navn, vent):
    f = s.billede(now() + vent)
    s.mark(navn, f)
    s.log(navn, v.kompas(f), kort(f), [p for p in pile(f) if p[2] > 0.79 and p[0] < 1190])
    return f


ikon = crop("north-alt", 15, 15)


def nord(f):
    q = primary_north(f)
    if q is not None:
        return q
    a = cv.cvtColor(f[532:715, 7:315], cv.COLOR_BGR2GRAY)
    z = cv.matchTemplate(a, ikon, cv.TM_CCOEFF_NORMED)
    z[13:-13, 14:-14] = -1
    _, k, _, (x, y) = cv.minMaxLoc(z)
    i, j = x + 14, y + 539
    if k > 0.86 and min(abs(i - 21), abs(i - 299), abs(j - 547), abs(j - 701)) <= 2:
        return i - 160, 664 - j, k


v.north = nord


def kort(f):
    b, g, red = cv.split(f[537:706, 9:313].astype(np.int16))
    m = ((red - g > 44) & (red - b > 38) & (red > 87)).astype(np.uint8)
    _, _, st, c = cv.connectedComponentsWithStats(m)
    return sorted(
        [
            (round(x - 151), round(127 - y))
            for (_, _, w, h, are), (x, y) in zip(st[1:], c[1:])
            if 9 <= w <= 18 and 9 <= h <= 18 and 65 < are < 228
        ]
    )


def redness(f):
    b, g, r = cv.split(f.astype(np.float32))
    return np.clip((r - cv.max(b, g)) / (r + 30.0), 0, 1)


def arrow():
    f = cv.imread(str(local.REFS / "griffin" / "villa" / "arrow.png"))
    if f is None or f.shape != (21, 29, 3):
        raise ValueError("Expected a 29 × 21 colour crop in arrow.png")
    red = redness(f)
    if red.max() < 0.4 or red.std() < 0.06:
        raise ValueError("Check the red arrow in arrow.png")
    return red


PIL = arrow()
H, B = PIL.shape


def pile(f):
    z = f[:540]
    if z.shape[0] < H or z.shape[1] < B:
        return []
    d = redness(z)
    d[z[:, :, 2] < 50] = 0
    score = cv.matchTemplate(d, PIL, cv.TM_CCOEFF_NORMED)
    s = cv.boxFilter(d, -1, (15, 9), normalize=False)
    score[
        s[
            H // 2 : H // 2 + score.shape[0],
            B // 2 : B // 2 + score.shape[1],
        ]
        < 7
    ] = 0
    y, x = np.where((score > 0.68) & (score == cv.dilate(score, np.ones((13, 13), np.uint8))))
    return [
        (round(i + B / 2 - 0.5), round(j + H / 2 - 0.5), round(float(score[j, i]), 2)) for i, j in zip(x, y)
    ]
