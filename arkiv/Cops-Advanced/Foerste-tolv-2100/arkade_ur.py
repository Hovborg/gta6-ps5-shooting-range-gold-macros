"""Conservative supplementary reader for the white arcade countdown."""

import cv2 as cv
import numpy as np

from arcade_score import _SHIFTED_TIME_DIGITS, _TIME_X, _milliseconds, _time_digits, _white


_LEFT = 1167
_RIGHT = 1255
_PAD = 4
_OPENING = np.ones((5, 5), np.uint8)
_TEMPLATES = _SHIFTED_TIME_DIGITS.astype(np.float32)
_TEMPLATES -= _TEMPLATES.mean(axis=(1, 2), keepdims=True)
_TEMPLATES /= np.linalg.norm(_TEMPLATES, axis=(1, 2), keepdims=True)
_CELLS = np.asarray(_TIME_X)[:, None] - _LEFT + np.arange(11)


def _dot_contrast(strip, y, x):
    rows = strip[y - 1:y + 2]
    middle = rows[:, x - 1:x + 1].mean()
    sides = (rows[:, x - 3:x - 1].mean() + rows[:, x + 1:x + 3].mean()) * .5
    return middle - sides


def _correlations(signal):
    cells = signal[:, _CELLS].transpose((1, 0, 2)).copy()
    cells -= cells.mean(axis=(1, 2), keepdims=True)
    cells /= np.maximum(1, np.linalg.norm(cells, axis=(1, 2), keepdims=True))
    scores = np.einsum("mij,kij->mk", cells, _TEMPLATES)
    return scores.reshape((len(_TIME_X), 3, 10)).max(axis=1)


def _contrast_digits(fill, high_pass, top_hat):
    scores = np.stack([_correlations(signal) for signal in (fill, high_pass, top_hat)])
    best = scores.argmax(axis=2)
    if not np.all(best == best[0]):
        return None

    combined = scores.mean(axis=0)
    leaders = np.sort(combined, axis=1)[:, -2:]
    if np.any(leaders[:, 1] < .35) or np.any(leaders[:, 1] - leaders[:, 0] < .018):
        return None
    digits = best[0].tolist()
    return digits if digits[2] <= 5 else None


def extra_ms(bgr: np.ndarray, offset: int = 0) -> int | None:
    """Propose milliseconds from a 1280×720 BGR frame, or return None.

    Call as a fallback after the existing timer reader abstains. Use offset 40
    for the layout whose clock is 40 pixels above the standard clock.
    """
    if (offset not in (0, 40) or not isinstance(bgr, np.ndarray)
            or bgr.shape != (720, 1280, 3) or bgr.dtype != np.uint8):
        return None

    y = 641 - int(offset)
    # Keep a small margin around the glyphs for the local texture filters.
    roi = bgr[y - _PAD:y + 16 + _PAD, _LEFT - _PAD:_RIGHT + _PAD]
    low_channel = roi.min(axis=2).astype(np.float32)
    high_pass = low_channel - cv.GaussianBlur(low_channel, (7, 7), 1.2)
    inner = np.s_[_PAD:-_PAD, _PAD:-_PAD]
    high_pass = high_pass[inner]
    if any(_dot_contrast(high_pass, row, col) < 50
           for row, col in ((6, 25), (14, 25), (14, 52))):
        return None

    top_hat = cv.morphologyEx(low_channel, cv.MORPH_TOPHAT, _OPENING)[inner]
    digits = _contrast_digits(low_channel[inner], high_pass, top_hat)
    if digits is None:
        return None

    # Require the established connected-component reader to agree after
    # isolating thin bright strokes with the local filters.
    masks = (
        *(_white(roi[inner], level) for level in (160, 184, 207)),
        *(high_pass >= level for level in (12, 22, 32, 42)),
        *(top_hat >= level for level in (70, 90, 110, 130)),
    )
    return _milliseconds(digits) if _time_digits(masks, _LEFT) == digits else None
