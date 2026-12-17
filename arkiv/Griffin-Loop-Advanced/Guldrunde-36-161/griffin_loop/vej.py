"""Loeb ad punkter paa minikortet.

Pladsen maales i kortenheder (oest, nord) i en ramme for hvert ben. Rammen har enten den lyseroede prik (naeste post) i
(0, 0) eller postens roede prikker paa kendte pladser. Venstre stik regnes om til kompasretninger hver takt, og figuren
styrer mod et punkt lidt fremme paa stien. Billedet er 0,19 s gammelt, saa pladsen fremskrives med figurens fart.

Benene 02-03 og 03-04 har almindeligt loeb ca. 110 enheder/s, med L3 150-170. Efter slip glider figuren
ca. fart * 0,16 s videre.
"""
import math

import numpy as np

from .gl import P, now
from .kompasloeb import Drejer, LAG
from .verden import kompas, maerke, rem, roede

GLID = .16


def enhed(g):
    return math.sin(math.radians(g)), math.cos(math.radians(g))


def retn(dx, dy):
    return math.degrees(math.atan2(dx, dy))


class Plads:
    """Filter for figurens plads. Tiden er afsendelsestid: pladsen ved t ses paa billeder hentet ved t + LAG."""

    def __init__(self, p, fart=0., retning=0., top=160.):
        self.p = np.array(p, float)
        self.S, self.r, self.top = fart, retning, top
        self.hist = []              # (tid, plads)
        self.set = 0
        self.t0 = None

    def skridt(self, t, retning):
        """Takten, der begynder til tiden t. retning: verdensretning eller None (stikket er sluppet)."""
        if not self.hist:
            self.hist.append((t, self.p.copy()))
        if retning is None:
            self.S *= math.exp(-P / GLID)
        else:
            self.t0 = t if self.t0 is None else self.t0
            if self.S < 15:
                self.r = retning
            self.r += (1 - math.exp(-P / .13)) * rem(retning - self.r)
            self.S += (1 - math.exp(-P / .55)) * (self.top - self.S) * min(1., (t - self.t0) / .4)
        self.p = self.p + self.S * P * np.array(enhed(self.r))
        self.hist.append((t + P, self.p.copy()))

    def ved(self, t):
        for (a, p), (b, q) in zip(reversed(self.hist[:-1]), reversed(self.hist[1:])):
            if a <= t:
                w = min(1., (t - a) / max(1e-6, b - a))
                return p + w * (q - p)
        return self.hist[0][1] if self.hist else self.p

    def se(self, t, z, vaegt=1.):
        """Pladsen z er aflaest paa et billede hentet til tiden t."""
        z = np.array(z, float)
        self.set += 1
        e = z - self.ved(t - LAG)
        if self.set == 1:
            a, b = 1., 0.
        else:
            n = math.hypot(*e)
            a, b = .30 * vaegt, .9 * vaegt
            if n > 25:
                a *= 25 / n
                b *= 25 / n
        u = np.array(enhed(self.r))
        self.p = self.p + a * e
        self.hist = [(q, p + a * e) for q, p in self.hist[-24:]]
        langs, tvaers = float(e @ u), float(e[0] * u[1] - e[1] * u[0])
        if b and self.S > 5:
            self.S = min(190., max(0., self.S + b * langs))
            if self.S > 40:
                self.r += max(-3., min(3., math.degrees(b * .5 * tvaers / self.S)))
        return e


def find(ramme, f, h, omtrent=None):
    """Figurens plads i rammen ud fra kortet -> (plads, hvad) eller None. ramme: dict(m=(x, y) eller None, r=[(x, y), ...])"""
    R = ramme.get("r") or []
    ser = roede(f, h) if R else []
    if ser:
        bedst = None
        for a in ser:
            for b in R:
                p = np.array(b) - np.array(a)
                d = []
                for q in ser:
                    k = min(R, key=lambda c: math.hypot(c[0] - q[0] - p[0], c[1] - q[1] - p[1]))
                    d.append((k[0] - q[0] - p[0], k[1] - q[1] - p[1]))
                fejl = [min(20., math.hypot(*v)) for v in d]
                v = sum(fejl) / len(fejl)
                if omtrent is not None:
                    v += .12 * min(80., math.hypot(*(p - omtrent)))
                if bedst is None or v < bedst[0]:
                    ok = [w for w, e in zip(d, fejl) if e < 12]
                    bedst = v, p + (np.mean(ok, 0) if ok else 0.), len(ok)
        if bedst and bedst[2] >= max(1, len(ser) - 1) and (
                bedst[2] >= 3 or omtrent is None or math.hypot(*(bedst[1] - omtrent)) < 75):
            return bedst[1], "r%d" % bedst[2]
    if ramme.get("m") is not None:
        q = maerke(f, h)
        if q:
            return np.array(ramme["m"], float) - np.array(q), "m"
    return None


def fremme(sti, p, i, L):
    """Punktet L enheder fremme ad stien fra pladsen p. i: nummer paa det naeste stipunkt. -> (punkt, i, rest)"""
    sti = [np.array(q, float) for q in sti]
    while i < len(sti) - 1:
        a = sti[i] - (sti[i - 1] if i else p)
        n = math.hypot(*a)
        forbi = n > 1 and float((p - sti[i]) @ a) / n > -6
        if math.hypot(*(p - sti[i])) < 14 or forbi:
            i += 1
        else:
            break
    rest = math.hypot(*(sti[i] - p)) + sum(math.hypot(*(b - a)) for a, b in zip(sti[i:-1], sti[i + 1:]))
    q, L2, j = p, L, i
    while True:
        d = math.hypot(*(sti[j] - q))
        if d >= L2 or j == len(sti) - 1:
            return (sti[j] if d <= L2 else q + (sti[j] - q) * L2 / d), i, rest
        L2 -= d
        q = sti[j]
        j += 1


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

    def finished(f, rest):
        if naar is None or not naar(f, rest):
            return False
        s.stick("left", 0, 0)
        s.stick("right", 0, 0)
        for _, _, button in ev:
            s.op(button)
        return True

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
        frame = s.billede()
        if finished(frame, None):
            return pl
        se(frame)
        if now() > t0 + .5:
            break
    if pl is None:
        if start is None:
            s.log("gaa", "ingen plads")
            start = sti[0]
        pl = Plads(start, top=top)
    if q.m is None:
        raise RuntimeError("No compass at departure")
    t0 = now() + .001
    k = i = 0
    rest = 999.
    s.log("gaa", [round(float(v)) for v in pl.p], "sti", [[round(float(v)) for v in p] for p in sti])
    sluppet = None
    while k * P < tid:
        t = t0 + k * P
        if naar and s.kam.sidst and s.kam.sidst[1] != s.n:
            f = s.billede()
            if finished(f, rest):
                return pl
            se(f)
        while ev and ev[0][0] < k * P + P * .5:
            e = ev.pop(0)
            s.til(t0 + e[0])
            (s.ned if e[1] == "+" else s.op)(e[2])
        s.til(t)
        if s.kam.sidst and s.kam.sidst[1] != s.n:
            f = s.billede()
            if finished(f, rest):
                return pl
            se(f)
        if t - q.m[0] > .8:
            raise RuntimeError("Lost compass during movement")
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
    for e in ev:
        s.til(t0 + e[0])
        (s.ned if e[1] == "+" else s.op)(e[2])
    s.stick("right", 0, 0)
    if stop:
        s.stick("left", 0, 0)
    s.log("gaaet", round(now() - t0, 3), "plads", [round(float(v)) for v in pl.p], "fart", round(pl.S), "kurs", round(q.m[1], 1),
          "spor", [[round(a[0] - t0, 2), *a[1:]] for a in spor])
    return pl
