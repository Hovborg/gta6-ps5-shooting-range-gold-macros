"""Kontrollér gemte billeder fra Market i GTA VI. Kun offline, ingen controller."""
from pathlib import Path
import cv2 as cv
import numpy as np

from lokale_filer import REFS
HERE = REFS / 'ranch'
cv.setNumThreads(1)


def read(name):
    img = cv.imread(str(HERE / (name + ".png")))
    if img is None or img.shape != (720, 1280, 3):
        raise ValueError(f"Uventet format i {name}")
    return img


def similarity(image, template):
    result = cv.matchTemplate(image, template, cv.TM_CCOEFF_NORMED)
    return float(cv.minMaxLoc(result)[1])


def green_letters(image):
    b, g, r = cv.split(image.astype(np.float32))
    channel = (g - .5*b - .5*r) / np.maximum(25, (r+g+b)/3)
    return cv.resize(np.clip(channel, -.05, .29), None, fx=.5, fy=.5, interpolation=cv.INTER_AREA)


def market_templates():
    timer = cv.cvtColor(read("r3_2"), cv.COLOR_BGR2GRAY)[556:588,1125:1211]
    signs = []
    for key, x1, y1, x2, y2 in [
        ("r3_2", 728, 191, 1056, 261),
        ("r2d", 507, 188, 660, 259),
        ("frit", 326, 179, 579, 226),
    ]:
        letters = green_letters(read(key)[y1:y2,x1:x2])
        for scale in [.81,.91,1.,1.09]:
            signs.append(cv.resize(letters, None, fx=scale, fy=scale))
    return timer, signs


def check(frame, templates):
    if frame is None or frame.shape != (720, 1280, 3):
        return False, False
    timer, signs = templates
    game_label = cv.cvtColor(frame[553:591,1122:1214], cv.COLOR_BGR2GRAY)
    banner = green_letters(frame[10:380])
    return similarity(game_label, timer) > .88, any(similarity(banner, t) > .73 for t in signs)


if __name__ == "__main__":
    templates = market_templates()
    files = sorted(HERE.glob("*.png"))
    evidence = {f.stem:check(read(f.stem), templates) for f in files}
    outside = {"pause-aktiv","pause-marked","market-menu","market-foer",
               "intermediate-foer","intermediate-maal","intermediate-start"}
    outside.update(k for k in evidence if k.startswith(("r4_", "r9_")))
    assert len(outside) == 25
    assert not any(all(evidence[k]) for k in outside)
    assert evidence["r9_0"] == (True, False)
    assert all(all(evidence[k]) for k in ["r7a_0", "r8a_0", "r8b_4"])
    assert check(None, templates) == (False, False)
    assert check(np.zeros((360,640,3), np.uint8), templates) == (False, False)
    print(f"{len(evidence)} billeder, {len(outside)} kendte fejlbilleder afvist, "
          f"{sum(all(x) for x in evidence.values())} med både skilt og aktiv tæller.")
    print("Samme billedserie som ved udviklingen. Ingen ny prøve i spillet.")
