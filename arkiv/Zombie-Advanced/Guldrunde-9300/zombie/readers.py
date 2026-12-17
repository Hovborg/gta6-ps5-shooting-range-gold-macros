"""Read the player’s local references and the English Zombie HUD."""
import cv2 as cv
import numpy as np

import lokale_filer as local
from . import zfigur, zkant
from .screens import References as Saloon, arrays, check
from .zbane import ZModel


def targets(data):
    templates = {}
    for kind, scales in zfigur.NAER.items():
        b = data.get(kind + "_image")
        m = data.get(kind + "_mask")
        head = data.get(kind + "_center")
        if b is None or b.ndim != 3 or b.shape[2] != 3 or not (24 <= min(b.shape[:2]) and max(b.shape[:2]) <= 420):
            raise ValueError(f"Check the image for {kind}")
        check(m, b.shape[:2], kind + "_mask")
        if head is None or head.shape != (2,) or not (0 <= head[0] < b.shape[1] and 0 <= head[1] < b.shape[0]):
            raise ValueError(f"Check the face centre for {kind}")
        if m[int(head[1]), int(head[0])] <= 128 or m.min() < 0 or m.max() > 255 or b.min() < 0 or b.max() > 255:
            raise ValueError(f"Check mask and colours for {kind}")
        d = dict(b=b.astype(np.uint8), m=m.astype(np.uint8), hoved=head)
        for scale in scales:
            templates[kind, scale] = zfigur._skab(d, scale)
    return templates


def labels(frame):
    # The outline of Restart stays visible against a bright sky.
    title = (frame[75:97, 558:722].min(2) > 168).astype(np.uint8)
    complete = (frame[108:152, 548:732].min(2) > 168).astype(np.uint8)
    restart = cv.Laplacian(frame[644:669, 1168:1257].min(2), cv.CV_32F)
    return title, complete, restart


class References:
    heading = Saloon.heading

    def __init__(self, root=None, packs=None):
        root = root or local.REFS / "zombie_advanced"
        menu = check(cv.imread(str(root / "complete.png")), (720, 1280, 3), "complete.png")
        self.labels = labels(menu)
        if any(not .05 < m.mean() < .72 for m in self.labels[:2]) or self.labels[2].std() < 15:
            raise ValueError("Check Zombie Advanced title, COMPLETE and Restart")
        self.north = check(cv.imread(str(root / "north.png"), cv.IMREAD_GRAYSCALE),
                           (15, 15), "north.png")
        self.model = ZModel()
        root = packs or root
        backdrop = arrays(root, "backdrop.npz")
        for key in ("p", "q", "w"):
            check(backdrop.get(key), (zkant.H, zkant.B), key)
        if np.count_nonzero(backdrop["w"] > 0) < .1 * zkant.H * zkant.B:
            raise ValueError("Not enough visible backdrop")
        self.view = zkant.Vinkel(backdrop)
        self.templates = targets(arrays(root, "targets.npz"))
        scores = arrays(root, "score.npz")
        self.score = {}
        for k in range(10):
            a = check(scores.get(f"t{k}"), (22, 14), f"score {k}")
            a = a - a.mean()
            self.score[str(k)] = a / np.linalg.norm(a)
        digits = arrays(root, "clock.npz").get("t")
        check(digits, (10, 18, 10), "clock")
        self.clock = [check(d, (18, 10), f"clock {i}") for i, d in enumerate(digits)]
        factors = arrays(root, "multiplier.npz")
        self.factors = {}
        for k in range(1, 6):
            a = check(factors.get(f"x{k}"), (22, 26), f"x{k}")
            self.factors[k] = check(np.clip(a, 90, 255)[2:20, 11:25], (18, 14), f"x{k}")

    def menu(self, frame):
        return all(cv.matchTemplate(mask, ref, cv.TM_CCOEFF_NORMED)[0, 0] > limit
                   for mask, ref, limit in zip(labels(frame), self.labels, (.83, .78, .74)))

    def factor(self, f):
        """-> (faktor 1-5 eller None, femtedele 0-5)"""
        g = np.clip(f[552:578, 1238:1262].min(2).astype(np.float32), 90, 255)
        bedst = max((float(cv.minMaxLoc(cv.matchTemplate(g, t, cv.TM_CCOEFF_NORMED))[1]), k) for k, t in self.factors.items())
        b = f[580:584, 1119:1259].astype(np.int32).mean(0)
        roed = (b[:, 2] > 150) & (b[:, 2] - b[:, 1] > 45)
        return (bedst[1] if bedst[0] > .6 else None), int(round(5 * float(roed.mean())))
