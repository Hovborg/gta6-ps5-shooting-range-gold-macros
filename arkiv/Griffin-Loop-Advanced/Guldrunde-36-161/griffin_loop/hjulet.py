"""Hjulet ved 01: geometri, tyngdemodel og tilpasning til fundne cirkler.

Vinkler i radianer mod uret, 0 = hoejre. Cirkel i sidder paa 90 + 72*i grader + theta (0 oeverst, 1 oeverst tv,
2 nederst tv, 3 nederst th, 4 oeverst th). theta'' = -c/(n+i0) * sum(cos(vinkel)) - b*theta'.
"""
import cmath
import math

R = 119.8
A = [math.radians(90 + 72 * i) for i in range(5)]
C, I0, B = 21.6, .12, .05


def acc(S, th, om):
    return -C / (len(S) + I0) * sum(math.cos(A[i] + th) for i in S) - B * om


def frem(S, th, om, dt, n=None):
    """Integrer dt frem (RK4)."""
    if not S or dt <= 0:
        return th, om
    n = n or max(1, int(dt / .012))
    h = dt / n
    for _ in range(n):
        k1 = om, acc(S, th, om)
        k2 = om + h / 2 * k1[1], acc(S, th + h / 2 * k1[0], om + h / 2 * k1[1])
        k3 = om + h / 2 * k2[1], acc(S, th + h / 2 * k2[0], om + h / 2 * k2[1])
        k4 = om + h * k3[1], acc(S, th + h * k3[0], om + h * k3[1])
        th += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        om += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    return th, om


def sted(i, th, nav):
    return nav[0] + R * math.cos(A[i] + th), nav[1] - R * math.sin(A[i] + th)


def tilpas(fund, S, th, nav, tol=34.):
    """Find nav og vinkel ud fra fundne cirkler [(styrke,x,y)]. th og nav er bedste gaet. -> (nav, th, antal) eller None."""
    bedst = None
    for _, x, y in fund:
        for i in S:
            nx, ny = x - R * math.cos(A[i] + th), y + R * math.sin(A[i] + th)
            par, fejl = [], 0.
            for j in S:
                q = sted(j, th, (nx, ny))
                d, p = min((math.dist(q, (u, v)), (u, v)) for _, u, v in fund)
                if d < tol:
                    par.append((j, p)); fejl += d
            afst = math.dist((nx, ny), nav)
            k = (len(par), -afst / 60 - fejl / 40)
            if bedst is None or k > bedst[0]:
                bedst = k, par
    if not bedst or not bedst[1]:
        return None
    par = bedst[1]
    if len(par) == 1:
        # En cirkel: navet kendes fra kameraet, vinklen fra cirklen
        j, (x, y) = par[0]
        v = math.atan2(nav[1] - y, x - nav[0]) - A[j]
        return nav, th + math.remainder(v - th, 2 * math.pi), 1
    z = [complex(x, -y) for _, (x, y) in par]
    a = [cmath.rect(1, A[j]) for j, _ in par]
    zm, am = sum(z) / len(z), sum(a) / len(a)
    e = sum((u - zm) * (w - am).conjugate() for u, w in zip(z, a))
    v = cmath.phase(e)
    h = zm - R * cmath.rect(1, v) * am
    return (h.real, -h.imag), th + math.remainder(v - th, 2 * math.pi), len(par)
