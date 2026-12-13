"""Build the Advanced badge and scene references from local captures."""

from pathlib import Path
from lokale_filer import REFS

import cv2
import numpy as np

from adv_clock import _ASSETS, _badge_pixels
from market_clock import _scene_features


def build():
    root = REFS / 'timing_live'
    gold = cv2.imread(str(root / '033816_advanced' / 'g5.png'))
    bronze = cv2.imread(str(root / 'advancedStage1.png'))
    points, descriptors = _scene_features(gold)
    # Exclude the area occupied by the avatar in the reference scene.
    use = (points[:, 0] < 222) | (points[:, 0] > 315)
    _ASSETS.parent.mkdir(parents=True, exist_ok=True)
    with _ASSETS.open('xb') as target:
        np.savez_compressed(target, badges=np.asarray([_badge_pixels(gold), _badge_pixels(bronze)]),
                        scene_points=points[use], scene_descriptors=descriptors[use])


if __name__ == "__main__":
    build()
