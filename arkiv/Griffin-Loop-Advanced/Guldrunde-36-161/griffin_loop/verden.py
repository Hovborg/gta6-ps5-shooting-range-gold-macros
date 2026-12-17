"""Rigtige retninger og pladser ud fra minikortet.

Kortet er tegnet skraat. Derfor er kompas.angle ikke en rigtig vinkel: fra 15 til -39 paa kompasset er kun 35 grader
i virkeligheden. Kalibreret med skivernes forskydning i billedet og prikkerne ved
post 02, 04, 05 og 07, som her faar samme plads uanset retningen (median 0,5 enhed).

Retninger er grader med uret fra nord. Pladser er (oest, nord) i kortenheder: 1 enhed er 1 billedpunkt til siden ud for
figuren.
"""
import math

from .kontrol import clusters, north, path_point

M, Y0, Q = .580, 4.86, .00373


def rem(a):
    return (a + 180) % 360 - 180


def retning(n):
    """Kameraets retning ud fra N-maerket (x, y)."""
    return math.degrees(math.atan2(-M * n[0], n[1] - Y0))


def kompas(f):
    """Kameraets rigtige retning, eller None."""
    n = north(f)
    return retning(n) if n else None


def sted(p, h):
    """Et punkt paa kortet set fra figuren -> (oest, nord)."""
    v = p[1] - Y0
    y = v / max(.05, M - Q * v)
    x = p[0] * (1 + Q * y)
    r = math.radians(h)
    return x * math.cos(r) + y * math.sin(r), -x * math.sin(r) + y * math.cos(r)


def paa_kanten(p):
    """Prikken er klemt til kortets kant, saa kun retningen kan bruges."""
    return abs(p[0]) > 132 or p[1] > 108 or p[1] < -22


def roede(f, h=None):
    """Roede prikker (skiver) -> [(oest, nord)] fra figuren."""
    h = kompas(f) if h is None else h
    return [] if h is None else [sted(p, h) for p in clusters(f) if not paa_kanten(p)]


def maerke(f, h=None):
    """Den lyseroede prik (naeste post) -> (oest, nord) fra figuren eller None."""
    h = kompas(f) if h is None else h
    p = path_point(f)
    return None if h is None or not p or paa_kanten(p) else sted(p, h)
