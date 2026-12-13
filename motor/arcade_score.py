"""Read the game's lower-right arcade HUD from an archived 1280x720 BGR frame."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True, slots=True)
class Hud:
    score: int | None = None
    multiplier: int | None = None
    time_ms: int | None = None


# Neutral bright-pixel masks transcribed from the Saloon HUD at native size.
# Rows pack left-to-right bits. The reader needs no archive files at runtime.
_SCORE_ROWS = (
    (1984, 8176, 16376, 16380, 15420, 30780, 30780, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30748, 30780, 30780, 15420, 16380, 8184, 4080),
    (0, 992, 2016, 4064, 4064, 3552, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480, 480),
    (1984, 8176, 8184, 16120, 15480, 14392, 14396, 14396, 56, 56, 120, 120, 112, 240, 480, 480, 960, 960, 1920, 3840, 3840, 7680, 7680, 16380, 16380, 32764),
    (0, 16380, 16380, 16380, 120, 120, 240, 224, 480, 960, 960, 2016, 2040, 2040, 124, 60, 60, 60, 60, 14396, 14396, 14396, 15420, 16376, 8184, 4080),
    (0, 248, 504, 504, 504, 1016, 1016, 1912, 1912, 3696, 3704, 7800, 7280, 7280, 14456, 14448, 30840, 32766, 32766, 32766, 120, 112, 120, 120, 112, 112),
    (0, 8184, 8184, 8184, 7680, 7168, 7168, 7168, 7168, 7168, 8160, 8184, 8184, 6268, 60, 60, 60, 60, 14396, 14396, 14396, 15420, 15420, 16376, 8184, 4080),
    (1984, 8176, 16376, 16380, 15420, 14396, 30780, 30720, 30720, 30720, 31200, 32760, 32760, 31868, 30780, 30780, 30780, 30780, 30780, 30780, 30780, 30780, 15420, 16376, 8184, 4080),
    (0, 16376, 16376, 16376, 120, 112, 112, 240, 240, 240, 224, 224, 480, 480, 480, 448, 448, 960, 960, 960, 896, 896, 1920, 1920, 1920, 1792),
    (1984, 8176, 16376, 15484, 15420, 30780, 30780, 30780, 30780, 14396, 15420, 8184, 4080, 8176, 15992, 15420, 30780, 30748, 30748, 30748, 30748, 30780, 15420, 16124, 8184, 4080),
    (1984, 8176, 16376, 16380, 15420, 30780, 30780, 30780, 30780, 30780, 30780, 30780, 15420, 15996, 16380, 8188, 828, 60, 60, 2108, 14396, 14396, 15420, 16376, 8184, 4080),
)
_TIME_ROWS = (
    (252, 508, 398, 390, 390, 390, 390, 390, 390, 390, 390, 390, 390, 398, 508, 252),
    (56, 120, 120, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24),
    (248, 508, 396, 396, 396, 12, 12, 28, 24, 56, 48, 96, 224, 192, 510, 510),
    (510, 510, 12, 28, 24, 48, 112, 124, 30, 14, 14, 390, 390, 462, 510, 252),
    (28, 28, 60, 60, 124, 108, 204, 204, 204, 396, 510, 1023, 12, 12, 12, 12),
    (254, 254, 192, 192, 192, 192, 252, 252, 14, 6, 6, 390, 454, 462, 254, 252),
    (252, 254, 454, 454, 384, 384, 508, 510, 454, 454, 454, 454, 454, 454, 254, 252),
    (508, 508, 28, 24, 24, 24, 56, 56, 48, 48, 48, 112, 112, 96, 96, 96),
    (252, 508, 398, 390, 390, 398, 460, 252, 508, 398, 390, 390, 390, 398, 460, 252),
    (252, 510, 398, 390, 390, 390, 390, 462, 510, 254, 6, 6, 390, 462, 510, 252),
)
_X_ROWS = (
    (99, 99, 102, 54, 62, 60, 28, 28, 60, 54, 38, 102, 99, 99, 0),
    (99, 51, 51, 50, 30, 30, 28, 28, 30, 54, 50, 51, 99, 99, 0),
)
_MULTIPLIER_ROWS = (
    (3, 7, 7, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 0),
    (62, 118, 99, 99, 7, 6, 6, 14, 12, 24, 24, 48, 126, 127, 0),
    (127, 127, 6, 14, 12, 24, 30, 15, 3, 3, 99, 99, 103, 62, 24),
    (14, 14, 30, 30, 54, 54, 102, 102, 70, 255, 255, 6, 6, 6, 0),
    (62, 62, 48, 48, 96, 124, 126, 7, 3, 3, 99, 99, 103, 62, 8),
)


def _bitmap(rows: tuple[int, ...], width: int) -> np.ndarray:
    shifts = np.arange(width - 1, -1, -1)
    return ((np.asarray(rows)[:, None] >> shifts) & 1).astype(bool)


def _tight(mask: np.ndarray) -> np.ndarray:
    ys, xs = np.nonzero(mask)
    return mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _horizontal_strokes(mask: np.ndarray) -> np.ndarray:
    return mask[..., 0] + np.count_nonzero(mask[..., 1:] & ~mask[..., :-1], axis=-1)


_SCORE_DIGITS = np.stack([_bitmap(rows, 17) for rows in _SCORE_ROWS])
_TIME_DIGITS = np.stack([_bitmap(rows, 11) for rows in _TIME_ROWS])
_TIME_STROKES = _horizontal_strokes(_TIME_DIGITS)
_SHIFTED_TIME_DIGITS = np.stack((
    np.pad(_TIME_DIGITS[:, :, 1:], ((0, 0), (0, 0), (0, 1))),
    _TIME_DIGITS,
    np.pad(_TIME_DIGITS[:, :, :-1], ((0, 0), (0, 0), (1, 0))),
)).reshape(30, 16, 11)
_MULTIPLIER_X = np.stack([_bitmap(rows, 7) for rows in _X_ROWS])
# x1 through x5 were captured. For larger single digits, compare with the
# same condensed typeface in the timer, rescaled to the observed glyph size.
_MULTIPLIER_DIGITS = tuple(
    [_tight(_bitmap(rows, width)) for rows, width in zip(_MULTIPLIER_ROWS, (3, 7, 7, 8, 7))]
    + [_tight(mask) for mask in _TIME_DIGITS[6:]]
)
_TIME_X = (1167, 1178, 1194, 1205, 1222, 1233, 1244)


def _white(bgr: np.ndarray, threshold: int = 171) -> np.ndarray:
    low = bgr.min(axis=2)
    return (low >= threshold) & (bgr.max(axis=2) - low <= 36)


def _match_scores(cell: np.ndarray, templates: np.ndarray) -> np.ndarray:
    overlap = np.count_nonzero(cell & templates, axis=(1, 2))
    return 2 * overlap / (cell.sum() + np.count_nonzero(templates, axis=(1, 2)))


def _best(scores: np.ndarray, minimum: float, margin: float) -> int | None:
    index = int(np.argmax(scores))
    runner_up = np.partition(scores, -2)[-2]
    if scores[index] >= minimum and scores[index] - runner_up >= margin:
        return index
    return None


def _score(frame: np.ndarray) -> int | None:
    # Score digits are right-aligned in 17-pixel cells. Match the entire cell
    # so numbers or other white artwork that touch its margins count against it.
    left = 1152
    strip = _white(frame[600:626, left:1254])
    matches = []
    for x in range(1237 - left, -1, -17):
        scores = _match_scores(strip[:, x:x + 17], _SCORE_DIGITS)
        matches.append((float(scores.max()), _best(scores, 0.79, 0.04)))

    digits = []
    for likelihood, digit in matches:
        if digit is None:
            # Keep an uncertain glyph from truncating the displayed value.
            if likelihood >= 0.65:
                return None
            break
        digits.append(digit)
    if not digits or (len(digits) > 1 and digits[-1] == 0):
        return None
    if any(digit is not None for _, digit in matches[len(digits) + 1:]):
        return None
    return int(''.join(map(str, reversed(digits))))


def _combo_at(frame: np.ndarray, threshold: int) -> tuple[bool, int | None]:
    left = 1233
    mask = _white(frame[558:573, left:1255], threshold)
    offsets = range(1235 - left, 1241 - left)
    # Subpixel rasterization changes the X as the adjacent digit gets wider.
    overlaps = [float(_match_scores(mask[:, x:x + 7], _MULTIPLIER_X).max()) for x in offsets]
    peak = int(np.argmax(overlaps))
    if overlaps[peak] < 0.83:
        return False, None
    # The X moves horizontally with the width of the following glyph.
    tail = mask[:, offsets[peak] + 8:]
    _, labels, stats, _ = cv2.connectedComponentsWithStats(tail.astype(np.uint8))
    glyphs = [i for i, (_, y, w, h, _) in enumerate(stats[1:], 1) if y <= 1 and h >= 13 and 3 <= w <= 9]
    if len(glyphs) != 1:
        return True, None
    glyph = _tight(labels == glyphs[0]).astype(np.float32)
    adjusted = [
        cv2.resize(glyph, ref.shape[::-1], interpolation=cv2.INTER_AREA)
        for ref in _MULTIPLIER_DIGITS
    ]
    scores = np.asarray([
        2 * (actual * ref).sum() / (actual.sum() + ref.sum())
        for actual, ref in zip(adjusted, _MULTIPLIER_DIGITS)
    ])
    digit = _best(scores, 0.82, 0.05)
    return True, None if digit is None else digit + 1


def _combo(frame: np.ndarray) -> tuple[bool, int | None]:
    seen, digit = _combo_at(frame, 171)
    if digit is not None:
        return seen, digit
    brighter_seen, digit = _combo_at(frame, 184)
    return seen or brighter_seen, digit


def _combo_bar(frame: np.ndarray) -> bool:
    # Its eight-pixel interior is brighter than both horizontal edges across
    # almost the whole strip. This also identifies countdowns when X is covered.
    bar = frame[[574, 580, 589], 1121:1256].astype(np.int16).mean(axis=2)
    interior = bar[1] - np.maximum(bar[0], bar[2])
    return bool(np.mean(interior >= 29) >= 0.7)


def _has_time_punctuation(mask: np.ndarray) -> bool:
    # The colon has two dots, the decimal point one. The digits' baselines and
    # glyph confidence also have to match when the background is bright.
    return bool(
        mask[5:8, 24:26].sum() >= 3
        and mask[13:16, 24:26].sum() >= 3
        and mask[13:16, 51:54].sum() >= 2
    )


def _time_digit(cell: np.ndarray) -> int | None:
    # The HUD's thin outline usually separates the fill from bright scenery.
    _, labels, stats, _ = cv2.connectedComponentsWithStats(cell.astype(np.uint8))
    candidates = [i for i, (_, y, _, h, _) in enumerate(stats[1:], 1) if y <= 1 and h >= 14]
    if not candidates:
        return None
    glyph = labels == max(candidates, key=lambda i: stats[i, cv2.CC_STAT_AREA])
    scores = _match_scores(glyph, _SHIFTED_TIME_DIGITS).reshape(3, 10).max(axis=0)
    # Counting horizontal strokes distinguishes a single tall hole in 0
    # from the two holes in 8 even if anti-aliasing moves their edges by a pixel.
    scores -= 0.24 * np.mean(np.abs(_TIME_STROKES - _horizontal_strokes(glyph)), axis=1)
    return _best(scores, 0.78, 0.041)


def _time_digits(masks: tuple[np.ndarray, ...], left: int) -> list[int] | None:
    reads = [set() for _ in _TIME_X]
    for mask in masks:
        if not _has_time_punctuation(mask):
            continue
        for x, values in zip(_TIME_X, reads):
            digit = _time_digit(mask[:, x - left:x - left + 11])
            if digit is not None:
                values.add(digit)
    if any(len(values) != 1 for values in reads):
        return None
    return [values.pop() for values in reads]


def _time(frame: np.ndarray) -> int | None:
    left = 1167
    strip = frame[641:657, left:1255]
    white_masks = tuple(_white(strip, level) for level in (160, 171, 184, 196))
    digits = _time_digits(white_masks, left)
    if digits is not None and digits[2] <= 5:
        return _milliseconds(digits)

    blue, green, red = strip.astype(np.int16).transpose(2, 0, 1)
    warm = (red - green >= 80) & (red - blue >= 60)
    warning_masks = tuple((red >= level) & warm for level in (150, 160))
    digits = _time_digits(warning_masks, left)
    if digits is not None and digits[2] <= 5:
        return _milliseconds(digits)
    return None


def _milliseconds(digits: list[int]) -> int:
    mm = 10 * digits[0] + digits[1]
    ss = 10 * digits[2] + digits[3]
    ms = 100 * digits[4] + 10 * digits[5] + digits[6]
    return 60_000 * mm + 1_000 * ss + ms


def read_hud(bgr: np.ndarray) -> Hud:
    """Return visible score, combo multiplier and remaining milliseconds.

    Supports the captured 1280x720 HUD layout. Each absent or ambiguous
    field is None. A countdown uses the combo strip in the Saloon layout.
    """
    if not isinstance(bgr, np.ndarray) or bgr.shape != (720, 1280, 3) or bgr.dtype != np.uint8:
        return Hud()
    has_combo, multiplier = _combo(bgr)
    time_ms = _time(bgr) if has_combo or _combo_bar(bgr) else None
    return Hud(_score(bgr), multiplier, time_ms)
