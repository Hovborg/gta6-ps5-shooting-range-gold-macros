"""Griffin Maze Master with the three recoil checks from the recorded run."""
from . import advanced, duke, midtpost
from . import spil as maze
from .advanced_screens import FocusWait
from .capture import Round
from .gl import now
from .master_screens import References

__all__ = ["References", "run"]

# One scoring area per target in minimap order. k = body, h = head.
ZONES = {"01": "kkkk", "02": "hkkkh", "03": "kkkk"}
RECOIL = {"01": .60, "02": .60, "03": .88}


class Post(advanced.Post):
    """Reuse the HDMI stick calibration and apply the Master target layout."""
    measured = False

    def en(self, target):
        fired = super().en(target)
        if fired and not self.measured:
            self.measured = True
            self.s.log("rekyl", self.navn)
            self.s.billede(self.g.skudtid + RECOIL[self.navn])
            self.billede()
        return fired

    def se(self, f, t):
        # Match the arrows without the Advanced head-lock rule at 01.
        if not midtpost.MidtPost.se(self, f, t):
            return False
        for target in self.m:
            if target.set != t or target.mid == (0., 0.):
                continue
            zone = ZONES[self.navn][target.nr]
            if target.valg == zone:
                continue
            distance = self.hk / (target.Y + midtpost.KB) * target.sforhold
            offset = (midtpost.PK - (zone == "h")) * distance
            dx, dy, quality = target.off.get(zone, (0., offset, 0.))
            target.valg, target.mid = zone, (dx, dy)
            target.kval, target.mv = quality, float(bool(quality))
            target.midset = t if quality else -1.
            target.vh = self.v + (target.pil[1] + dy) * target.k
        return True


read_arrows = duke.punkter


def rifle_points(f):
    """Recheck the lower field when two arrows overlap at the rifle table."""
    arrows = read_arrows(f)
    result = []
    for x, y, hits in arrows:
        if any(10 < u - x < 34 and 0 < v - y < 10 for u, v, _ in arrows):
            # Re-read the unfiltered centres. The other level also accepts a head here.
            lower = [p for p in duke.centre(f, x, y) if 68 <= p[2] <= 84]
            hits = lower or [(x, y + 76, 76.)]
        result.append((x, y, hits))
    return result


# The package loader keeps these choices local to a single Master attempt.
maze.MidtPost = Post
duke.punkter = rifle_points


def run(client, refs):
    focus = FocusWait()
    # Recharge behind the line. Restart only once even if two windows are needed.
    for phase in range(2):
        with Round(client, refs) as s:
            if phase == 0:
                if s.vent(refs.menu, 2.5) is None:
                    raise RuntimeError("Highlight Restart Challenge on Maze Master")
                s.tryk("cross")
            if s.vent(refs.entry, 12., fra=now() + (2. if phase == 0 else 0.)) is None:
                raise RuntimeError("Maze starting line not confirmed")
            if focus.wait(s, 65.):
                break
    else:
        raise RuntimeError("Focus did not recharge behind the starting line")
    with Round(client, refs) as s:
        if s.vent(refs.ready, 2.) is None:
            raise RuntimeError("Check Focus and the starting line")
        try:
            advanced.route(s)
        except RuntimeError as error:
            # The shared capture and finish checks label failures with the original level.
            if "Maze Advanced" in str(error):
                raise RuntimeError(str(error).replace("Maze Advanced", "Maze Master")) from error
            raise
    print("Maze Master COMPLETE. Check the time and medal on screen.")
    return True
