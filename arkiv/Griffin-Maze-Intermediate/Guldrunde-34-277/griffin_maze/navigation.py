"""Follow minimap waypoints and expose the estimated position at the turn for home."""
import math

import numpy as np

from .gl import P, now
from .kompasloeb import Drejer as Turn, LAG
from .vej import GLID, Plads, find, fremme, retn
from .verden import kompas, rem


class Drejer(Turn):
    def faerdig(self, taet=3.5):
        return self.ro >= 1 and abs(self.rest) < 2. and self.undervejs < taet + .5 and abs(rem(self.maal - self.m[1])) < taet


def drej_til(s, retning, haev=0., tid=1.4, taet=3.5, hvert=None, **kw):
    """Drej, til kompasset viser retningen (taet grader). -> sidste aflaesning"""
    q = Drejer(retning, haev, **kw)
    t0 = now()
    while True:
        f = s.billede() if q.m is None or (s.kam.sidst and s.kam.sidst[1] != s.n) else None
        if f is not None:
            k = kompas(f)
            if k is not None:
                q.se(s.t, k)
        if q.m is not None:
            break
        if now() > t0 + .6:
            raise RuntimeError("No compass before the turn")
    t0 = max(now(), t0) + .001
    k = 0
    while k * P < tid:
        s.til(t0 + k * P)
        if s.kam.sidst and s.kam.sidst[1] != s.n:
            b = kompas(s.billede())
            if b is not None:
                q.se(s.t, b)
        if now() - q.m[0] > .8:
            raise RuntimeError("Lost compass during turn")
        if q.faerdig(taet):
            break
        s.stick("right", *q.naeste(t0 + k * P))
        if hvert:
            hvert(k * P)
        k += 1
    s.stick("right", 0, 0)
    s.log("drejet", round(retning, 1), "maalt", round(q.m[1], 1), "rest", round(q.rest, 1), "takter", k, "g", round(q.g, 2))
    return q.m[1]


def gaa(s, ramme, sti, kamera, knapper=(), tid=4., start=None, L=38., stop=True, sigt=None, top=160., kam=None, naar=None):
    """Loeb ad stien.  kamera: [(rest, retning, haev)], gaelder naar der er hoejst saa langt igen.
    knapper: [(tid, navn, varighed)]. sigt: tryk L2, naar der er hoejst saa langt igen (efter glid).
    naar(f, rest): afbryd, hvis sand. -> Plads
    """
    q = Drejer(kamera[0][1], kamera[0][2] if len(kamera[0]) > 2 else 0., **(kam or {}))
    pl = None
    t0 = now()
    ev = sorted([(t, "+", k) for t, k, d in knapper] + [(t + d, "-", k) for t, k, d in knapper if d])
    spor = []

    def se(f):
        nonlocal pl
        h = kompas(f)
        if h is None:
            return
        q.se(s.t, h)
        # Prikker fra den forrige post kan staa lidt endnu. Derfor skal pladsen passe med den ventede
        z = find(ramme, f, h, pl.ved(s.t - LAG) if pl else None if start is None else np.array(start, float))
        if z is None:
            return
        if pl is None:
            pl = Plads(z[0], top=top)
            pl.set = 1
        else:
            e = pl.se(s.t, z[0])
            if not spor or s.t - spor[-1][0] > .12:
                spor.append((s.t, [round(float(v)) for v in z[0]], z[1], round(h), [round(float(v)) for v in e]))

    while q.m is None or (pl is None and start is None):
        se(s.billede())
        if now() > t0 + .5:
            break
    if pl is None:
        if start is None:
            raise RuntimeError("No route marker")
        pl = Plads(start, top=top)
    if q.m is None:
        raise RuntimeError("No compass at departure")
    s.plads = pl                # til naar(), som kan bruge figurens forventede plads
    # Stien begynder, hvor hun staar. Saa er et punkt ogsaa naaet, naar hun er loebet forbi det
    sti = [pl.p.copy(), *sti]
    t0 = now() + .001
    k, i = 0, 1
    rest = 999.
    s.log("gaa", [round(float(v)) for v in pl.p], "sti", [[round(float(v)) for v in p] for p in sti])
    sluppet = None
    while k * P < tid:
        t = t0 + k * P
        while ev and ev[0][0] < k * P + P * .5:
            e = ev.pop(0)
            s.til(t0 + e[0])
            (s.ned if e[1] == "+" else s.op)(e[2])
        s.til(t)
        if s.kam.sidst and s.kam.sidst[1] != s.n:
            f = s.billede()
            se(f)
            if naar and naar(f, rest):
                s.log("gaa", "naaet")
                break
        if now() - q.m[0] > .8:
            raise RuntimeError("Lost compass")
        pkt, i, rest = fremme(sti, pl.p, i, L)
        for a in kamera:
            if rest <= a[0]:
                q.maal, q.haev = a[1], (a[2] if len(a) > 2 else 0.)
        x, y = q.naeste(t)
        s.stick("right", x, y)
        if sluppet is None and stop and rest <= pl.S * GLID + 2 and i == len(sti) - 1:
            sluppet = t
            s.stick("left", 0, 0)
            s.log("stop", [round(float(v)) for v in pl.p], "fart", round(pl.S), "rest", round(rest))
        if sigt is not None and (sluppet is not None or rest - pl.S * GLID <= sigt) and "l2" not in s.nede:
            s.ned("l2")
        if sluppet is None:
            r = retn(*(pkt - pl.p))
            tm, hm = q.m
            h = hm + q.g * (q.kam.h - q.sim(tm - LAG))
            v = math.radians(r - h)
            s.stick("left", math.sin(v), -math.cos(v))
            pl.skridt(t, r)
        else:
            pl.skridt(t, None)
            if q.ro and t - sluppet > .06:
                break
        if not stop and rest < 12 and i == len(sti) - 1:
            break
        k += 1
    if stop and sluppet is None:
        raise RuntimeError("Waypoint timed out")
    for _, _, button in ev:
        s.op(button)
    s.stick("right", 0, 0)
    if stop:
        s.stick("left", 0, 0)
    s.log("gaaet", round(now() - t0, 3), "plads", [round(float(v)) for v in pl.p], "fart", round(pl.S), "kurs", round(q.m[1], 1),
          "spor", [[round(a[0] - t0, 2), *a[1:]] for a in spor])
    return pl
