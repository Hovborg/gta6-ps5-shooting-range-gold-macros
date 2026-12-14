"""Hunting Master input timing and local run log."""
import json

import cv2 as cv
import numpy as np

from frames import BASE, ms
from lokale_filer import guard as check_stop, guarded_wait
from session import Session


def guard():
    check_stop()
    if (BASE / 'STOP-HUNTING').exists():
        raise KeyboardInterrupt


def wait(seconds):
    guarded_wait(seconds, guard)


def movement(dx, dy):
    # Corresponds to the normal camera in the 3-Point Advanced gold run.
    dx = 0 if abs(dx) < 3 else dx
    dy = 0 if abs(dy) < 3 else 2.32 * dy
    length = np.hypot(dx, dy)
    if length < 1:
        return 0., 0., 0.
    if length < 73:
        duration = .100
        radius = max(.30, .9 * (length / 87) ** .306)
    elif length < 115:
        duration = .128
        radius = min(.955, .924 * (length / 112) ** .30)
    else:
        duration = min(.284, .127 + (length - 110) * .000538)
        radius = .935
    return float(dx * radius / length), float(dy * radius / length), float(duration)


def stick_tick(p, c, dx, dy):
    x, y, duration = movement(dx, dy)
    if not duration:
        return
    c.guard()
    p.stick('right', x, y)
    try:
        wait(duration)
    finally:
        p.stick('right', 0., 0.)
    wait(.171)


class Record(Session):
    def __init__(self):
        super().__init__('huntMasterPlay')
        self.began = ms()
        self.inputs = []

    def guard(self):
        guard()

    def save(self):
        Session.saw_start = 'go' in self.pics
        self.dir.mkdir(parents=True, exist_ok=False)
        data = dict(events=self.events, inputs=self.inputs, start_ms=self.start - self.began)
        (self.dir / 'status.json').write_text(json.dumps(data, default=float), encoding='utf-8')
        for key, frame in self.pics.items():
            step = key.startswith('h') and key[1:].isdigit()
            dest = self.dir / (key + ('.jpg' if step else '.png'))
            params = [cv.IMWRITE_JPEG_QUALITY, 91] if step else [cv.IMWRITE_PNG_COMPRESSION, 1]
            if not cv.imwrite(str(dest), frame.bgr, params):
                raise OSError(dest)
        print('saved', self.dir.name, len(self.events), 'events', len(self.inputs), 'inputs', flush=True)


class Controller:
    def __init__(self, live, record):
        self.live = live
        self.record = record
        self.engaged = False

    def frame(self):
        return self.live.frame()

    def playing(self):
        return self.live.playing()

    def send(self, operation, *args):
        guard()
        self.engaged = True
        self.record.inputs.append([round(ms() - self.record.began, 2), operation, *args])
        getattr(self.live, operation)(*args)

    def press(self, button):
        self.send('press', button)

    def release(self, button):
        self.send('release', button)

    def tap(self, button, duration=.08):
        if button in ('cross', 'options'):
            guard()
            self.engaged = True
            self.record.inputs.append([round(ms() - self.record.began, 2), 'press', button])
            self.live.tap(button, duration)
            self.record.inputs.append([round(ms() - self.record.began, 2), 'release', button])
            return
        self.press(button)
        try:
            wait(duration)
        finally:
            self.release(button)

    def stick(self, which, x, y):
        self.send('stick', which, float(x), float(y))

    def release_all(self):
        if self.engaged:
            self.live.release_all()
            self.engaged = False
            self.record.inputs.append([round(ms() - self.record.began, 2), 'release_all'])
