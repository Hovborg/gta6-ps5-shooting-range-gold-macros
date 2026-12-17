"""Project the Saloon facade between the calibrated view and the current camera."""
import numpy as np


K = 719.


class Model:
    """Kameraet sidder paa en arm om figuren; facaden er planet n * X = 1."""

    def __init__(self, F=925.7, h0=.0424, o=(-.0448, .0026, .2233), plan=(-.0189, .3015)):
        self.F, self.h0, self.o = F, h0, np.array(o, float)
        self.n = np.array([plan[0], plan[1], 1.])
        self.K = np.array([[F, 0, 640], [0, F, 360], [0, 0, 1.]])
        self.Ki = np.linalg.inv(self.K)

    def H(self, v):
        """Homografi fra hjem-billedet til billedet i vinklen v."""
        yaw, a, b = v[0], self.h0, self.h0 + v[1]
        A = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
        B = np.array([[1, 0, 0], [0, np.cos(b), np.sin(b)], [0, -np.sin(b), np.cos(b)]])
        ry = np.array([[np.cos(yaw), 0, np.sin(yaw)], [0, 1, 0], [-np.sin(yaw), 0, np.cos(yaw)]])
        R = A.T @ ry @ B
        t = self.o - R @ self.o
        return self.K @ R.T @ (np.eye(3) - np.outer(t, self.n)) @ self.Ki

    def skaerm(self, p, v):
        q = self.H(v) @ np.array([p[0], p[1], 1.])
        return q[0] / q[2], q[1] / q[2]

    def hjem(self, p, v):
        """Skaermpunkt i vinklen v -> punkt i hjem-billedet"""
        q = np.linalg.solve(self.H(v), np.array([p[0], p[1], 1.]))
        return q[0] / q[2], q[1] / q[2]

    def sigt_paa(self, p, v):
        """Vinklen, der saetter hjem-punktet p i sigtet, startende fra v."""
        v = list(v)
        for _ in range(5):
            x, y = self.skaerm(p, v)
            v = [v[0] + (x - 640) / K, v[1] + (y - 360) / K]
        return v


VINDUE = (160, 60, 1060, 450)
KROP = [(230, 205, 570, 720), (0, 0, 240, 60), (1140, 0, 1280, 70), (0, 530, 320, 720)]


def braet(v):
    """Venstre kant af det naere braet til hoejre (skaerm-x) i vinklen v."""
    return 1030 - .85 * v[0] * K
