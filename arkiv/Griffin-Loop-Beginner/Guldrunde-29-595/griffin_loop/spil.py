"""One attempt from Restart Challenge. Leave the actual result visible for review."""
from .bro import Live, NoView
from .rute import prepare
from .runde import Round
from .syn import References


class Game(Round):
    def two(self, check, after, timeout, gap=.075):
        last = None
        while self.io.now()<after+timeout:
            f = self.io.frame(after if last is None else self.io.last+gap)
            if check(f):
                if last is not None:
                    return f
                last = f
            else:
                last = None
        return None

    def execute(self):
        io = self.io
        if self.two(self.refs.menu, io.now(), .95) is None:
            raise NoView("Select Restart Challenge on Loop Beginner")
        io.pulse("cross", .083)
        origin = io.now()
        if self.two(self.refs.entry, origin+2.55, 7.3, .14) is None:
            raise NoView("Start line not confirmed")
        if not self.refs.entry(io.frame(max(origin+4.4, io.last+.18))):
            raise NoView("Starting position changed")
        self.course()
        # No retry or menu actions after the last leg. Wait for the result overlay.
        io.frame(io.now() + .6)
        return True


def run(pad, refs):
    with Live(pad, prepare()) as io:
        return Game(io, refs).execute()
