"""Read a visible red countdown from the archived Cops & Robbers HUD."""

import cv2 as cv
import numpy as np

from arcade_score import (
    _TIME_DIGITS,
    _TIME_X,
    _has_time_punctuation,
    _milliseconds,
    _time_digits,
)
from arkade_ur import _correlations, _dot_contrast


_LEFT = _TIME_X[0]
_RIGHT = _TIME_X[-1] + _TIME_DIGITS.shape[2]
_TOP = 601
_HEIGHT = _TIME_DIGITS.shape[1]
_PAD = 4
_PUNCTUATION = ((6, 25), (14, 25), (14, 52))


def extra_red(bgr: np.ndarray) -> int | None:
    """Return a directly visible time of 0–5999 ms for the 1280×720 shifted HUD.

    The caller should keep its usual HUD and game-state checks. The reader
    uses one frame, and abstains when any character is absent or ambiguous.
    """
    if (not isinstance(bgr, np.ndarray) or bgr.shape != (720, 1280, 3)
            or bgr.dtype != np.uint8):
        return None

    roi = bgr[_TOP - _PAD:_TOP + _HEIGHT + _PAD, _LEFT - _PAD:_RIGHT + _PAD]
    inner = np.s_[_PAD:-_PAD, _PAD:-_PAD]
    blue, green, red = roi[inner].astype(np.int16).transpose(2, 0, 1)
    warning = (red >= 105) & (red - green >= 45) & (red - blue >= 40)
    if not _has_time_punctuation(warning):
        return None

    # Luminance preserves the thin strokes that red chroma spreads across
    # adjoining pixels in the recorded frames.
    luma = cv.cvtColor(roi, cv.COLOR_BGR2GRAY).astype(np.float32)
    fill = luma[inner]
    contrast = (luma - cv.GaussianBlur(luma, (7, 7), 1.2))[inner]
    if any(_dot_contrast(contrast, row, col) < 32 for row, col in _PUNCTUATION):
        return None

    scores = np.stack((_correlations(fill), _correlations(contrast)))
    leaders = np.sort(scores, axis=2)[:, :, -2:]
    if (np.any(leaders[0, :, 1] < .80) or np.any(leaders[1, :, 1] < .70)
            or np.any(leaders[0, :, 1] - leaders[0, :, 0] < .03)
            or np.any(leaders[1, :, 1] - leaders[1, :, 0] < .02)):
        return None
    matches = scores.argmax(axis=2)
    if not np.array_equal(matches[0], matches[1]):
        return None
    digits = matches[0].tolist()
    if digits[:3] != [0, 0, 0] or digits[3] > 5:
        return None

    for x, digit in zip(_TIME_X, digits):
        glyph = _TIME_DIGITS[digit]
        color_cell = warning[:, x - _LEFT:x - _LEFT + glyph.shape[1]]
        if color_cell[glyph].mean() < .55:
            return None

    # The existing connected-component reader must agree across the
    # luminance masks wherever it recognizes a glyph.
    masks = tuple(fill >= level for level in (62, 67, 72, 77, 82))
    return _milliseconds(digits) if _time_digits(masks, _LEFT) == digits else None
