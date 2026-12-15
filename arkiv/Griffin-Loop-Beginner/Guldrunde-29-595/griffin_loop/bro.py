"""One serialized 720p connection with no image files written."""
import json
import threading
import time
import cv2 as cv
import numpy as np
from lokale_filer import guard as signal_check


def idle(pad):
    data = pad.call(macro_status=True)
    if not data.startswith("ok "):
        raise NoView("Unknown playback status")
    status = json.loads(data[3:])
    if pad.playing() or any(status.get(k) for k in ("running","scheduled","stopping","winding_down")):
        raise NoView("Another macro is active")


class NoView(RuntimeError):
    """No trusted picture. Never infer course state or a retry from this."""


class Direct:
    """Serialize access to the verified local viewer. Stop only our own segment."""
    def __init__(self, pad):
        self.pad = pad
        self.lock = threading.Lock()
        self.own_tape = False
        self.held = set()
        self.moving = set()
        self.stopped = threading.Event()

    def __getattr__(self, key):
        if key not in {"frame","size","call","playing","press","release","stick",
                       "play","stop"}:
            raise AttributeError(key)
        def invoke(*args, **kw):
            with self.lock:
                cleanup = key in ("stop","release") or (
                    key=="stick" and args[1:]==(0,0))
                if not cleanup:
                    if self.stopped.is_set():
                        raise KeyboardInterrupt("Stop")
                    try:
                        signal_check()
                    except KeyboardInterrupt:
                        self.stopped.set()
                        raise
                if key=="call" and (args or kw!={"macro_status":True}):
                    raise ValueError("Kun makrostatus")
                if key == "play" and kw.get("wait") is not False:
                    raise ValueError("Only asynchronous playback is supported")
                if key == "stop" and not self.own_tape:
                    return
                if key == "press":
                    self.held.add(args[0])
                elif key == "stick" and not cleanup:
                    self.moving.add(args[0])
                try:
                    result = getattr(self.pad, key)(*args, **kw)
                except OSError as exc:
                    if key == "play":
                        raise NoView("Playback unconfirmed. Check the viewer before retrying.") from exc
                    raise
                # A rejected request never gives us ownership of another recording.
                if key == "play":
                    self.own_tape = True
                elif key == "stop":
                    self.own_tape = False
                elif key == "release":
                    self.held.discard(args[0])
                elif key == "stick" and cleanup:
                    self.moving.discard(args[0])
                return result
        return invoke

    def close(self):
        try:
            if self.own_tape:
                self.stop()
        finally:
            for key in tuple(self.held):
                self.release(key)
            for side in tuple(self.moving):
                self.stick(side, 0, 0)


class Stream:
    """A single latest RGB buffer. No file conversion or image analysis under the pad lock."""
    def __init__(self, pad):
        self.pad = pad
        self.done = threading.Event()
        self.ready = threading.Condition()
        self.latest = None
        self.failed = None
        self.count = 0
        self.quiet_until = 0.
        self.reader = threading.Thread(target=self.read, daemon=True)

    def read(self):
        try:
            while not self.done.is_set():
                start = time.perf_counter()
                if start < self.quiet_until:
                    self.done.wait(min(.016, self.quiet_until-start))
                    continue
                w, h, raw = self.pad.frame()
                if (w, h) != (1280,720) or len(raw) != 1280*720*3:
                    raise NoView("Kræver 720p")
                if not self.latest or raw != self.latest[1]:
                    with self.ready:
                        self.latest = (start, raw)
                        self.count += 1
                        self.ready.notify_all()
                self.done.wait(max(.003, start+1/30-time.perf_counter()))
        except BaseException as exc:
            with self.ready:
                self.failed = exc
                self.ready.notify_all()

    def get(self, after, timeout=.85):
        end = max(time.perf_counter(), after) + timeout
        with self.ready:
            while True:
                signal_check()
                if self.failed:
                    raise self.failed
                t = time.perf_counter()
                if self.latest and self.latest[0] > max(after, t-.105):
                    stamp, raw = self.latest
                    break
                if t >= end:
                    raise NoView("Billedet er frosset eller for gammelt")
                self.ready.wait(.012)
        rgb = np.frombuffer(raw, np.uint8).reshape(720,1280,3)
        return stamp, cv.cvtColor(rgb, cv.COLOR_RGB2BGR)


class Live:
    now = staticmethod(time.perf_counter)

    def __init__(self, pad, legs):
        self.pad = Direct(pad)
        self.legs = legs
        self.stream = Stream(self.pad)
        self.start = self.now()
        self.last = 0.
        self.events = []
        self.result = {}

    def log(self, *row):
        self.events.append([round(1000*(self.now()-self.start), 2), *row])

    def check(self):
        signal_check()
        if self.stream.failed:
            raise self.stream.failed

    def sleep(self, seconds):
        end = self.now() + seconds
        while True:
            self.check()
            delay = end-self.now()
            if delay <= 0:
                return
            time.sleep(min(delay, .007))

    def frame(self, after=0.):
        self.last, f = self.stream.get(max(after, self.last))
        return f

    def mark(self, tag, f):
        self.log("frame", tag, round((self.last-self.start)*1000, 1))

    def button(self, key, down):
        if key not in {"options","right","cross","l1","l2","r2"}:
            raise ValueError(key)
        self.check()
        (self.pad.press if down else self.pad.release)(key)
        self.log(("+" if down else "-")+key)

    def pulse(self, key, seconds, x=0., y=0.):
        if not (.045 <= seconds <= 1.05 and max(abs(x),abs(y)) <= 1):
            raise ValueError("Ugyldig impuls")
        motion = key in ("camera","step")
        side = "right" if key == "camera" else "left"
        if motion and seconds > .49:
            raise ValueError("For langt skridt")
        # No frame request from this worker can delay the timed return to neutral.
        self.stream.quiet_until = self.now()+seconds+.035
        try:
            self.check()
            if motion:
                self.pad.stick(side,x,y)
                self.log(side,x,y)
            else:
                self.button(key,True)
            start = self.now()
            self.stream.quiet_until = start+seconds+.035
            try:
                self.sleep(seconds)
            finally:
                if motion:
                    self.pad.stick(side,0,0)
                    self.log(side,0,0)
                else:
                    self.button(key,False)
        finally:
            self.stream.quiet_until = 0.
        if self.now()-start > seconds+.055:
            self.log("delayed",key,round((self.now()-start)*1000))
        return self.now()

    def leg(self, site):
        part = self.legs[site]
        self.check()
        idle(self.pad)
        self.log("leg",site,part.path.name)
        start = self.now()
        seen = False
        playing = True
        try:
            self.pad.play(part.path,wait=False)
            while True:
                self.check()
                elapsed = self.now()-start
                if elapsed > part.seconds+.32:
                    raise NoView("Løb overskred båndets længde")
                if self.pad.playing():
                    seen = True
                elif seen or elapsed > .09:
                    self.pad.own_tape = False
                    playing = False
                    break
                latest = self.stream.latest
                if latest is None or self.now() - latest[0] > .85:
                    raise NoView("Video stopped during playback")
                self.sleep(.014 if elapsed > part.seconds-.08 else .043)
            elapsed = self.now()-start
            self.log("elapsed",site,round(elapsed*1000),seen)
            if not seen or not part.seconds-.055 <= elapsed <= part.seconds+.175:
                raise NoView("Ubekræftet løbestrækning")
            idle(self.pad)
            return start
        finally:
            if playing:
                self.pad.stop()

    def __enter__(self):
        if self.pad.size() != (1280,720):
            raise NoView("Kræver 720p")
        idle(self.pad)
        self.stream.reader.start()
        return self

    def __exit__(self, kind, value, tb):
        self.stream.done.set()
        try:
            self.pad.close()
        finally:
            self.stream.reader.join(1.7)
