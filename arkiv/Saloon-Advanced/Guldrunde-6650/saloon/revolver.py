"""Revolver turn rates, reload delay and feedback from the previous aiming correction."""
import math

import numpy as np

from .facade import K
from .sigte import PISTOL, Vaaben

LODRET = 2.5


def _akse(v, a, b):
    """Vinkel fra aksen, der skal sendes, for at sigtet gaar v grader fra den. Under a traekkes udslaget helt ind, over b slet ikke."""
    return v if v >= b else 0. if v < .8 else a + v * (b - a) / b


class Revolver(Vaaben):
    """Som Vaaben.plan_v uden bremse, men med revolverens egne akser."""

    def plan_v(self, ax, ay, hurtigt=1.0, felter=(), q=1.):
        sx, sy = ax, LODRET * ay
        S = math.hypot(sx, sy)
        if S < 1.2:
            return [], 0.
        v = math.degrees(math.atan2(abs(sy), abs(sx)))
        v = _akse(v, 5.5, 10.) if v < 45 else 90 - _akse(90 - v, 9.3, 21.7)
        kx, ky = math.copysign(math.cos(math.radians(v)), sx), math.copysign(math.sin(math.radians(v)), sy)
        fart, rest, ud = 0., S, []
        while rest > .8 and len(ud) < 45:
            top = min(fart + self.r(1.), self.v(1.))
            m, d = 1., top
            if rest < top:
                d = rest
                for m in np.linspace(self.m_for(d), 1., 25):
                    if min(fart + self.r(m), self.v(m)) >= d:
                        break
                d = min(fart + self.r(m), self.v(m))
            ud.append((m * kx, m * ky))
            fart = d
            rest -= d
            if rest < 1.5:
                break
        return ud, S - rest


REVOLVER = Revolver("revolver", PISTOL.loft, PISTOL.trin, 720., .50,
                    [(.25, 0, 0), (.28, 0, 13), (.30, 0, 26), (.34, 0, 24.5), (.37, 0, 21), (.40, 0, 17.5), (.44, 0, 13), (.47, 0, 9),
                     (.50, 0, 6), (.54, 0, 4), (.60, 0, 1), (.62, 0, 0), (.66, 0, 0), (.70, 0, 0)], None)
FRI = .957                          # virkning uden bremse
START_L2 = 1.2
UR = 4.4                            # fra kryds til uret starter
LADETID = 2.75                      # fra sjette tryk (eller firkant) til naeste tryk virker
LAG = .22                           # et tryk til tiden T rammer det, som billedet viser til T + LAG


class Skytte:
    def __init__(self, s, g, M, SI):
        self.s, self.g, self.M, self.SI = s, g, M, SI
        self.vs = [20 / K, 132 / K]       # sigtets vinkel, naar alt sendt er udfoert, uden rekyl
        self.vb = list(self.vs)           # vinklen i det seneste billede
        self.skud = 0
        self.klar = 0.
        self.gjort = {}                   # nr -> tid
        self.sendt = None                 # (sendt x, y, vinkel foer) for drejninger siden sidste maaling
        self.c = .6                       # bremse taet paa en skive
        self.ok = False

    def afstand(self, v):
        return (v[0] - self.vs[0]) * K, (v[1] - self.vs[1]) * K

    def flyt(self, v, c=FRI):
        """Drej til vinklen v. c = forventet virkning paa de sidste 14 punkter"""
        dx, dy = self.afstand(v)
        L = math.hypot(dx, dy)
        if L < .8:
            return 0
        g = (max(0., L - 14) / FRI + min(L, 14) / c) / L
        n = self.g.drej(dx * 720 / K * g, dy * 720 / K * g)
        if n:
            if self.sendt is None:
                self.sendt = ((dx * g, dy * g), list(self.vs))
            else:
                self.sendt = ((self.sendt[0][0] + dx * g, self.sendt[0][1] + dy * g), self.sendt[1])
            self.vs = [v[0], v[1]]
        return n

    def naeste(self):
        return max(self.klar, self.g.skudtid + self.g.v.interval)
