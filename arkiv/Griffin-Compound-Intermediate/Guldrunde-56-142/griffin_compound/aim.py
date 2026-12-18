"""Match the arrows to minimap dots and use the measured offset for each target."""

import copy
import math
from functools import lru_cache

import cv2 as cv
import numpy as np
from scipy.optimize import linear_sum_assignment

from . import kortpost, midtpost, pletter
from . import spil as m
from .advanced_screens import focus_level
from .compound_screens import frame
from .gl import now


def gray(image):
    return cv.cvtColor(image, cv.COLOR_BGR2GRAY)


def template(name):
    return gray(frame(name))


def syn(f):
    return [(round(x, 1), round(y, 1), round(v, 2)) for x, y, v in pletter.pile(f)]


def prikker(f):
    h = m.kompas(f)
    if h is None:
        return []
    return sorted(
        [
            (round(kortpost.skaerm(p, h)[0]), round(kortpost.skaerm(p, h)[1]), round(math.hypot(*p)))
            for p in m.roede(f)
        ]
    )


Z = template("targets.png")
T = [(Z[73:144, 521:585], 32.0, 24.0, 153.0), (Z[149:232, 807:882], 37.0, 33.0, 136.0)]


@lru_cache(maxsize=256)
def skabelon(i, d):
    t, x, y, k = T[i]
    scale = k / (d + 42)
    a = cv.resize(t, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA if scale < 1 else cv.INTER_LINEAR)
    return a, x * scale, y * scale


def find(f):
    z = gray(f)
    h = m.kompas(f)
    if h is None:
        return []
    A = syn(f)
    out = []
    for X, D, R in prikker(f):
        if D < 20 or abs(X) > 550:
            continue
        X += 640
        pil = min(A, key=lambda p: abs(p[0] - X), default=None)
        if pil and abs(pil[0] - X) > max(120.0, 9500 / (D + 40)):
            pil = None
        midt = X if not pil else pil[0]
        u = round(min(156, 58 + 5700 / (D + 42))) if not pil else 50
        y = round(pil[1] + 12600 / (D + 42)) if pil else 320
        v = 80 if pil else 306
        x1, x2 = max(0, round(midt - u)), min(1280, round(midt + u))
        y1, y2 = max(0, y - v), min(700, y + v)
        g = z[y1:y2, x1:x2]
        best = None
        for i in [0, 1]:
            for a in [0.87, 1.0, 1.14, 1.30, 0.74]:
                d = max(44, round(((D + 42) * a - 42) / 5) * 5)
                tmpl, ox, oy = skabelon(i, d)
                if any(k > j for k, j in zip(tmpl.shape, g.shape)):
                    continue
                _, c, _, (x0, y0) = cv.minMaxLoc(cv.matchTemplate(g, tmpl, cv.TM_CCOEFF_NORMED))
                x0 += x1 + ox
                y0 += y1 + oy
                if pil and (abs(x0 - pil[0]) > 20 or y0 < pil[1] + 10):
                    continue
                val = c - 0.001 * abs(midt - x0)
                if best is None or val > best[0]:
                    best = (val, round(x0, 1), round(y0, 1), d, round(c, 3), i, R)
        if (
            best
            and best[4] > 0.58
            and not any(abs(o[0] - best[1]) < 10 and abs(o[1] - best[2]) < 10 for o in out)
        ):
            out.append(best[1:])
        elif pil and not any(abs(o[0] - pil[0]) < 25 for o in out):
            out.append((float(pil[0] + 1450 / (D + 42)), float(pil[1] + 15100 / (D + 42)), D, 0.52, 1, R))
    return out


# x er fra pil til rød midte. Dy skaleres med skivens afstand.
PUNKTER = {
    "01": [(1, 65, 110), (11, 93, 95)],
    "02": [(5, 47, 251), (1, 32, 250), (1, 32, 243)],
    "03": [(6, 51, 222), (5, 42, 270), (-1, 32, 283)],
    "04": [(-1, 46, 220), (7, 67, 189)],
    "05": [(7, 65, 105), (-1, 50, 105)],
    "06": [(-1, 50, 114), (6, 62, 116), (-1, 47, 135)],
    "07": [(2, 86, 82)],
    "07b": [(10, 107, 91)],
    "09": [(4, 78, 145)],
    "10": [(-1, 59, 157), (8, 86, 110)],
}
ORDEN = {
    "01": [1, 0],
    "02": [2, 1, 0],
    "03": [0, 1, 2],
    "04": [1, 0],
    "05": [0, 1],
    "06": [0, 1, 2],
    "10": [1, 0],
}
# Riflen har kortere rekyl og interval end pistolen.
rif = copy.copy(m.PISTOL)
rif.interval = 0.235
rif.rekyl = [(0.215, 0, 0), (0.28, 0, 12), (0.325, 0, 6), (0.398, 0, 0), (0.46, 0, 0)]
rif.ro = 0.315

trappe = template("stairs.png")[286:363, 300:383]
if min(trappe.std(), *(p[0].std() for p in T)) < 4:
    raise ValueError("Check both target crops and the stairs crop")
trapper = [(cv.resize(trappe, None, fx=k, fy=k), k) for k in (1.0, 0.92, 1.1, 0.83, 1.21, 0.75, 1.32)]


def trappefelt(f, X):
    z = gray(f)
    x1 = max(0, round(X - 213))
    x2 = min(1280, round(X + 213))
    if x2 - x1 < 120:
        return None
    best = (-1, None)
    for tpl, k in trapper:
        _, c, _, (x, y) = cv.minMaxLoc(cv.matchTemplate(z[22:640, x1:x2], tpl, cv.TM_CCOEFF_NORMED))
        if c > best[0]:
            best = c, (x + x1 + 42 * k, y + 22 + 18 * k, True)
        if c > 0.86:
            break
    return best[1] if best[0] > 0.64 else None


class CompoundPost(midtpost.MidtPost):
    def se(self, f, t):
        h = m.kompas(f)
        self.pile = []
        if h is None:
            return False
        self.prikker(f, t, h)
        self.h = h
        S = [a for a in self.m if a.staar and (a.skudt is None or a.prik == t)]
        if not S:
            return True
        X = [kortpost.skaerm(a.r, h)[0] + 640 for a in S]
        rx, ry = self.g.rekyl(t)
        A = sorted((float(x), float(y), False) for x, y, z in syn(f) if 40 < x < 1240 and y < 565)
        if self.navn == "08":
            G = []
            while A:
                x, y, _ = A.pop(0)
                if A and A[0][0] - x < 68:
                    u, v, _ = A.pop(0)
                    x, y = (x + u) / 2, (y + v) / 2
                G.append((x, y + 53, True))
            A = G
        elif len(A) < len(S):
            for x, y, d, c, i, R in find(f):
                if c > 0.61 and all(abs(x - u) > 32 for u, v, w in A):
                    A.append((x, y, True))
            A.sort()
        if self.navn == "04" and S[0].nr == 0:
            b = trappefelt(f, X[0])
            if b is not None:
                A = [b] + [a for a in A if a[0] > b[0] + 150]
        if not A and self.navn == "09" and X and abs(X[0] - 640) < 100 and 135 < h < 175:
            # Smal skive set skråt efter L2. Mål overkant og bredde af den mørke silhuet.
            gr = gray(f)
            black = (gr[28:500, 603:685] < 60).sum(axis=1)
            rows = np.flatnonzero(black > 12)
            if len(rows) > 60:
                k = rows[0] + 28
                if k < 280 and black[k - 28 : k + 44].mean() > 13:
                    A = [(645.0, float(k + 28), True)]
        if not A:
            return False
        D = np.abs(np.array([a[0] for a in A])[:, None] - np.array(X)[None])
        if len(A) == len(self.m) and len(A) > 1:
            I = [a.nr for a in S]
            J = list(range(len(S)))
        else:
            I, J = linear_sum_assignment(D)
        for i, j in zip(I, J):
            if D[i, j] > max(145, 215 if self.navn in ("04", "05", "06", "08", "07", "07b", "09") else 0):
                continue
            a = S[j]
            x, y, direkte = A[i]
            if direkte:
                dx, dy = 0.0, 0.0
            else:
                dx, dy, af = PUNKTER[self.navn][a.nr]
                sk = max(0.82, min(1.19, (af + 42) / (a.Y + 42)))
                dx, dy = dx * sk, dy * sk
            a.pil = (x - 640 - rx, y - 360 - ry)
            a.mid = (dx, dy)
            a.valg = "h"
            a.kval = 1.0
            a.set = a.midset = t
            a.h = kortpost.kurs_af(a.r, a.pil[0], h)
            a.dh = a.h - h
            a.vh = self.v + (a.pil[1] + dy) * a.k
            self.pile.append(a.pil)
        return bool(self.pile)

    def flyt(self, ex, ey, q=1.0):
        if math.hypot(ex, ey) < 4:
            return 0
        if self.navn == "03" and abs(ey) < 25 and abs(ex) < 35:
            q *= 0.93
        if self.navn == "04" and abs(ex) > 210:
            q *= 0.93
        if getattr(self.s, "fok", None) and now() < self.fokslut:
            q *= 1.34
        return super().flyt(ex, ey, q)

    def en(self, a):
        if not m.active(self.s.f):
            raise RuntimeError("Spillets tællere mangler")
        if a.skud >= 2:
            raise RuntimeError("Skive kræver anden vinkel " + self.navn)
        if a.tur >= 2 and not self.pile:
            raise RuntimeError("Mangler mål " + self.navn)
        return super().en(a)


def final_pair(p, timeout):
    # At the last pair the minimap switches to the exit. A late dot can
    # survive both hits. Require two distinct shots and check the new
    # objective after releasing aim instead of firing at the stale dot.
    deadline = now() + timeout
    while now() < deadline:
        target = p.naeste()
        if target is None:
            break
        if not p.en(target) and target.staar:
            target.tur += 1
    if len(p.m) != 2 or not all(t.skud for t in p.m):
        raise RuntimeError("Missing a shot at the last pair")
    return 2


def hurtig(s, n, antal, gun="p", fokus=False, vent=0.45):
    v = {"p": m.PISTOL, "r": rif, "h": m.HAGL}[gun]
    s.ned("l2")
    s.sov(max(0.06, vent - 0.12))
    f = s.billede()
    if not m.active(f):
        f = s.vent(m.active, 0.34)
        if f is None:
            raise RuntimeError("HUD " + n)
    if n in ("07", "07b", "09"):
        f = s.billede(now() + 0.11)
    T = []
    if n not in ("07", "07b"):
        try:
            T = m.kort_skiver(s, antal, 0.31)
        except RuntimeError as error:
            if str(error) != "Unstable target markers at 03":
                raise
            # Compound also uses a single marker read after the three-frame check.
    if len(T) != antal:
        f = s.billede()
        h = m.kompas(f)
        if h is None:
            raise RuntimeError("Kompas " + n)
        T = sorted(m.roede(f), key=lambda p: kortpost.skaerm(p, h)[0])
        if n in ("07", "07b", "09") and T:
            T = [min(T, key=lambda p: abs(kortpost.skaerm(p, h)[0]))]
        if len(T) != antal and antal == 1 and T:
            T = [min(T, key=lambda p: abs(kortpost.skaerm(p, h)[0]))]
        if len(T) != antal:
            raise RuntimeError("Mål " + n)
    f = s.f
    bar = focus_level(f)
    fokus = fokus and (bar is None or bar > 0.25)
    if fokus:
        m.fokus(s, True)
    p = s.p = CompoundPost(
        s,
        v,
        n,
        [(x, y, "h") for x, y in T],
        ORDEN[n] if n in ORDEN and len(ORDEN[n]) == antal else list(range(antal)),
        p=(0, 0),
        hk=11100.0,
        taet=0.60 if gun != "h" else (0.52 if n == "08" else 0.84),
    )
    p.fokslut = now() + max(0.0, (bar if bar is not None else 0.75) * 5.35 - 0.13)
    p.g.tidligst = now() + 0.04
    if fokus:
        s.sov(0.20)
    if n == "03":
        s.sov(0.195)
    p.billede()
    if not p.pile:
        p.billede(0.0)
        if not p.pile:
            raise RuntimeError("Ingen skiver " + n)
    if n in ("01", "05", "10") and all(a.set == p.sidst for a in p.m):
        p.orden = sorted(range(antal), key=lambda i: math.hypot(*p.fejl(p.m[i])))
    if n == "06" and len(p.m) > 1 and p.m[0].set != p.sidst:
        p.orden = [2, 1, 0]
    elif n == "02" and len(p.m) == 3 and p.m[2].set != p.sidst:
        p.orden = [1, 2, 0]
    timeout = antal * 1.65 + 1.15
    s.resultat[n] = final_pair(p, timeout) if n == "10" else p.koer(timeout)
    s.til(max(now(), p.g.skudtid + 0.32))
    if fokus:
        if now() < p.fokslut:
            m.fokus(s, False)
        s.fok = None
    s.op("l2")
    return s.billede()
