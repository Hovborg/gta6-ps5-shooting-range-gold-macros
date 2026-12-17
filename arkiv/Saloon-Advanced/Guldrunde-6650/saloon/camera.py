"""Turn towards the Saloon facade using the N marker on the minimap."""
import math

import numpy as np

from .gl import P, now
from .sigte import _M, _loft_k

FACADE = 122.95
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

    def faerdig(self, taet=3.5):
        return self.ro >= 1 and abs(self.rest) < 2. and self.undervejs < taet + .5 and abs(rem(self.maal - self.m[1])) < taet


def drej_til(s, retning, haev=0., tid=1.4, taet=3.5, hvert=None, **kw):
    """Drej, til kompasset viser retningen (taet grader). -> sidste aflaesning"""
    q = Drejer(retning, haev, **kw)
    t0 = now()
    n = -1
    while True:
        f = s.billede() if q.m is None or (s.kam.sidst and s.kam.sidst[1] != s.n) else None
        if f is not None:
            k = s.refs.heading(f)
            if k is not None:
                q.se(s.t, k)
        if q.m is not None:
            break
        if now() > t0 + .6:
            s.log("drej", "intet kompas")
            return None
    t0 = max(now(), t0) + .001
    k = 0
    while k * P < tid:
        s.til(t0 + k * P)
        if s.kam.sidst and s.kam.sidst[1] != s.n:
            b = s.refs.heading(s.billede())
            if b is not None:
                q.se(s.t, b)
        if q.faerdig(taet):
            break
        s.stick("right", *q.naeste(t0 + k * P))
        if hvert:
            hvert(k * P)
        k += 1
    s.stick("right", 0, 0)
    s.log("drejet", round(retning, 1), "maalt", round(q.m[1], 1), "rest", round(q.rest, 1), "takter", k, "g", round(q.g, 2))
    return q.m[1]
