"""One attempt in Story Mode. Start from the highlighted Intermediate restart."""
from .bro import Live, NoView
from .felt import prepare_fields, board_patterns, edge_fields, side7
from .hjul import gauge, refs as digits
from .kontrol import References as Visuals, north
from .poster import play
from .runde import Round, Lost
from .straek import prepare


class References(Visuals):
    def __init__(self):
        super().__init__()
        prepare_fields()
        board_patterns()
        edge_fields()
        side7()
        digits()


class Intermediate(Round):
    def pair(self, check, after, timeout):
        previous = False
        while self.io.now() < after + timeout:
            frame = self.io.frame(max(after, self.io.last + .075))
            valid = check(frame)
            if valid and previous:
                return frame
            previous = valid
        raise NoView("Two matching Loop Intermediate frames required")

    def start_view(self):
        frame = self.pair(self.refs.entry, self.io.now() + 3.72, 5.1)
        # Wait at the start if Focus needs to recharge. Stop if the view changes.
        until = self.io.now() + 93
        level = gauge(frame)
        if level is not None and level < 90:
            while level is not None and level < 94:
                if self.io.now() >= until:
                    raise Lost("Focus not ready")
                frame = self.io.frame(self.io.now() + .29)
                if not self.refs.entry(frame):
                    frame = self.pair(self.refs.entry, self.io.now() + .02, .92)
                level = gauge(frame)
        if north(frame)[:2] == (-125, 117):
            self.io.legs[1] = self.io.legs["ny1"]

    def execute(self):
        self.pair(self.refs.menu, self.io.now(), .91)
        self.io.pulse("cross", .083)
        self.start_view()
        play(self)
        # Leave TIME and the medal visible. Do not select retry or pause.
        self.io.frame(self.io.now() + .6)
        return True


def run(pad, refs):
    with Live(pad, prepare()) as io:
        return Intermediate(io, refs).execute()
