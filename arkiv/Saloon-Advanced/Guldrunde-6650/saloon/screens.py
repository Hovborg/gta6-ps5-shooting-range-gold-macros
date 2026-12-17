"""Only read the player's local calibration. Validate it before any controller action."""
import math

import cv2 as cv
import numpy as np
import lokale_filer as local

from .facade import Model
from .kantplads import BANE, NAVN, STED, KantPladser
from .kantvinkel import H, B, Vinkel


def arrays(root, file):
    with np.load(root / file, allow_pickle=False) as pack:
        data = {key: pack[key].astype(np.float32) for key in pack.files}
    if not all(np.isfinite(a).all() for a in data.values()):
        raise ValueError(f"Invalid numbers in {file}")
    return data


def check(image, shape, name):
    if image is None or image.shape != shape or image.std() < 1e-5:
        raise ValueError(f"Missing, blank or wrong size: {name}")
    return image


def targets(data):
    for slot in (*STED, *BANE):
        shape = (3, 76, 52) if slot in NAVN else (3, 58, 40)
        key = f"pl_{slot}" if slot in STED else f"b{slot}_"
        keys = [key]
        if slot in STED:
            empty = [k for k in data if k.startswith(f"tom_{slot}_")]
            if not empty:
                raise ValueError(f"Missing empty slot {slot}")
            keys += empty
        for name in keys:
            a = check(data.get(name), shape, name)
            if a[2].min() < 0 or a[2].max() > 1 or not np.any(a[:2] * a[2]):
                raise ValueError(f"Invalid edge mask for {name}")
            yield name, a


def text_masks(frame):
    # Compare white glyphs only. Lighting, medal, score and camera angle can change.
    return tuple((frame[y:b, x:a].min(2) > 168).astype(np.uint8)
                 for x, y, a, b in ((555, 75, 725, 97), (548, 108, 732, 152),
                                    (1168, 644, 1257, 669)))


class References:
    def __init__(self, root=None, packs=None):
        root = root or local.REFS / "saloon_advanced"
        menu = check(cv.imread(str(root / "complete.png")), (720, 1280, 3), "complete.png")
        self.labels = text_masks(menu)
        if any(not .05 < mask.mean() < .72 for mask in self.labels):
            raise ValueError("Check Saloon Advanced title, COMPLETE and Restart")
        self.north = check(cv.imread(str(root / "north.png"), cv.IMREAD_GRAYSCALE),
                           (15, 15), "north.png")
        root = packs or root
        self.model = Model()
        facade = arrays(root, "salo_facade.npz")
        for key in ("p", "q", "w"):
            check(facade.get(key), (H, B), key)
        if np.count_nonzero(facade["w"] > 0) < .10 * H * B:
            raise ValueError("Not enough visible facade")
        self.view = Vinkel(facade)
        self.targets = KantPladser(self.model, dict(targets(arrays(root, "salo_kant.npz"))))
        scores = arrays(root, "salo_tal.npz")
        self.score = {}
        for k in range(10):
            a = check(scores.get(f"t{k}"), (22, 14), f"score {k}")
            a = a - a.mean()
            self.score[str(k)] = a / np.linalg.norm(a)
        ammo = arrays(root, "patroner.npz")
        self.ammo = {k: check(ammo.get(str(k)), (22, 22), f"ammo {k}") > 150 for k in range(7)}
        digits = arrays(root, "spilur.npz").get("t")
        check(digits, (10, 18, 10), "clock")
        self.clock = [check(d, (18, 10), f"clock {i}") for i, d in enumerate(digits)]

    def menu(self, frame):
        return all(cv.matchTemplate(mask, ref, cv.TM_CCOEFF_NORMED)[0, 0] > limit
                   for mask, ref, limit in zip(text_masks(frame), self.labels, (.83, .78, .78)))

    def heading(self, frame):
        area = cv.cvtColor(frame[533:716, 7:315], cv.COLOR_BGR2GRAY)
        _, score, _, (x, y) = cv.minMaxLoc(cv.matchTemplate(area, self.north, cv.TM_CCOEFF_NORMED))
        x, y = x + 14, y + 540
        if score < .67 or min(abs(x-21), abs(x-299), abs(y-547), abs(y-701)) > 4:
            return None
        return math.degrees(math.atan2(-.580 * (x - 160), 664 - y - 4.86))
