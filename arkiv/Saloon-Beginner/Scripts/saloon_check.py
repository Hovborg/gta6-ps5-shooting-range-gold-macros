"""Only compare the upstairs facade in six archived GTA VI Saloon views."""
from functools import lru_cache
from pathlib import Path
from statistics import median

import cv2 as cv

ROOT = Path(__file__).parent
WINDOWS = ((400, 165, 543, 248), (683, 164, 831, 251),
           (262, 174, 421, 257), (525, 166, 693, 262))


@lru_cache(maxsize=7)
def _upper_floor(name):
    photo = cv.imread(str(ROOT / f"{name}.png"))
    if photo is None or photo.shape[:2] != (720, 1280):
        raise ValueError("Mangler Saloon-reference")
    return cv.cvtColor(photo[:270], cv.COLOR_BGR2GRAY)


def compare(stage, frame):
    if stage not in range(1, 7) or frame is None or frame.shape != (720, 1280, 3):
        return False, None, None, 0
    references = [_upper_floor(f"ty{2 * (stage - 1)}p")]
    if stage == 1:
        references.append(_upper_floor("wk0p"))
    current = cv.cvtColor(frame[:320], cv.COLOR_BGR2GRAY)
    offsets = []
    for x, y, right, bottom in WINDOWS:
        field = current[y-55:bottom+55, x-44:right+44]
        matches = [cv.minMaxLoc(cv.matchTemplate(
            field, before[y:bottom, x:right], cv.TM_CCOEFF_NORMED
        )) for before in references]
        _, best, _, (u, v) = max(matches, key=lambda match: match[1])
        if best > 0.73:
            offsets.append((u-44, v-55))
    if len(offsets) < 2:
        return False, None, None, len(offsets)
    dx, dy = (median(values) for values in zip(*offsets))
    limit_y = 5 if stage == 2 else 3
    agreed = sum(abs(x-dx) <= 3 and abs(y-dy) <= 3 for x, y in offsets)
    return agreed >= 2 and abs(dx) <= 3 and abs(dy) <= limit_y, dx, dy, agreed
