"""Skyd papskiver i kikkerten. Pladser gemmes i forhold til kikkertens retning, da den aabnede (g.pos)."""
import math

from . import kikkert, smaa
from .c01 import aaben
from .gl import now
from .sigte import KIKKERT, SET, Sigte


def aabn(s, timeout=1.6):
    """Vent, til kikkerten er aaben og staar stille. -> Sigte eller None"""
    s.ned("l2")
    slut, foer = now() + timeout, None
    while now() < slut:
        f = s.billede()
        if aaben(f):
            c = smaa.find(f, "k")
            if c and foer and min(math.dist(c[0][1:], q[1:]) for q in foer) < 2.5:
                return Sigte(s, KIKKERT)
            foer = c
        else:
            foer = None
    return None


def skaerm(g, p):
    """Hvor ses pladsen p (i forhold til kikkertens start) nu?"""
    return p[0] - g.pos[0] + 640, p[1] - g.pos[1] + 360


def find_ved(s, g, slags, p, radius, timeout, fra=0., ens=5., finder=smaa.find):
    """Vent paa en midte taet paa pladsen p, set ens i to billeder. -> plads eller None"""
    slut, foer = max(now(), fra) + timeout, None
    while now() < slut:
        f = s.billede(fra)
        rx, ry = g.rekyl(s.t)
        v = skaerm(g, p)
        c = [(math.dist((q[1] - rx, q[2] - ry), v), q[1] - rx, q[2] - ry) for q in finder(f, slags)]
        c = [q for q in c if q[0] < radius]
        if c:
            _, x, y = min(c)
            if foer and math.dist(foer, (x, y)) < ens:
                return x - 640 + g.pos[0], y - 360 + g.pos[1]
            foer = x, y
        else:
            foer = None
    return None


def skyd(s, g, navn, p, slags="k", radius=48., naer=55., forsoeg=5):
    """Flyt til p, maal og skyd midten. -> midtens maalte plads eller None"""
    q = None
    for n in range(forsoeg):
        z = q or p
        ex, ey = z[0] - g.pos[0], z[1] - g.pos[1]
        g.flyt(ex, ey)
        if q and math.hypot(ex, ey) < naer:
            g.skyd()
            s.log("skudt", navn, round(ex, 1), round(ey, 1))
            return q
        q = find_ved(s, g, slags, z, radius if n else radius * 1.5, .5, fra=g.slut + SET)
        s.log("maalt", navn, q and [round(v, 1) for v in q], "paa skaermen", q and [round(v - w) for v, w in zip(q, g.pos)])
    return None
