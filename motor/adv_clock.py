"""Read the Market Advanced timer before its mode-specific medal HUD expires."""

from functools import lru_cache
from lokale_filer import REFS

import cv2
import numpy as np

if __package__:
    from .market_clock import _CLOCK_COLUMNS, _FONT, _encode, _is_market, _references, _whites
else:
    from market_clock import _CLOCK_COLUMNS, _FONT, _encode, _is_market, _references, _whites

_ASSETS = (REFS / 'fruitclock' / 'adv_clock_refs.npz')
_GLYPH_LIMIT = 0.45
_COLON_LIMIT = 0.60  # Its two parts can join a bright part of the background.


def _interior(white):
    """Keep white components enclosed by the black outline of the HUD text."""
    _, labels, stats, _ = cv2.connectedComponentsWithStats(white.astype(np.uint8), connectivity=4)
    x, y, width, height, area = stats.T
    keep = ((x > 0) & (y > 0) & (x + width < white.shape[1]) & (y + height < white.shape[0]) & (area >= 2))
    keep[0] = False
    return keep[labels]


def _badge_pixels(frame):
    return _whites(frame[675:691, 1159:1228])


def _medal_window(frame, badge_refs):
    blue, green, red = np.median(frame[679:687, 1242:1250], axis=(0, 1))
    if blue < 60 and green > 140 and red > 200 and red - green > 20:
        reference, earliest, cutoff = badge_refs[0], 0, 12000
    elif blue < 60 and 45 < green < 120 and red - green > 55:
        reference, earliest, cutoff = badge_refs[1], 12000, 20000
    else:
        return None
    if np.count_nonzero(_badge_pixels(frame) ^ reference) > 40:
        return None
    return earliest, cutoff


def _read_at_threshold(gray, threshold, digit_refs):
    glyphs = _interior(gray > threshold)[5:23, 5:94]
    result = []
    for index, (left, right) in enumerate(zip(_CLOCK_COLUMNS, _CLOCK_COLUMNS[1:])):
        observed = _encode(glyphs[:, left:right])
        if not observed:
            return None
        scores = [min((observed ^ ref).bit_count() / (observed | ref).bit_count() for ref in variants)
                  for variants in digit_refs]
        best, runner_up = sorted(range(len(_FONT)), key=scores.__getitem__)[:2]
        limit = _COLON_LIMIT if index == 2 else _GLYPH_LIMIT
        if scores[best] > limit or scores[runner_up] - scores[best] < 0.03:
            return None
        result.append(_FONT[best])
    value = ''.join(result)
    digits = value[3:5] + value[6:]
    if value.startswith('00:') and value[5] == '.' and digits.isdigit():
        return int(digits)
    return None


@lru_cache(maxsize=1)
def _advanced_refs():
    with np.load(_ASSETS, allow_pickle=False) as data:
        return data['badges'], ((data['scene_points'], data['scene_descriptors']),)


def advanced_ms(bgr: np.ndarray) -> int | None:
    """Return the displayed milliseconds for a confident Market Advanced frame.

    This recognizes the archived gold and bronze HUDs. It returns None when the
    medal HUD has no recognized mode marker or the Market scene is obscured.
    """
    if not isinstance(bgr, np.ndarray) or bgr.shape != (720, 1280, 3) or bgr.dtype != np.uint8:
        return None
    badges, advanced_scene = _advanced_refs()
    window = _medal_window(bgr, badges)
    if window is None:
        return None
    label_ref, digit_refs, market_scenes = _references()
    label = _interior(_whites(bgr[558:590, 1115:1217]))[5:27, 5:97]
    if np.count_nonzero(label ^ label_ref[0]) > 85:
        return None
    gray = bgr[635:664, 1162:1260].min(axis=2)
    reads = [_read_at_threshold(gray, threshold, digit_refs[0]) for threshold in (176, 185, 200, 215)]
    confident = [reading for reading in reads if reading is not None]
    if len(confident) < 2 or len(set(confident)) != 1:
        return None
    elapsed = confident[0]
    if not window[0] <= elapsed < window[1]:
        return None
    if not _is_market(bgr, advanced_scene + market_scenes):
        return None
    return elapsed
