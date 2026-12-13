"""Build Market scene and HUD references from the archived screenshots."""

from pathlib import Path
from lokale_filer import REFS

import cv2
import numpy as np

from market_clock import _CLOCK_ROWS, _FONT, _SAMPLES, _encode, _glyphs, _scene_features, _whites

ARCHIVE = REFS / 'ranch'
CHAR_SAMPLES = ('r1a r1b r1c r1d r1e r1f r1g r1h r1i r2e r2g r2j r3_2 r3d '
                'r5_3 r5center r6_4 r6c_1 r7b_7 r8c_3').split()
SCENE_SAMPLES = 'r1f r1i r3_3 r5_4 r6c_0 r7a_1 r7b_2 r8a_3 r8a_5 r5a r6_2 r8b_3'.split()


def image(name):
    return cv2.imread(str(ARCHIVE / f'{name}.png'))


def build():
    ground_truth = dict(line.split() for line in (ARCHIVE / 'ground_truth.txt').read_text().splitlines())
    arrays = {'scene_count': len(SCENE_SAMPLES)}
    labels = []
    for index, (row, label_row, earliest, expiry) in enumerate(_CLOCK_ROWS):
        glyph_masks = {symbol: set() for symbol in _FONT}
        for name in CHAR_SAMPLES:
            elapsed = ground_truth[name]
            if not earliest <= int(elapsed) < expiry:
                continue
            glyphs = _glyphs(image(name), row)
            for char, glyph in zip(f'00:{elapsed[:2]}.{elapsed[2:]}', glyphs):
                for offset in (-1, 0, 1):
                    glyph_masks[char].add(_encode(glyph, offset).to_bytes(32, 'big'))
        for j, char in enumerate(_FONT):
            masks = b''.join(sorted(glyph_masks[char]))
            arrays[f'g{index}_{j}'] = np.frombuffer(masks, dtype=np.uint8).reshape((-1, 32))
        labels.append(_whites(image(('r1a', 'r1f')[index])[label_row:label_row+22, 1120:1212]))
    arrays['hud'] = np.asarray(labels)
    for i, name in enumerate(SCENE_SAMPLES):
        arrays[f'p{i}'], arrays[f'd{i}'] = _scene_features(image(name))
    _SAMPLES.parent.mkdir(parents=True, exist_ok=True)
    with _SAMPLES.open('xb') as target:
        np.savez_compressed(target, **arrays)


if __name__ == "__main__":
    build()
