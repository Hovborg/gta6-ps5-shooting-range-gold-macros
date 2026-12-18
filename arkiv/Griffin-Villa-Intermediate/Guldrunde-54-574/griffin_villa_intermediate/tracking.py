"""Genbrug kun skabelon og størrelse. Hvert punkt findes på det nye billede."""

import math


class Spor:
    """Én instans pr. post, kun til den aktive skive med sikker pil."""

    def __init__(self):
        self.nulstil()
        self.fuld = self.hurtig = self.tvivl = 0

    def nulstil(self):
        self._maal = None
        self._antal = 0

    def find(self, maal, t, x, y, s, nabo, fuld, en):
        brug = (
            maal is not None
            and not nabo
            and self._maal is maal
            and 0 < t - self._tid <= 0.40
            and self._antal < 3
            and abs(s - self._s) <= 0.045 * self._s
            and math.hypot(x - self._x, y - self._y) < min(86, s)
        )
        if brug:
            hit = en(self._j, self._n)
            if (
                hit
                and hit.get("h")
                and hit["v"] >= 0.92
                and hit["j"] == self._j
                and hit["n"] == self._n
                # Den hvide sigteprik dækkes af en maske med radius 5.
                # Afvis også en nabomidte for langt fra pilens centerlinje.
                and math.dist(hit["h"][:2], (640, 360)) > 6.0
                and abs(hit["h"][0] - x) <= min(9.0, 0.15 * s)
                and math.dist((hit["h"][0] - x, hit["h"][1] - y), self._offset) <= 2.0
            ):
                self._tid, self._x, self._y = t, x, y
                self._antal += 1
                self.hurtig += 1
                return hit
            self.tvivl += 1
        self.nulstil()
        self.fuld += 1
        hit = fuld()
        if (
            maal is not None
            and not nabo
            and hit
            and hit.get("h")
            and hit.get("n") is not None
            and hit["v"] >= 0.83
        ):
            self._maal, self._j, self._n = maal, hit["j"], hit["n"]
            self._tid, self._x, self._y, self._s = t, x, y, s
            self._offset = hit["h"][0] - x, hit["h"][1] - y
        return hit


# Pilen er 29 x 21. Medtag naboer til de lokale maksima (6 px)
# og midterfilteret. Samme billedgrænse som maalepunkter.pile.
_KANT = 24


def _felt(pile, f, x0, y0, x1, y1):
    u, v = max(0, math.floor(x0) - _KANT), max(0, math.floor(y0) - _KANT)
    a, b = min(1280, math.ceil(x1) + _KANT + 1), min(540, math.ceil(y1) + _KANT + 1)
    if a - u < 29 or b - v < 21:
        return []
    return [(x + u, y + v, k) for x, y, k in pile(f[v:b, u:a]) if x0 <= x + u <= x1 and y0 <= y + v <= y1]


def naer(pile, f, x, y, radius):
    """Første gård. Søg i hele den tilladte cirkel. Behold banens egne filtre."""
    if f.shape != (720, 1280, 3) or radius <= 0 or radius > 255 or not (0 <= x < 1280 and 0 <= y < 540):
        return pile(f)
    punkter = _felt(pile, f, x - radius, y - radius, x + radius, y + radius)
    kandidater = [
        (u, v, k)
        for u, v, k in punkter
        if k >= 0.77 and 65 < u < 1220 and 20 < v < 513 and math.hypot(u - x, v - y) <= radius
    ]
    # Søger igen i originalfeltet ved svagt signal, tvivl eller flere pile.
    if len(kandidater) != 1 or kandidater[0][2] < 0.81:
        return pile(f)
    return punkter


def venstre(pile, f, graenser=(190, 1120, 80, 475)):
    """Anden gård. Angiv banens fire åbne grænser i samme rækkefølge."""
    if f.shape != (720, 1280, 3) or graenser not in ((190, 1120, 80, 475), (160, 1140, 30, 490)):
        return pile(f)
    xmin, _, ymin, ymax = graenser
    punkter = _felt(pile, f, xmin + 1, ymin + 1, 768, ymax - 1)
    vis = sorted((x, y, k) for x, y, k in punkter if k >= 0.80)
    if not vis or vis[0][2] < 0.83 or (len(vis) > 1 and vis[1][0] - vis[0][0] <= 45):
        return pile(f)
    # Enhver pil uden for højrekanten ligger til højre for den valgte pil.
    return punkter
