"""Zombie camera and occlusion masks in the 1280 by 720 view."""
from .facade import Model

V0 = (931.1, -.1106, (-.0166, .0126, -.4672), (.141, -.4813))
K = 1366.
VINDUE = (0, 6, 1280, 470)
KROP = [(60, 225, 500, 720), (1080, 440, 1280, 720), (1170, 0, 1280, 80), (0, 0, 210, 40)]


def braet(v):
    return 1290.


class ZModel(Model):
    def __init__(self):
        super().__init__(*V0)

    def sigt_paa(self, p, v):
        """Vinklen, der saetter hjem-punktet p i sigtet, startende fra v."""
        v = list(v)
        for _ in range(5):
            x, y = self.skaerm(p, v)
            v = [v[0] + (x - 640) / K, v[1] + (y - 360) / K]
        return v
