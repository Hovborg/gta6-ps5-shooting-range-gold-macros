"""Local controller timing for the run to 02."""
import time
from .gl import now


def baand(s, seq):
    """Play the ten recorded events from the first station to the second."""
    t0 = now()
    i = 0
    s.log("baand", len(seq), seq[-1]["t"])
    while i < len(seq):
        q = seq[i]
        rest = t0 + q["t"] - now()
        if rest <= 0:
            if "s" in q:
                s.stick(q["s"], q["x"], q["y"])
            elif q["a"] == "press":
                s.ned(q["b"])
            else:
                s.op(q["b"])
            i += 1
            continue
        s.check()
        time.sleep(min(rest, .002) if rest > .0006 else 0)
