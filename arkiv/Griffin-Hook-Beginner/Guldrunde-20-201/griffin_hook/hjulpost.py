"""Hjulet med fem plader i kikkerten: sigt foran, skyd, kontrollér at pladen faldt, og skyd den igen hvis ikke.

Efter hvert skud regnes der videre paa to muligheder: pladen faldt (hjulet faar en ny ligevaegt og svinger),
eller den sidder der endnu. Naeste billede afgoer, hvilken der passer bedst.
"""
import math

from . import hjulet, kikkert
from .gl import P, now
from .sigte import SET, SKUD

ORDEN = (0, 1, 2, 3, 4)      # regnet igennem for alle raekkefoelger: mindst fart, naar pladerne rammes


def pris(fund, S, th, nav):
    """Hvor daarligt passer pladerne S med vinklen th til de fundne cirkler? -> (pris, nav, th, antal)"""
    r = hjulet.tilpas(fund, S, th, nav) if fund and S else None
    if not r:
        return (30. * (len(S) + len(fund)) + 1., nav, th, 0)
    n, v, k = r
    q = [hjulet.sted(i, v, n) for i in S]
    p = sum(min(30., min(math.dist(a, (x, y)) for _, x, y in fund)) for a in q)
    p += sum(30. for _, x, y in fund if min(math.dist((x, y), a) for a in q) > 30 and abs(math.dist((x, y), n) - hjulet.R) < 45)
    return p + 25 * abs(v - th) + .12 * math.dist(n, nav), n, v, k


def skyd(s, g, nav, graense=.20, timeout=14., naer=62.):
    """nav = navets plads paa skaermen nu. -> navets plads paa skaermen bagefter, eller None hvis hjulet ikke ses."""
    find = lambda f: kikkert.find(f, "hjul", graense=graense)
    slut = now() + timeout
    f = s.billede(g.slut + SET)
    S = list(ORDEN)
    while True:
        fund = find(f)
        p = pris(fund, S, 0., nav)
        if p[3] >= 3 and p[0] < 60:
            break
        if now() > slut - timeout + 1.5:
            s.log("intet hjul", [tuple(round(v, 2) for v in q) for q in fund], "nav", [round(v) for v in nav])
            return None
        f = s.billede()
    rx, ry = g.rekyl(s.t)
    nav, th, om, tid = (p[1][0] - rx, p[1][1] - ry), p[2], 0., s.t
    s.log("hjulet", round(nav[0]), round(nav[1]), "th", round(math.degrees(th), 1), p[3])
    haengt = None                   # (plade, tidspunkt hvor den falder, hvis den er ramt)

    def til(t, faldet):
        """Plader, vinkel og fart til tiden t, hvis det sidste skud ramte (faldet) eller ikke."""
        a, b, c, S1 = th, om, tid, list(S)
        if faldet and haengt and haengt[1] < t:
            if haengt[1] > c:
                a, b = hjulet.frem(S1, a, b, haengt[1] - c)
                c = haengt[1]
            S1 = [i for i in S1 if i != haengt[0]]
        return (S1, *hjulet.frem(S1, a, b, t - c))

    def maal(foerst):
        """Maal hjulet. Retter S, th, om, nav og haengt. -> False, hvis det ikke kunne ses."""
        nonlocal S, th, om, nav, tid, haengt
        f = s.billede(foerst)
        for _ in range(6):
            t = s.t
            fund = find(f)
            rx, ry = g.rekyl(t)
            n0 = nav[0] + rx, nav[1] + ry
            M = [(True, *til(t, True))]
            if haengt and t > haengt[1] + .05:
                M.append((False, *til(t, False)))
            R = []
            for faldet, S1, a, b in M:
                if not S1 and not fund:
                    R.append((0., n0, a, 0, faldet, S1, a, b))
                elif S1:
                    R.append((*pris(fund, S1, a, n0), faldet, S1, a, b))
                else:
                    R.append((30. * len(fund), n0, a, 0, faldet, S1, a, b))
            p, n, v, k, faldet, S1, a, b = min(R, key=lambda r: r[0])
            if S1 and (k == 0 or (k < 2 and len(S1) > 1) or abs(v - a) > .7):
                f = s.billede()
                continue
            afgjort = haengt and t > haengt[1] + .05
            if S1:
                dt = max(.05, t - tid)
                th, om, tid = a + .8 * (v - a), b + .35 * (v - a) / dt, t
                if k > 1:
                    nav = n[0] - rx, n[1] - ry
            s.log("hjul", S1, "ramt" if faldet else "IKKE RAMT", "pris", round(p), "nav", [round(q) for q in nav],
                  "th", round(math.degrees(a), 1), round(math.degrees(v), 1), "om", round(om, 2), k)
            if afgjort:
                S, haengt = list(S1), None
            return True
        s.log("hjul uklart", len(fund))
        return False

    while now() < slut:
        rest = [i for i in ORDEN if i in S and not (haengt and haengt[0] == i)]
        if not rest:
            # Sidste plade: se efter, om den faldt
            if not haengt:
                return nav
            maal(max(g.slut + SET, haengt[1] + .06))
            if haengt:
                return None
            continue
        i = rest[0]
        for n in range(6):
            start = max(now() + .002, g.fri)
            k = 3
            for _ in range(3):
                T = max(start + k * P - P, g.skudtid + g.v.interval) + SKUD
                _, a, b = til(T, True)
                x, y = hjulet.sted(i, a, nav)
                k = len(g.v.plan(x - 640, y - 360)[0])
            ex, ey = x - 640, y - 360
            g.flyt(ex, ey)
            nav = nav[0] - ex, nav[1] - ey
            # Skyd kun paa en maaling, der er taget efter sidste skud
            if math.hypot(ex, ey) < naer and not haengt and now() - tid < .45:
                g.skyd()
                s.log("skudt hjul", i, round(ex), round(ey))
                haengt = (i, g.skudtid + SKUD - .025)
                break
            maal(max(g.slut + SET, haengt[1] + .06 if haengt else 0.))
            if i not in S or (haengt and haengt[0] == i):
                break
            rest = [j for j in ORDEN if j in S]
            if rest and rest[0] != i and not haengt:
                break               # den forrige plade sidder der endnu: tag den foerst
        else:
            s.log("opgiver plade", i)
            return None
    return None
