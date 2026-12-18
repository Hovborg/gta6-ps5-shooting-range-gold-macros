"""Assign overlapping arrows to targets on the seven Master stations."""

import math

import numpy as np
from scipy.optimize import linear_sum_assignment

from . import pletter, skivefind
from .kortpost import KB, kurs_af, paa_kortet, skaerm
from .midtpost import MidtPost, PK
from .sigte import SKUD
from .verden import kompas, rem


class MasterPost(MidtPost):
    def se(self, f, t):
        g = self.g
        hk = kompas(f)
        if hk is None:
            return False
        n = self.prikker(f, t, hk)
        if self.h is not None and abs(rem(self.h - hk)) < 14:
            hk = self.h         # The map lags behind a fast turn.
        for m in self.m:
            m.uset = 0 if m.prik >= t - .001 or not n or not paa_kortet(m.r, hk) else m.uset + 1
            if m.staar and m.uset >= 3 and m.skudt is None:
                m.staar = False
                self.s.log("off_map", self.navn, m.nr)
            if m.staar and m.prik < t - .001 and m.skudt and t > m.skudt + SKUD + .09:
                m.staar = False
                self.s.log("hit", self.navn, m.nr, round(t - m.skudt, 3))
            elif not m.staar and m.prik >= t - .001 and t > (m.skudt or 0) + .45:
                m.staar = True
            if m.staar and m.skudt and m.prik >= t - .001 and t > m.skudt + SKUD + .16:
                self.s.log("still_visible", m.nr, round(t - m.skudt, 3))
                m.skudt = None
        rx, ry = g.rekyl(t)
        self.pile = []
        S = [m for m in self.m if m.staar and not m.skudt]
        if not S:
            self.h = hk
            return True
        XY = [skaerm(m.r, hk) for m in S]
        pile = pletter.pile(f)
        anker, c = {}, 0.
        if pile:
            # Allow a common offset for compass rounding.
            D = np.array([o[0] - 640 - rx for o in pile])[:, None] - np.array([q[0] for q in XY])[None]
            # Separate targets in the same direction by the last arrow height.
            V = np.zeros(D.shape)
            for j, m in enumerate(S):
                if m.vp is not None:
                    V[:, j] = [min(45., .5 * abs(o[1] - 360 - ry - (m.vp - self.v) / m.k)) for o in pile]
            bedst = None
            for d in {round(float(v), 1) for v in D.ravel() if abs(v) < 75} | {0.}:
                E = np.minimum(np.abs(D - d), 90.)
                i, j = linear_sum_assignment(E + V)
                v = float((E + V)[i, j].sum()) + .35 * abs(d) * len(i) ** .5
                if bedst is None or v < bedst[0]:
                    bedst = v, {int(b): pile[int(a)] for a, b in zip(i, j) if E[a, b] < 42}, d
            _, anker, c = bedst
            # At 01 and 07 the nearer of two aligned targets has the higher arrow.
            for a in anker:
                for b in anker:
                    if (a < b and S[a].vp is None and S[b].vp is None and abs(XY[a][0] - XY[b][0]) < 45
                            and abs(XY[a][1] - XY[b][1]) > 15
                            and (XY[a][1] > XY[b][1]) == ((anker[a][1] > anker[b][1]) != (self.navn in ("01", "07")))):
                        anker[a], anker[b] = anker[b], anker[a]
        kryds = t < g.skudtid + .56
        raekke = sorted(range(len(S)), key=lambda i: (S[i] is not self.nu, abs(XY[i][0])))
        fund, maalt = [], 0
        for i in raekke:
            m, (X, Y) = S[i], XY[i]
            if abs(X) > 600 or Y < 15:
                continue
            s = self.hk / (Y + KB) * m.sforhold
            o = anker.get(i)
            if o:
                ax, ay = o[0] - 640 - rx, o[1] - 360 - ry
                r = None
                if maalt < 4 and abs(ax) < 430:
                    maalt += 1
                    y = o[1] + PK * s
                    r = skivefind.find(f, o[0], s, y - .14 * s - 3, y + .14 * s + 3, 5, kryds, .07, pile=pile, enkelt=.07)
                ny = {}
                for a, w in (("k", PK * s), ("h", (PK - 1) * s)):
                    z = r and r[a]
                    u = m.off.get(a)
                    if z:
                        dx, dy = z[0] - o[0], z[1] - o[1]
                        e = max(abs(z[0] - 640), abs(z[1] - 360))
                        v = .35 if e < (20 if kryds else 10) else 1. if e < 160 else .5
                        if u is None or u[2] < .5 and v == 1. or math.hypot(dx - u[0], dy - u[1]) > 8:
                            u = dx, dy, v
                        else:
                            q = v / (v + u[2])
                            u = u[0] + q * (dx - u[0]), u[1] + q * (dy - u[1]), min(1.5, u[2] + v)
                        m.off[a] = u
                    ny[a] = (u[0], u[1], u[2]) if u else (0., w, 0.)
                fund.append((m, (ax, ay), ny, None, 0.))
            elif Y < 215 and maalt < 5:
                maalt += 1
                y0, y1 = 20., 540.
                if m.vh is not None:
                    y = 360 + ry + (m.vh - self.v) / m.k + (s if m.valg == "h" else 0.)
                    y0, y1 = y - 45, y + 45
                for y0, y1 in ((y0, y1), (20., 540.)):
                    r = skivefind.find(f, 640 + rx + X + c, s, y0, y1, self.vindue, kryds, pile=pile)
                    if r or m is not self.nu or y0 == 20.:
                        break
                if r:
                    z = r["k"] or r["h"]
                    fund.append((m, None, {a: (r[a][0] - 640 - rx, r[a][1] - 360 - ry, 1.) for a in "kh" if r[a]}, r, z[0] - 640 - rx - X))
        # Keep one assignment per target, favouring the common offset.
        fri = [q for q in fund if q[3]]
        if len(fri) > 1:
            d = float(np.median([q[4] for q in fri]))
            fri.sort(key=lambda q: abs(q[4] - d) - 40 * q[3]["v"])
            ok = []
            for q in fri:
                a = (q[3]["k"] or q[3]["h"])[:2]
                if all(math.dist(a, (p[3]["k"] or p[3]["h"])[:2]) > 14 for p in ok):
                    ok.append(q)
            fund = [q for q in fund if not q[3]] + ok
        H = []
        for m, pil, off, r, _ in fund:
            hk_s = self.hk / (skaerm(m.r, hk)[1] + KB)
            if r and r["k"] and r["h"]:
                m.sforhold = min(1.4, max(.7, r["s"] / hk_s))
            p = pil or (0., 0.)
            if m.valg not in off or m is not self.nu:
                m.valg = min(off, key=lambda a: math.hypot((p[0] + off[a][0]) * .3, 2.5 * (p[1] + off[a][1])))
            z = off[m.valg]
            if pil:
                m.pil, m.mid, m.kval = pil, z[:2], z[2]
                m.vp = self.v + pil[1] * m.k
            else:
                m.pil, m.mid, m.kval = z[:2], (0., 0.), 1.
            m.mv = 1. if m.kval else 0.
            m.set, m.tabt = t, 0
            if m.kval:
                m.midset = t
            m.h = kurs_af(m.r, m.pil[0], hk)
            m.vh = self.v + (m.pil[1] + m.mid[1]) * m.k
            H.append((m, 1 / (1 + abs(m.pil[0]) / 150)))
            self.pile.append(m.pil)
        if H:
            self.h = sum(m.h * w for m, w in H) / sum(w for _, w in H)
            for m, _ in H:
                m.dh = m.h - self.h
            if abs(rem(self.h - hk)) > 6:
                self.s.log("heading_difference", round(self.h, 1), round(hk, 1))
        else:
            self.h = hk
        return True
