"""Read the player's 720p frames from the configured data directory."""
from functools import lru_cache

import cv2 as cv
import lokale_filer as local


@lru_cache(maxsize=48)
def image(name, *, optional=False, mono=False):
    if name in ("restart.png", "start.jpg"):
        name = "intermediate-" + name
    path = local.REFS / "griffin" / "loop" / name
    if optional and not path.is_file():
        return None
    frame = cv.imread(str(path), cv.IMREAD_GRAYSCALE if mono else cv.IMREAD_COLOR)
    if frame is None or frame.shape[:2] != (720, 1280):
        raise ValueError(f"Expected a 1280 × 720 frame in {name}")
    if cv.meanStdDev(frame)[1].max() < 3:
        raise ValueError(f"Blank reference image in {name}")
    return frame


def gray(im):
    return cv.cvtColor(im,cv.COLOR_BGR2GRAY)

def match(im, ref, box):
    x,y,a,b=box
    return float(cv.matchTemplate(gray(im[y:b,x:a]),gray(ref[y:b,x:a]),cv.TM_CCOEFF_NORMED)[0,0])
