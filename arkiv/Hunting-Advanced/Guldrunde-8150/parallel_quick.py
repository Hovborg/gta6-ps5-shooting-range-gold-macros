"""Ordered, parallel image matching for a single caller and two worker threads."""

from concurrent.futures import ThreadPoolExecutor, wait
from functools import lru_cache

import hunt_int
from hunt_int import quick as serial_quick


cv = hunt_int.cv


@lru_cache(maxsize=4)
def _groups(slow, advanced):
    # Keep the filters and traversal order of hunt_int.quick.
    indices = [
        i for i in range(len(hunt_int.artwork))
        if (slow or not (19 <= i <= 23 or 30 <= i <= 32 or 87 <= i <= 90))
        and (not slow or i >= 19 or i in (1, 2, 3, 7, 9, 16))
        and i != 41
        and (not advanced or i in hunt_int.ADVANCED_VISUALS)
        and (advanced or i not in (103, 104, 105, 106, 115, 116, 117, 118, 119,
                                    127, 128, 129, 130, 131, 132))
    ]
    first_cut = len(indices) // 3
    second_cut = 2 * len(indices) // 3
    return indices[:first_cut], indices[first_cut:second_cut], indices[second_cut:]


def _match_group(indices, region, contrast, top):
    hits = []
    for i in indices:
        _, _, _, width, above, below, _ = hunt_int.artwork[i]
        heat = cv.matchTemplate(contrast, hunt_int.half(i), cv.TM_CCOEFF_NORMED)
        for _ in range(4):
            _, score, _, (x, y) = cv.minMaxLoc(heat)
            if score < .535:
                break
            heat[max(0, y - 9):y + 10, max(0, x - 12):x + 13] = 0
            x -= 1
            y -= 1
            left = max(0, x * 2 - 4)
            upper = max(0, y * 2 - 4)
            part = region[upper:y * 2 + above + below + 5, left:x * 2 + width * 2 + 5]
            _, quality, _, (dx, dy) = cv.minMaxLoc(
                cv.matchTemplate(part, hunt_int.icon(i), cv.TM_CCOEFF_NORMED)
            )
            if quality >= .674 and score >= .678:
                quality = max(quality, min(.918, score * .57 + quality * .43 + .09))
            hits.append((round(quality, 3), 342 + left + dx + width, top + upper + dy + above, i))
    return hits


class ParallelQuick:
    """Keep the worker pool for consecutive frames. Use one instance per caller."""

    def __init__(self):
        self._pool = ThreadPoolExecutor(max_workers=2)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self._pool.shutdown()

    def __call__(self, gray, slow=False, advanced=False):
        # Preserve the original handling of other inputs and OpenCV setups.
        if (not isinstance(gray, hunt_int.np.ndarray)
                or gray.shape != (720, 1280)
                or gray.dtype != "uint8"
                or cv.getNumThreads() != 1):
            return serial_quick(gray, slow, advanced)

        top = 212 if advanced else 158
        region = gray[top:480, 342:1034]
        rough = cv.resize(region, None, fx=.5, fy=.5, interpolation=cv.INTER_AREA)
        contrast = hunt_int.edges(rough)
        first, second, third = _groups(slow, advanced)
        pending = [
            self._pool.submit(_match_group, group, region, contrast, top)
            for group in (second, third)
        ]
        try:
            hits = [(0., 0, 0, 0)]
            hits.extend(_match_group(first, region, contrast, top))
            for future in pending:
                hits.extend(future.result())
            return hits
        finally:
            # Finish the other reads even if one of the groups raises.
            wait(pending)
