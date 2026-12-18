"""Read the minimap on the HDMI feed, including overlapping rooftop dots."""

import math

import cv2 as cv
import numpy as np

from . import kontrol, vej


def position(anchors, f, heading, estimate=None):
    if callable(anchors.get("m")):
        anchors = dict(anchors, m=anchors["m"](f))
    return vej.find(anchors, f, heading, estimate)


def red_dots(roi):
    b, g, r = cv.split(roi.astype(np.int16))
    mask = ((r - g > 46) & (r - b > 41) & (r > 91)).astype(np.uint8)
    return cv.connectedComponentsWithStats(mask)


def map_colors(f):
    roi = f[535:710, :310]
    b, g, r = cv.split(roi.astype(np.int16))
    mask = cv.inRange(roi, (0, 0, 116), (122, 115, 255))
    mask[(r - g < 58) | (b > g + 10)] = 0
    # The down arrow leaves a hole in the centre of rooftop dots.
    _, _, stats, centres = red_dots(roi)
    for (_, _, w, h, area), (x, y) in zip(stats[1:], centres[1:]):
        if 10 <= w <= 15 and 10 <= h <= 15 and 66 <= area <= 182:
            cv.circle(mask, (round(x), round(y)), 6, 255, -1)
    out = f.copy()
    out[535:710, :310][mask != 0] = (60, 65, 240)
    pink = (r > 153) & (r - g > 60) & (b > 102) & (b - g > 13) & (r - b > 36)
    out[535:710, :310][pink] = (155, 120, 213)
    return out


def clusters(f):
    points = kontrol.clusters(map_colors(f))
    _, labels, stats, centres = red_dots(f[539:660, 11:310])
    for i, (_, _, w, h, area) in enumerate(stats[1:], 1):
        if not (200 <= area < 328 and 13 <= min(w, h) <= 21 and 18 <= max(w, h) <= 26):
            continue
        # Split an elongated blob along its major axis, one radius in from each end.
        pixels = np.argwhere(labels == i)[:, ::-1]
        centre = centres[i]
        axis = np.linalg.eigh(np.cov(pixels.T))[1][:, 1]
        offsets = (pixels - centre) @ axis
        pair = [(round(float(x)) - 149, 125 - round(float(y)))
                for x, y in (centre + (offsets.min() + 6.4)*axis, centre + (offsets.max() - 6.4)*axis)]
        if math.dist(*pair) < 6 or any(abs(x) > 139 or not 11 < y < 115 for x, y in pair):
            continue
        near = [p for p in points if min(math.dist(p, q) for q in pair) < 6]
        if len(near) < 2:
            points = [p for p in points if p not in near] + pair
    return sorted(points)


def path_point(f):
    return kontrol.path_point(map_colors(f))
