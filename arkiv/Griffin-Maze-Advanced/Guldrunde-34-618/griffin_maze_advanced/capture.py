"""External HDMI frames for this course. PsConnector handles the controller."""
import os

import cv2 as cv
import numpy as np

from .bro import NoView, idle
from .gl import Kamera, Spil, now


def capture_index():
    value = os.environ.get("GTA6_CAPTURE_INDEX", "")
    if not value.isascii() or not value.isdecimal() or len(value) > 3:
        raise ValueError("Set GTA6_CAPTURE_INDEX to the DirectShow index of the HDMI capture device")
    return int(value)


class HDMI(Kamera):
    """Read continuously, even when the controller is busy. Keep one RGB buffer."""

    def __init__(self, index):
        super().__init__(None)
        self.index = index

    def _laes(self):
        device = None
        try:
            device = cv.VideoCapture(self.index, cv.CAP_DSHOW)
            if not device.isOpened():
                raise NoView("Cannot open the selected DirectShow device")
            device.set(cv.CAP_PROP_FRAME_WIDTH, 1920)
            device.set(cv.CAP_PROP_FRAME_HEIGHT, 1080)
            device.set(cv.CAP_PROP_FPS, 60)
            if not 59 <= device.get(cv.CAP_PROP_FPS) <= 61:
                raise NoView("Set the HDMI source to 1080p60")
            while not self.slut.is_set():
                ok, source = device.read()
                stamp = now()
                if not ok or source is None or source.shape != (1080, 1920, 3) or source.dtype != np.uint8:
                    raise NoView("Lost the 1920 × 1080 colour feed")
                # Preserve the white pickup lettering beside each pink marker.
                frame = cv.resize(source, (1280, 720), interpolation=cv.INTER_CUBIC)
                rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB).tobytes()
                if self.sidst and rgb == self.sidst[2]:
                    continue
                with self.cond:
                    self.n += 1
                    self.sidst = stamp, self.n, rgb
                    self.cond.notify_all()
        except BaseException as exc:  # noqa: BLE001 - re-raised on the input thread by Kamera.ny or Spil.check
            with self.cond:
                self.fejl = exc
                self.cond.notify_all()
        finally:
            if device is not None:
                device.release()


class Round(Spil):
    def __init__(self, client, refs):
        super().__init__(client, refs)
        self.kam = HDMI(capture_index())
        self.on_course = False

    def __enter__(self):
        # Do not call the viewer's size() here. It can fetch a Remote Play frame.
        idle(self.pad)
        self.kam.traad.start()
        try:
            self.kam.ny(efter_n=3, timeout=9.)
            self.start = now()
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def check(self):
        super().check()
        if self.kam.sidst is None or now() - self.kam.sidst[0] > .15:
            raise NoView("HDMI feed stalled")

    def billede(self, efter=0.):
        f = super().billede(efter)
        if self.on_course and (f[::14, ::14].max() < 32 or self.refs.paused(f)):
            raise NoView("Unexpected screen change during Maze Advanced")
        return f

    def til(self, t, send=False):
        while t - now() > .014:
            self.sov(.009)
        super().til(t, send)
