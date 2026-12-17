"""Read the score, revolver ammunition and game clock from the English 720p HUD."""
import cv2 as cv
import numpy as np


def _tal(g, graense, digits):
    """Cifrene staar fast: 23-28 hoeje, hoejrestillet ved x 102 og 16-17 fra hinanden. Alt uden for cifferet goeres moerkt."""
    n, lab, st, _ = cv.connectedComponentsWithStats((g > graense).astype(np.uint8))
    C = sorted(((int(x), int(y), int(w), int(h), i) for i, (x, y, w, h, a) in enumerate(st)
                if i and 23 <= h <= 28 and 4 <= w <= 17 and a > 25 and y >= 4), reverse=True)
    ud, hoejre, svag = "", 103, 1.
    for x, y, w, h, i in C:
        if abs(x + w - hoejre) > (6 if ud else 4):
            if ud:
                break
            continue
        if w < 9:
            k = "1"
        else:
            a = np.where(lab[y:y + h, x:x + w] == i, g[y:y + h, x:x + w], 30).astype(np.float32)
            a = cv.resize(a, (14, 22), interpolation=cv.INTER_AREA)
            a = a - a.mean()
            a /= np.linalg.norm(a) + 1e-6
            r, k = max((float((a * t).sum()), k) for k, t in digits.items())
            svag = min(svag, r)
            if r < .75:
                return None
        ud, hoejre = k + ud, x + (w if w >= 9 else 10) - 16.5
    return (len(ud), svag, int(ud)) if ud and len(ud) <= 5 and int(ud) % 25 == 0 else None


def point(f, digits):
    """-> pointtallet eller None. Baggrunden kan vaere lyst papir, saa der proeves flere graenser; flest cifre gaelder."""
    g = f[594:632, 1150:1280].min(2)
    S = [v for v in (_tal(g, q, digits) for q in (150, 170, 190, 210)) if v is not None]
    if not S:
        return None
    n = max(v[0] for v in S)
    return max((v for v in S if v[0] == n), key=lambda v: v[1])[2]


def patroner(f, digits):
    """-> 0-6 eller None"""
    g = f[18:40, 1218:1240].min(2) > 150
    n = int(g.sum())
    if not 40 < n < 190:
        return None
    r = sorted((int((g ^ t).sum()), k) for k, t in digits.items())
    return r[0][1] if r[0][0] < 34 and r[1][0] - r[0][0] >= 5 else None


Y0, Y1 = 638, 660
CELLER = (1179, 1195, 1206, 1222, 1233)      # minutter, tiere, enere, tiendedele, hundrededele (venstre kant af cifferet)
B, KANT = 10, 2


def udsnit(f):
    return f[Y0:Y1, CELLER[0] - KANT:CELLER[-1] + B + KANT].min(2)


def celle(g, x):
    a = x - CELLER[0]
    return g[:, a:a + B + 2 * KANT]


def ciffer(c, digits):
    """-> (ciffer, lighed, afstand til naestbedste)"""
    r = [float(cv.matchTemplate(c, t, cv.TM_CCOEFF_NORMED).max()) for t in digits]
    k = int(np.argmax(r))
    return k, r[k], r[k] - sorted(r)[-2]


def ur(f, digits, mindst=.80):
    g = udsnit(f).astype(np.float32)
    ud = []
    for x in CELLER:
        k, r, _ = ciffer(celle(g, x), digits)
        if r < mindst:
            return None
        ud.append(k)
    m, t, e, d, h = ud
    return None if t > 5 or m > 1 else 60. * m + 10 * t + e + .1 * d + .01 * h
