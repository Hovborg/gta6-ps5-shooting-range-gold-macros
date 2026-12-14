"""Skil egne billeddata, kode, afprøvning og en eventuel liveforbindelse ad."""
from contextlib import contextmanager
import ctypes
import hashlib
from pathlib import Path
import sys
import time
import types

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "lokalt" / "runder"
REFS = ROOT / "lokalt" / "work"
BASE = REFS / "timing_live"
MENU_KEYS = ("up", "down", "left", "right", "cross", "circle", "l1", "r1", "options")
CLIENT_SHA256 = "5b9176034dc903f2f557807f7330749c7e777feb73d9ae7e1470dbef983301f1"
_client = None
_probe = None
_stopped = False


class OfflineStop(Exception):
    """Prøven er nået til det første input, før der sendes noget."""


def configure(refs, client=None, picture=None):
    global REFS, BASE, _probe, _client, _stopped
    _stopped = False
    REFS = refs.resolve()
    BASE = REFS / "timing_live"
    _probe = picture
    _client = None
    if client:
        if picture or sys.platform != "win32" or not __debug__:
            raise ValueError("Live kræver Windows, normale Python-kontroller og intet prøvebillede.")
        code = client.read_bytes()
        if hashlib.sha256(code).hexdigest() != CLIENT_SHA256:
            raise ValueError("Forkert psconnector.py. Brug Windows-udgaven v0.0.1-dev.2.")
        module = types.ModuleType("psconnector")
        exec(compile(code, "psconnector.py", "exec"), module.__dict__)
        _client = module.PS


def guard():
    global _stopped
    if (_stopped or (BASE / "STOP").exists() or (ROOT / "STOP").exists() or
            (sys.platform == "win32" and ctypes.windll.user32.GetAsyncKeyState(0x78) & 0x8000)):
        _stopped = True
        raise KeyboardInterrupt


def guarded_wait(seconds, check):
    """Keep long pauses interruptible without adding check time to the delay."""
    deadline = time.monotonic() + seconds
    while True:
        check()
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return
        time.sleep(min(.025, remaining))


class Still:
    """Et enkelt stillbillede. Ingen socket og ingen kommandoer til en controller."""
    def __init__(self, path):
        import cv2
        image = cv2.imread(str(path))
        if image is None or image.shape != (720, 1280, 3):
            raise ValueError("Prøvebilledet skal være 1280 × 720.")
        self.rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB).tobytes()

    def frame(self):
        return 1280, 720, self.rgb

    def playing(self):
        return False

    def tap(self, *args):
        if args[0] == "options":
            raise ValueError("Ingen genkendt startmenu.")
        raise OfflineStop(f"Første foreslåede input {args}. Intet sendt.")

    press = release = stick = tap

    def release_all(self):
        pass


class Guarded:
    def __init__(self, ps):
        self.ps = ps
        self.touched = False
        self.started = False

    def playing(self):
        return self.ps.playing()

    def frame(self):
        guard()
        return self.ps.frame()

    def send(self, operation, *args):
        if sys.exception() is not None:
            return
        guard()
        self.touched = True
        return operation(*args)

    def press(self, *args):
        return self.send(self.ps.press, *args)

    def tap(self, *args):
        if args[0] == "options" and not self.started:
            raise ValueError("Ingen bekræftet start. Pause annulleret.")
        if sys.exception() is None:
            self.send(self.ps.tap, *args)
            if args[0] in ("cross", "l1"):
                self.started = True

    def menu(self, key):
        """One explicit agent menu action. Macro cleanup still goes through tap()."""
        if key not in MENU_KEYS:
            raise ValueError("Unknown menu key.")
        self.send(self.ps.tap, key, .08)

    def stick(self, *args):
        return self.send(self.ps.stick, *args)

    def release(self, *args):
        return self.ps.release(*args)

    def release_all(self):
        if self.touched:
            self.ps.release_all()
            self.touched = False


@contextmanager
def viewer():
    guard()
    if _probe is not None:
        yield Still(_probe)
    elif _client is None:
        raise OfflineStop("Startkoden nåede frem til forbindelsen. Intet sendt.")
    else:
        with _client(host="127.0.0.1", port=8650, timeout=1.5) as ps:
            if ps.playing():
                raise RuntimeError("PsConnector afspiller allerede en makro.")
            pad = Guarded(ps)
            try:
                yield pad
            finally:
                pad.release_all()
