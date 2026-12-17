"""Map the shotgun view onto the same backdrop used for the rifle."""
import math

import numpy as np

from . import zkant
from .zbane import K, ZModel

PAR = (839.3, (-.0224, .0325, -.4289))          # braendvidde, kameraets plads paa armen


class HModel(ZModel):
    def __init__(self, F2=PAR[0], o2=PAR[1]):
        super().__init__()
        self.K2 = np.array([[F2, 0, 640], [0, F2, 360], [0, 0, 1.]])
        self.o2 = self.o if o2 is None else np.array(o2, float)

    def H(self, v):
        yaw, a, b = v[0], self.h0, self.h0 + v[1]
        A = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
        B = np.array([[1, 0, 0], [0, np.cos(b), np.sin(b)], [0, -np.sin(b), np.cos(b)]])
        ry = np.array([[np.cos(yaw), 0, np.sin(yaw)], [0, 1, 0], [-np.sin(yaw), 0, np.cos(yaw)]])
        R = A.T @ ry @ B
        t = self.o - R @ self.o2
        return self.K2 @ R.T @ (np.eye(3) - np.outer(t, self.n)) @ self.Ki


class ShotgunView:
    def __init__(self, base):
        self.base = base

    def vinkel(self, f, M, gaet=None):
        if gaet is not None:
            v, score = zkant.KantVinkel.vinkel(self.base, f, M, gaet)
            if v is not None and score >= 34 and math.hypot(v[0] - gaet[0], v[1] - gaet[1]) * K < 70:
                return v, score
        return self.base.vinkel(f, M, gaet, sikker=43, nok=38)
