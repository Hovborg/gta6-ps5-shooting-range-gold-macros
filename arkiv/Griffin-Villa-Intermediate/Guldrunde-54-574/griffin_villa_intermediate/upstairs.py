"""Match the stair, window and crate targets at several distances."""

import cv2 as cv

from . import verden as v
from .courtyard import flyt
from .gl import now
from .vision import kort, pile, crop, oversigt

hoved = crop("t10", 65, 57)
vind = crop("t11", 47, 65)
vind3 = crop("t11-alt", 63, 77)
kasse12 = crop("t12", 49, 52)


def ti(s, hoved):
    if "l2" not in s.nede:
        s.ned("l2")
        s.billede(now() + 0.73)
    else:
        s.billede()
    for i in range(7):
        f = s.f
        k = cv.cvtColor(f[:480, 415:860], cv.COLOR_BGR2GRAY)
        _, score, _, (x, y) = cv.minMaxLoc(cv.matchTemplate(k, hoved, cv.TM_CCOEFF_NORMED))
        dx = x + 415 + 32 - 640
        dy = y + 28 - 360
        s.log("obs", 10, score, dx, dy)
        if len(kort(f)) != 1:
            return
        if score < 0.62:
            if i >= 5:
                return
            s.billede(now() + 0.11)
            continue
        if abs(dx) < 7 and abs(dy) < 7 and score > 0.72:
            s.mark("sigte10", f)
            s.log("bekraeft", 10, dx, dy, score)
            s.tryk("r2", 0.085)
            s.billede(now() + 0.30)
            s.mark("traef10", s.f)
            return not kort(s.f)
        flyt(s, 0 if abs(dy) > 125 else dx, dy, True, 1.32 if abs(dy) > 36 else 1.16)


def skive10(s):
    if "l2" not in s.nede:
        s.ned("l2")
        s.billede(now() + 0.7)
    if len(kort(s.f)) != 1:
        return
    g = cv.cvtColor(s.f[:530, 240:1060], cv.COLOR_BGR2GRAY)

    def fund(k):
        a = cv.resize(hoved, None, fx=k, fy=k)
        _, sc, _, (x, y) = cv.minMaxLoc(cv.matchTemplate(g, a, cv.TM_CCOEFF_NORMED))
        return sc, k, x + 240 + a.shape[1] // 2, y + a.shape[0] // 2

    sc, k, x, y = max(fund(k) for k in (0.78, 0.87, 0.94, 1.0, 1.09, 1.18, 1.28, 1.36, 1.46, 1.6))
    s.log("skala10", sc, k, x, y)
    if sc < 0.72 or not 465 < x < 816:
        return
    scaled = (
        cv.resize(hoved, None, fx=k, fy=k)[
            round(28 * k) - 28 : round(28 * k) + 29, round(32 * k) - 32 : round(32 * k) + 33
        ]
        if k >= 1
        else hoved
    )
    if k < 1:
        return
    s.ti_fundet = True
    return ti(s, scaled)


def hovedfelt(f, n, fast=None):
    g = cv.cvtColor(f[:595], cv.COLOR_BGR2GRAY)
    ps = [p for p in pile(f) if p[2] > 0.81 and 145 < p[0] < 1170 and 24 < p[1] < 480]
    res = []
    for x, y, q in ps:
        for i, k, a, dx, dy in (fast,) if fast else bank:
            if (n == 12) != (i == 3):
                continue
            x0, y0 = x + round(k * dx), y + round(k * dy)
            h, w = a.shape
            x1, y1 = x0 - w // 2 - 13, y0 - h // 2 - 16
            z = g[y1 : y1 + h + 32, x1 : x1 + w + 26]
            if z.shape != (h + 32, w + 26):
                continue
            _, sc, _, (u, v1) = cv.minMaxLoc(cv.matchTemplate(z, a, cv.TM_CCOEFF_NORMED))
            if abs(u - 13) > 9 or abs(v1 - 16) > 13:
                continue
            res.append((sc, x0 + u - 13 - 640, y0 + v1 - 16 - 360, (i, k, a, dx, dy)))
    return max(res, key=lambda z: z[0]) if res else None


def forslag():
    for i, (ref0, dx, dy) in enumerate(
        [(vind, 10, 93), (hoved, 0, 72), (vind3, 14, 113), (kasse12, 0, 47)]
    ):
        for k in (0.57, 0.62, 0.68, 0.74, 0.8, 0.86, 0.92, 1.0, 1.08, 1.17, 1.28, 1.4, 1.54):
            yield i, k, cv.resize(ref0, None, fx=k, fy=k), dx, dy


bank = tuple(forslag())


def sidste(s, n):
    fast = None
    for j in range(7):
        f = s.f
        if len(kort(f)) != 13 - n:
            return False
        hit = hovedfelt(f, n, fast)
        if fast and (not hit or hit[0] < 0.77):
            hit = hovedfelt(f, n)
        for vent in (0.095, 0.11, 0.13, 0.14, 0.15):
            if hit and hit[0] > 0.73:
                break
            f = s.billede(now() + vent)
            if len(kort(f)) != 13 - n:
                continue
            hit = hovedfelt(f, n)
        if len(kort(f)) != 13 - n:
            return False
        if not hit:
            return False
        sc, x, y, fast = hit
        s.log("topmaal", n, sc, x, y, *fast[:2])
        if sc < 0.61:
            return False
        if abs(x) <= 5 and abs(y) <= 5 and sc > 0.73:
            s.mark("sigte" + str(n), f)
            s.log("bekraeft", n, x, y, sc)
            s.tryk("r2", 0.085)
            f = oversigt(s, "traef" + str(n), 0.29)
            if n == 12:
                # Beskyt resultatet, også hvis kort og HUD forsvinder forskudt.
                s.log("afventer_resultat", len(kort(f)))
                return True
            return len(kort(f)) == 12 - n
        if abs(x) + abs(y) < 4:
            return False
        flyt(s, x, y, True, 1.56 if abs(x) + abs(y) > 50 else 1.12)
    return False


def parret(s):
    if "l2" not in s.nede:
        s.ned("l2")
        oversigt(s, "vindue", 0.74)
    if len(kort(s.f)) != 2:
        return False
    # Vinduesmålet er nærmest. Ved høj kameravinkel ses kun åbningen.
    if not hovedfelt(s.f, 11):
        h = v.kompas(s.f)
        if h is None or abs(h + 140) > 10:
            return False
        flyt(s, 0, 168, False)
        oversigt(s, "ned", 0.02)
    if not sidste(s, 11):
        return False
    # Vinduet er bekræftet. Mål nr. 12 til venstre på kortet før drejning.
    rest = kort(s.f)
    if len(rest) != 1 or not -104 < rest[0][0] < -32 or not 40 < rest[0][1] < 104:
        return False
    flyt(s, -645, -12, False)
    oversigt(s, "kasse", 0.015)
    return sidste(s, 12)
