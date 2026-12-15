"""Play one Alien challenge on a fixed clock, checking the menu and start first."""
import time

import lokale_filer as local
from arcade_score import read_hud
from frames import capture
from ui import contrast, game_image, normscore


def matches(region, reference):
    a, b = contrast(region), contrast(reference)
    return min(a.std(), b.std()) > 1 and normscore(a, b) > .84


class UnreadableClock(ValueError):
    """A score is visible but the timer digits are ambiguous."""


class Screens:
    def __init__(self, data, level):
        self.level = level
        folder = data / "timing_live" / "alien"
        self.menu = game_image(folder / f"{level.lower()}-map.png")
        self.label = game_image(folder / f"{level.lower()}-hud.jpg")[516:543, 1118:1214]
        if self.label.std() < 5:
            raise ValueError("Missing Bullseyes label in the Alien HUD reference.")

    def title(self, gray):
        return matches(gray[111:141, 1050:1259], self.menu[111:141, 1050:1259])

    def require_map(self, frame):
        g = frame.gray
        if not (self.title(g) and g[147:183, 105:183].mean() > 160
                and g[170:200, 1040:1090].mean() < 125
                and matches(g[143:188, 21:183], self.menu[143:188, 21:183])
                and matches(g[169:200, 1094:1246], self.menu[169:200, 1094:1246])):
            raise ValueError(f"Pause Alien {self.level} with Map highlighted.")

    def require_restart(self, frame):
        g = frame.gray
        # Highlighting Restart inverts the text on the right, but leaves the title unchanged.
        if not (self.title(g) and g[170:200, 1040:1090].mean() > 160
                and g[147:183, 105:183].mean() < 125
                and matches(g[169:200, 1094:1246], 255 - self.menu[169:200, 1094:1246])):
            raise ValueError("Restart Challenge is not highlighted.")

    def require_transition(self, frame):
        # During the fade the timer can still be hidden. Reject a stuck menu
        # or a previous round already in progress before moving the stick.
        hud = read_hud(frame.bgr)
        if (self.title(frame.gray) or hud.score not in (None, 0)
                or hud.time_ms not in (None, self.start_time)):
            raise ValueError("Alien did not leave the menu for a new round.")

    @property
    def start_time(self):
        return {"Beginner": 70000, "Intermediate": 75000, "Advanced": 120000, "Master": 90000}[self.level]

    def require_countdown(self, frame):
        hud = read_hud(frame.bgr)
        if hud.score != 0 or hud.time_ms != self.start_time:
            raise ValueError(f"Expected a fresh Alien {self.level} countdown.")

    def require_hud(self, frame):
        if (not matches(frame.gray[516:543, 1118:1214], self.label)
                or read_hud(frame.bgr).score != 0):
            raise ValueError("Expected the Alien HUD with zero points.")

    def require_active(self, frame):
        hud = read_hud(frame.bgr)
        if self.title(frame.gray) or hud.score is None:
            raise ValueError("Expected the Alien score panel.")
        if hud.time_ms is None:
            raise UnreadableClock("Cannot read the Alien clock.")
        if not 0 < hud.time_ms < self.start_time:
            raise ValueError("Expected an active Alien round with a running clock.")


def check_frame(pad, previous, check):
    def fresh(last):
        frame = capture(pad)
        if frame.key == last.key:
            raise ValueError("Alien video frame did not change.")
        return frame

    current = fresh(previous)
    try:
        check(current)
    except UnreadableClock:
        # A single extra reading fits before the next input. Keep the same deadlines.
        local.guarded_wait(.05, local.guard)
        current = fresh(current)
        check(current)
    return current


def expand(events):
    """Keep simultaneous events in their recorded order. Taps use seconds."""
    steps = []
    for at, action, key, *values in events:
        if action == "tap":
            duration, = values
            steps.extend([(at, "press", key), (at + round(duration * 1000), "release", key)])
        else:
            steps.append((at, action, key, *values))
    return sorted(steps, key=lambda row: row[0])


def wait_until(deadline):
    # Leave the last 0.6 ms to the monotonic clock, as in the recorded run.
    while (remaining := deadline - time.perf_counter_ns()) > 600_000:
        local.guard()
        time.sleep(min(.015, (remaining - 600_000) / 1e9))
    while time.perf_counter_ns() < deadline:
        pass


def play(pad, screens, events):
    steps = expand(events)
    dispatch = {"press": pad.press, "release": pad.release, "stick": pad.stick}
    checks = {390: screens.require_restart, 2850: screens.require_transition,
              4050: screens.require_countdown, 7500: screens.require_hud}
    # Advanced pauses twice, Master once. Check the game before Options, Map before the
    # next segment holds L2, and the score panel before moving the stick.
    toggles = [at for at, op, key, *_ in steps if (op, key) == ("press", "options")]
    for pause, resume in zip(toggles[::2], toggles[1::2], strict=True):
        checks[pause - 500] = screens.require_active
        checks[resume - 440] = screens.require_map
        checks[resume + 1160] = screens.require_active
    steps.extend((at, "check") for at in checks)
    steps.sort(key=lambda row: row[0])
    first = capture(pad)
    screens.require_map(first)
    local.guarded_wait(.18, local.guard)
    current = capture(pad)
    if first.key == current.key:
        raise ValueError("No fresh Alien pause frame.")
    screens.require_map(current)
    zero = time.perf_counter_ns()
    try:
        for at, action, *args in steps:
            deadline = zero + round(at * 1e6)
            wait_until(deadline)
            local.guard()
            if time.perf_counter_ns() - deadline > 35_000_000:
                raise TimeoutError("Alien playback is more than 35 ms late.")
            if action == "check":
                current = check_frame(pad, current, checks[at])
            else:
                dispatch[action](*args)
    finally:
        pad.release_all()
    return True
