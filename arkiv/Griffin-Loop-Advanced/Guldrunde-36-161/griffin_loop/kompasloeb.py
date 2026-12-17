"""Loeb efter kompasset. Retninger er i verden (grader, 0 = nord, med uret), uanset hvor kameraet peger.

Kameraet drejes undervejs med en model af det frie kamera: maalvinklen vokser 3,3 grader pr. billede i anden,
hoejst ca. 10,8 grader pr. billede, og kameraet indhenter 32 % af resten pr. billede. Kompasset paa skaermen
retter modellen loebende. Venstre stik regnes om hvert spilbillede, saa loebet holder sin retning.
"""
import math

import numpy as np

from .kompas import north, angle
from .gl import P, now
from .sigte import _M, _loft_k
from .verden import kompas

LAG = .185
_LOFT = np.array(_loft_k) * .108


def rem(a):
    return (a + 180) % 360 - 180


class Kam:
    """Model af frit kamera. T = maalvinkel, h = synlig vinkel (begge relative), samme for hoejde (op positiv)."""

    def __init__(self, trin=3.3, alfa=.32, skala=1.):
        self.trin, self.alfa, self.skala = trin, alfa, skala
        self.fart = 0.
        self.T = self.h = self.Tp = self.hp = 0.

    def loft(self, m):
        return float(np.interp(m, _M, _LOFT)) * self.skala

    def skridt(self, x, y):
        m = min(1., math.hypot(x, y))
        if m < .3:
            self.fart = 0.
        else:
            self.fart = min(self.fart + self.trin * m, self.loft(m))
            self.T += self.fart * x / m
            self.Tp += -self.fart * y / m / 2.5
        self.h += self.alfa * (self.T - self.h)
        self.hp += self.alfa * (self.Tp - self.hp)

    def naeste(self, dyaw, dpitch):
        """Udslag for naeste billede, naar resten er dyaw, dpitch grader."""
        sx, sy = dyaw, -2.5 * dpitch
        S = math.hypot(sx, sy)
        if S < .5:
            return 0., 0.
        top = min(self.fart + self.trin, self.loft(1.))
        m = 1. if S >= top else float(np.interp(S, _LOFT * self.skala, _M))
        if S < top and min(self.fart + self.trin * m, self.loft(m)) < S * .8:
            m = min(1., S / self.trin)
        return m * sx / S, m * sy / S


class Loeb:
    def __init__(self, s, h0=None):
        self.s = s
        self.kam = Kam()
        self.hist = []           # (kommandotid, modelvinkel)
        self.bias = h0
        self.n = -1
        self.maalt = None

    def maal(self):
        """Brug nyeste billede, hvis det er nyt. Kompasset retter modellens nulpunkt."""
        s = self.s
        q = s.kam.sidst
        if not q or q[1] == s.n:
            return
        f = s.billede()
        n = north(f)
        if not n:
            return
        h = -angle(n)
        self.maalt = h, s.t
        tc = s.t - LAG
        sim = self.kam.h
        for t, v in reversed(self.hist):
            if t <= tc:
                sim = v
                break
        else:
            if self.hist:
                sim = self.hist[0][1]
        b = h - sim
        if self.bias is None or abs(rem(b - self.bias)) > 25:
            self.bias = b
        else:
            self.bias += .5 * rem(b - self.bias)

    def retning(self):
        return None if self.bias is None else self.bias + self.kam.h

    def koer(self, ben, kamera=(), knapper=(), slut=2., hvert=None):
        """ben: [(t, verdensretning eller None, styrke)], kamera: [(t, retning, haevning)], knapper: [(t, navn, varighed)]."""
        s = self.s
        t0 = now()
        s.log("ben", [list(b) for b in ben], [list(k) for k in kamera], [list(k) for k in knapper], slut)
        ev = sorted([(t, "+", k) for t, k, d in knapper] + [(t + d, "-", k) for t, k, d in knapper if d])
        kamera = list(kamera)
        mal = None
        k = 0
        while self.bias is None and now() < t0 + .7:
            self.maal()
            s.til(now() + .004)
        if self.bias is None:
            raise RuntimeError("Compass not found")
        t0 = max(t0, now())
        while True:
            t = k * P
            if t >= slut:
                break
            # Knapper mellem takterne
            while ev and ev[0][0] < t + P * .5:
                q = ev.pop(0)
                s.til(t0 + q[0])
                (s.ned if q[1] == "+" else s.op)(q[2])
            s.til(t0 + t)
            while kamera and kamera[0][0] <= t + 1e-6:
                q = kamera.pop(0)
                mal = None if q[1] is None else (q[1], self.kam.Tp + q[2])
            # Kamera
            if mal:
                dy = rem(mal[0] - (self.bias + self.kam.T))
                x, y = self.kam.naeste(dy, mal[1] - self.kam.Tp)
            else:
                x = y = 0.
            s.stick("right", x, y)
            h = self.retning()
            d = None
            for q in ben:
                if q[0] <= t + 1e-6:
                    d = q
            if d is None or d[1] is None:
                s.stick("left", 0, 0)
            else:
                v = math.radians(d[1] - h)
                s.stick("left", d[2] * math.sin(v), -d[2] * math.cos(v))
            self.kam.skridt(x, y)
            self.hist.append((t0 + t + P, self.kam.h))
            if hvert and hvert(t):
                break
            self.maal()
            k += 1
        for q in ev:
            s.til(t0 + q[0])
            (s.ned if q[1] == "+" else s.op)(q[2])
        s.stick("right", 0, 0)
        s.stick("left", 0, 0)
        s.log("benslut", round(now() - t0, 3), None if self.bias is None else round(self.retning(), 1),
              None if not self.maalt else round(self.maalt[0], 1))
        return t0


class Drejer:
    """Drej det frie kamera til en rigtig retning (verden.kompas) med tilbagekobling.

    Frit kamera: 2,6 grader pr. billede i anden og hoejst 8,2 grader pr. billede. I de foerste 0,6 s efter sigtet er
    sluppet er det langsommere (sigtets 0,9 og 5,7). Modellen bruges kun til det udslag, billedet ikke viser endnu, og
    dens fart skaleres efter det, kompasset viser.
    """

    def __init__(self, maal, haev=0., trin=2.6, skala=.76, g=1.):
        self.maal, self.haev = maal, haev
        self.kam = Kam(trin, .32, skala)
        self.hist = [(-1e9, 0.)]
        self.h0 = self.m = None
        self.g = g
        self.set = []
        self.rest = self.undervejs = 999.
        self.ro = 0

    def sim(self, tc):
        for t, v in reversed(self.hist):
            if t <= tc:
                return v
        return 0.

    def se(self, t, h):
        """Retningen h er aflaest paa et billede hentet til tiden t."""
        if self.h0 is None:
            self.h0 = h
        self.m = t, h
        # Faktisk fart mod modellens over de sidste 0,14 s. Ligger forskellen kun i starten, retter det sig selv.
        d = self.sim(t - LAG)
        self.set.append((t, h, d))
        gl = next((q for q in self.set if t - q[0] <= .14), None)
        if gl and abs(d - gl[2]) > 3:
            g = min(1.9, max(.35, rem(h - gl[1]) / (d - gl[2])))
            self.g += .3 * (g - self.g)

    def naeste(self, t):
        """Udslag for takten, der begynder nu (tiden t)."""
        tm, hm = self.m
        slut = hm + self.g * (self.kam.T - self.sim(tm - LAG))
        self.rest = rem(self.maal - slut)
        self.undervejs = abs(slut - hm)
        x, y = self.kam.naeste(self.rest / self.g if abs(self.rest) > 1. else 0., self.haev - self.kam.Tp)
        self.kam.skridt(x, y)
        self.hist.append((t + P, self.kam.h))
        self.ro = self.ro + 1 if x == 0. and y == 0. else 0
        return x, y
