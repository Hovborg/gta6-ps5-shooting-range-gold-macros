"""Coarse and full-resolution matches on the player's own target crops."""

from functools import lru_cache

import cv2 as cv
import numpy as np

from .compound_screens import reference

# Order matters. At long range use the first thirteen only.
CROPS = (
    ("baand", 91, 85), ("ring", 91, 85), ("r1", 45, 45), ("r2", 67, 67),
    ("b1", 47, 47), ("b2", 69, 69), ("r3", 45, 45), ("r4", 63, 63),
    ("r5", 45, 45), ("r6", 45, 45), ("b3", 45, 45), ("r8", 39, 39),
    ("sol", 37, 37), ("r7", 53, 53), ("b4", 67, 67), ("b5", 63, 63),
)


def templates():
    return [reference(name + ".png", (h, w), gray=True) for name, h, w in CROPS]


def reader(refs):
    @lru_cache(maxsize=240)
    def template(j, n):
        return cv.resize(refs[j], (2*n+1, 2*n+1), interpolation=cv.INTER_AREA)

    def find(f, x, scale, y0=10, y1=560, dx=45, kryds=False, graense=.10, roed=None, pile=(), enkelt=.20):
        if dx == 5 and scale > 69:
            dx = 9
        a, b = max(0, int(x-dx-1.04*scale)), min(1280, int(x+dx+1.04*scale))
        c, d = max(0, int(y0-2*scale)), min(720, int(y1-.12*scale))
        if dx > 10 and pile:
            c = max(c, round(min(q[1] for q in pile) - .44*scale - 32))
            d = min(d, round(max(q[1] for q in pile) + 1.55*scale + 32))
        if min(d-c, b-a) < 10:
            return None
        gray = cv.cvtColor(f[c:d, a:b], cv.COLOR_BGR2GRAY)
        if a < 646 and b > 634 and c < 366 and d > 354:
            # Remove the white reticle from the dark target before matching.
            u, v = 640-a, 360-c
            region = gray[max(0, v-12):v+13, max(0, u-12):u+13]
            if region.size:
                cv.circle(gray, (u, v), 5, int(np.median(region)), -1)
        best = None
        k = 3 if dx > 10 else 2
        small = cv.resize(gray, ((b-a)//k, (d-c)//k), interpolation=cv.INTER_AREA)
        for n in {max(9, round(scale*t)) for t in (.28, .30, .34, .38, .42)}:
            size = round((2*n+1)/k)
            if min(gray.shape) <= 2*n or min(small.shape) < size:
                continue
            for j in range(len(refs) if scale > 68 else 13):
                full = template(j, n)
                crop = cv.resize(full, (size, size), interpolation=cv.INTER_AREA)
                first = cv.matchTemplate(small, crop, cv.TM_CCOEFF_NORMED)
                _, peak, _, (px, py) = cv.minMaxLoc(first)
                if peak < (.61 if j < 6 or j == 12 else .69):
                    continue
                px, py = px*k, py*k
                left, top = max(0, px-6), max(0, py-6)
                area = gray[top:py+2*n+8, left:px+2*n+8]
                if min(area.shape) < 2*n+1:
                    continue
                scores = cv.matchTemplate(area, full, cv.TM_CCOEFF_NORMED)
                # Refine only inside this arrow's window to avoid a better-lit neighbour.
                lo = max(0, round(x-a-n-left-dx-.47*scale))
                hi = min(scores.shape[1], round(x-a-n-left+dx+.47*scale)+1)
                start = max(0, round(y0-1.23*scale-c-n-top)) if dx < 10 else 0
                end = min(scores.shape[0], round(y1-.87*scale-c-n-top)) if dx < 10 else scores.shape[0]
                if hi <= lo or end <= start:
                    continue
                _, quality, _, (xx, yy) = cv.minMaxLoc(scores[start:end, lo:hi])
                cx = xx + lo + a + n + left
                cy = yy + start + c + n + top - 6*n/85
                if dx < 10 and abs(cx-x) > dx+.15*scale and j in (6, 8, 9) and x > 590:
                    continue
                threshold = .76 if j == 12 else .83 if j >= 11 else .82 if j >= 6 else .72
                if quality < threshold or abs(cx-x) > dx+max(3., .49*scale):
                    continue
                if not y0-1.49*scale < cy < y1-.68*scale:
                    continue
                if best is None or quality > best["v"]:
                    best = dict(j=j, v=quality, h=(cx, cy, quality), k=None, s=scale)
        return best
    return find
