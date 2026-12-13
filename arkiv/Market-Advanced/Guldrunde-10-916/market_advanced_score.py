"""Read the two Market Advanced HUD counters from a saved 1280×720 frame."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass(frozen=True)
class Score:
    bullseyes: int | None = None
    upper_right: int | None = None


def _glyph(rows: tuple[int, ...], width: int) -> np.ndarray:
    """Expand one bit field per row, with the highest bit on the left."""
    shifts = np.arange(width - 1, -1, -1)
    return ((np.asarray(rows)[:, None] >> shifts) & 1).astype(np.uint8)


# Thresholded HUD exemplars from the saved 034724–035108 Market Advanced frames.
# The lower counter uses a narrow typeface with a different width for each digit.
_BULLSEYE_DIGITS = (
    _glyph((28, 63, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 63, 28), 7),
    _glyph((1, 7, 7, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), 3),
    _glyph((28, 62, 99, 99, 3, 3, 6, 6, 12, 12, 24, 24, 48, 63, 63), 7),
    _glyph((62, 63, 6, 6, 12, 12, 28, 14, 3, 3, 3, 99, 99, 63, 28), 7),
    _glyph((12, 12, 28, 28, 52, 36, 100, 68, 196, 206, 255, 4, 4, 4, 4), 8),
    _glyph((62, 63, 48, 48, 48, 48, 62, 3, 3, 3, 35, 99, 35, 63, 28), 7),
    _glyph((28, 63, 99, 99, 96, 96, 126, 115, 99, 99, 99, 99, 99, 63, 28), 7),
    _glyph((31, 31, 3, 3, 3, 3, 2, 2, 6, 6, 6, 4, 12, 12, 12), 5),
    _glyph((28, 63, 99, 99, 99, 99, 62, 62, 99, 99, 99, 99, 99, 63, 28), 7),
    _glyph((28, 63, 99, 99, 99, 99, 99, 115, 63, 3, 3, 99, 99, 62, 28), 7),
)
_UPPER_DIGITS = (
    _glyph((255, 511, 487, 487, 487, 487, 487, 487, 487, 487, 511, 511, 126), 9),
    _glyph((124, 124, 252, 60, 60, 60, 60, 56, 56, 60, 511, 511, 255), 9),
    _glyph((255, 511, 487, 7, 7, 255, 511, 480, 480, 487, 511, 511, 255), 9),
    _glyph((511, 511, 487, 7, 7, 511, 511, 7, 7, 487, 511, 511, 126), 9),
    _glyph((487, 487, 487, 487, 487, 511, 511, 7, 7, 7, 7, 7, 7), 9),
    _glyph((511, 511, 487, 480, 480, 511, 511, 7, 7, 487, 511, 511, 126), 9),
    _glyph((511, 511, 487, 480, 480, 511, 511, 487, 487, 487, 511, 511, 126), 9),
    _glyph((511, 511, 7, 7, 14, 30, 28, 60, 56, 120, 112, 224, 224), 9),
    _glyph((255, 511, 487, 487, 487, 511, 255, 487, 487, 487, 511, 511, 126), 9),
    _glyph((255, 511, 487, 487, 487, 511, 511, 7, 7, 487, 511, 511, 126), 9),
)
_UPPER_TENS = _glyph((124, 124, 252, 60, 60, 60, 60, 60, 60, 60, 511, 511, 191), 9)
_PLUS = _glyph((0, 0, 96, 96, 96, 1022, 1022, 112, 96, 96, 96, 0, 0), 12)

# BULLSEYES label from 034724_adv/after0.png. The count is outside this mask.
_LABEL_BYTES = bytes.fromhex(
    "000000000000000000000000000000000000000000000000f030c20100707e20c7c1e00fe186381c0"
    "fc3f1867f1f80738c30c0c067180c6381cc038c618e070318c0631c0e701c630c703818c60198e07"
    "300e3186181c0c0300d8703800738c30c0e0701c87c380c003f861860603c0fc1c1fc7801fc30c3"
    "0300f8760e0e41e00e3186381801e30070700380718c31c0e007180183800c038c6186070018c01"
    "c1c00301c630c703018c600e0e06180e31c618180c6300707030c0738e70c0e06318038381ce03"
    "f83f07e7e3f0fc0c1fc7e00f00f03e3f0f07e0607e1e000000000000000000000000000000000"
    "0000000000000000"
)
_LABEL = np.unpackbits(np.frombuffer(_LABEL_BYTES, dtype=np.uint8), count=21 * 93).reshape(21, 93)


def _white(region: np.ndarray, threshold: int = 185) -> np.ndarray:
    return (region.min(axis=2) >= threshold).astype(np.uint8)


def _similarity(actual: np.ndarray, reference: np.ndarray) -> float:
    overlap = np.minimum(actual, reference).sum()
    return float(2 * overlap / (actual.sum() + reference.sum()))


def _match(scores: list[float], minimum: float, margin: float) -> int | None:
    best, second = sorted(range(10), key=scores.__getitem__, reverse=True)[:2]
    if scores[best] >= minimum and scores[best] - scores[second] >= margin:
        return best
    return None


def _bullseye_digit(glyph: np.ndarray) -> int | None:
    scores = []
    for template in _BULLSEYE_DIGITS:
        if abs(template.shape[1] - glyph.shape[1]) > 2:
            scores.append(0.0)
            continue
        adjusted = cv2.resize(glyph.astype(np.float32), template.shape[::-1], interpolation=cv2.INTER_AREA)
        scores.append(_similarity(adjusted, template))
    return _match(scores, minimum=0.76, margin=0.035)


def _bullseyes(frame: np.ndarray, digit_count: int) -> int | None:
    # The tens place appears to the left of the single-digit counter's slot.
    left = 1232 if digit_count == 1 else 1227
    mask = _white(frame[564:583, left:1253])
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    digits = []
    for component, (x, y, width, height, area) in enumerate(stats[1:], start=1):
        if area < 8:
            continue
        if not (1 <= y <= 3 and 13 <= height <= 17 and 2 <= width <= 10):
            return None
        glyph = (labels[y : y + height, x : x + width] == component).astype(np.uint8)
        digit = _bullseye_digit(glyph)
        if digit is None:
            return None
        digits.append((x, digit))
    digits.sort()
    if len(digits) != digit_count:
        return None
    if digit_count == 1:
        return digits[0][1]
    if digits[0][1] == 1 and digits[1][1] <= 7:
        return 10 + digits[1][1]
    return None


def _upper_right(frame: np.ndarray) -> int | None:
    plus = frame[22:35, 1244:1256]
    if max(_similarity(_white(plus, threshold), _PLUS) for threshold in (150, 160)) < 0.72:
        return None
    units_mask = _white(frame[22:35, 1224:1233])
    digit = _match([_similarity(units_mask, ref) for ref in _UPPER_DIGITS], minimum=0.83, margin=0.02)
    if digit is None:
        return None
    tens_mask = _white(frame[22:35, 1213:1222])
    if tens_mask.sum() <= 15:
        return digit
    if digit <= 7 and _similarity(tens_mask, _UPPER_TENS) >= 0.83:
        return 10 + digit
    return None


def read_score_from_frame(frame: np.ndarray) -> Score:
    """Read an OpenCV BGR frame at the capture's native size and HUD layout.

    Return None per missing or ambiguous field. Both fields are absent if the
    image size is different or the BULLSEYES label does not match.
    """
    if frame.shape != (720, 1280, 3) or frame.dtype != np.uint8:
        return Score()
    # The game moves the label ten pixels left when the number box widens.
    label_scores = [
        _similarity(_white(frame[563:584, left : left + 93]), _LABEL)
        for left in (1118, 1108)
    ]
    if max(label_scores) < 0.77:
        return Score()
    digit_count = 1 + int(label_scores[1] > label_scores[0])
    return Score(_bullseyes(frame, digit_count), _upper_right(frame))


def read_score(path: str | Path) -> Score:
    """Decode a local image, raising ValueError when no image can be decoded."""
    encoded = np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
    if encoded.size == 0:
        raise ValueError(f"Could not decode image: {path}")
    frame = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError(f"Could not decode image: {path}")
    return read_score_from_frame(frame)
