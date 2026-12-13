"""Read the Market elapsed timer in a 1280x720 OpenCV BGR frame."""

from functools import lru_cache
from lokale_filer import REFS

import cv2
import numpy as np

_FONT = '0123456789:.'
_CLOCK_X = 1167
_CLOCK_COLUMNS = (0, 11, 22, 27, 38, 50, 55, 66, 77, 89)
_CLOCK_ROWS = ((640, 563, 0, 12000), (676, 601, 12000, 30000))
_SAMPLES = (REFS / 'fruitclock' / 'market_clock_refs.npz')


def _whites(region):
    return region.min(axis=2) > 176


def _glyphs(frame, row):
    whites = _whites(frame[row:row+18, _CLOCK_X:_CLOCK_X+_CLOCK_COLUMNS[-1]])
    return [whites[:, left:right] for left, right in zip(_CLOCK_COLUMNS, _CLOCK_COLUMNS[1:])]


def _encode(glyph, horizontal_offset=0):
    grid = np.zeros((18, 14), dtype=bool)
    left = 1 + horizontal_offset
    grid[:, left:left+glyph.shape[1]] = glyph
    return int.from_bytes(np.packbits(grid).tobytes(), 'big')


def _scene_features(frame):
    resized = cv2.resize(frame[78:539], (680, 245), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    orb = cv2.ORB_create(nfeatures=650, nlevels=5, edgeThreshold=15, fastThreshold=12)
    keys, descriptors = orb.detectAndCompute(gray, None)
    return np.float32([key.pt for key in keys]), descriptors


@lru_cache(maxsize=1)
def _references():
    with np.load(_SAMPLES, allow_pickle=False) as data:
        hud = tuple(np.asarray(mask, dtype=bool) for mask in data['hud'])
        glyphs = []
        for row in range(len(_CLOCK_ROWS)):
            glyphs.append(tuple(tuple(int.from_bytes(bits.tobytes(), 'big') for bits in data[f'g{row}_{i}'])
                                for i in range(len(_FONT))))
        scenes = tuple((data[f'p{i}'], data[f'd{i}']) for i in range(int(data['scene_count'])))
    return hud, tuple(glyphs), scenes


def _read_timer(frame, hud, templates):
    reads = []
    for index, (row, label_row, earliest, expiry) in enumerate(_CLOCK_ROWS):
        observed_label = _whites(frame[label_row:label_row+22, 1120:1212])
        if np.count_nonzero(observed_label ^ hud[index]) > 75:
            continue
        result = []
        for glyph in _glyphs(frame, row):
            observed = _encode(glyph)
            if not observed:
                break
            scores = [min((observed ^ ref).bit_count() / (observed | ref).bit_count()
                          for ref in variants) for variants in templates[index]]
            best, runner_up = sorted(range(len(_FONT)), key=scores.__getitem__)[:2]
            if scores[best] > 0.28 or scores[runner_up] - scores[best] < 0.03:
                break
            result.append(_FONT[best])
        value = ''.join(result)
        digits = value[3:5] + value[6:]
        if len(value) != 9 or not value.startswith('00:') or value[5] != '.' or not digits.isdigit():
            continue
        elapsed = int(digits)
        if earliest <= elapsed < expiry:
            reads.append(elapsed)
    return reads[0] if len(reads) == 1 else None


def _is_market(frame, references):
    points, descriptors = _scene_features(frame)
    if descriptors is None or len(descriptors) < 10:
        return False
    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    for ref_points, ref_descriptors in references:
        matches = [best for best, alternate in matcher.knnMatch(ref_descriptors, descriptors, k=2)
                   if best.distance <= 54 and best.distance < 0.83 * alternate.distance]
        if len(matches) < 10:
            continue
        source = ref_points[[match.queryIdx for match in matches]]
        target = points[[match.trainIdx for match in matches]]
        _, inliers = cv2.estimateAffinePartial2D(source, target, method=cv2.RANSAC,
                                                ransacReprojThreshold=3.0, maxIters=100)
        if inliers is None or np.count_nonzero(inliers) < 10:
            continue
        agreed = target[inliers.ravel() != 0]
        # Multiple ORB pyramid levels can describe the same physical point.
        if len(np.unique((agreed / 4).astype(np.int32), axis=0)) >= 8:
            return True
    return False


def market_ms(bgr: np.ndarray) -> int | None:
    """Return the visible elapsed milliseconds, or None without a confident read.

    Zero is a valid display reading before the clock begins to advance. The
    Market HUD has a different vertical position after the last medal cutoff.
    Scene matching can reject a valid clock when the camera obscures the market.
    """
    if not isinstance(bgr, np.ndarray) or bgr.shape != (720, 1280, 3) or bgr.dtype != np.uint8:
        return None
    hud, templates, scenes = _references()
    elapsed = _read_timer(bgr, hud, templates)
    if elapsed is None or not _is_market(bgr, scenes):
        return None
    return elapsed
