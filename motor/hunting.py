"""Genskabt startforløb fra sessionens Hunting-kald. Kun ét forsøg."""
from contextlib import nullcontext
from time import sleep

from advanced import art, pic
from arcade_score import read_hud
from session import Session, capture, contrast, ms, normscore, similar, viewer


def play(name):
    level, goal = {
        "Hunting-Beginner": ("hunt", 2500),
        "Hunting-Intermediate": ("huntInt", 5000),
        "Hunting-Advanced": ("huntAdv", 8000),
    }[name]
    matcher = nullcontext()
    if level == "hunt":
        from hunt import chase as routine
    else:
        from hunt_int import series as routine, artwork, icon, half, daytime
        for i in range(len(artwork)):
            icon(i)
            half(i)
        daytime()
    if level == "huntAdv":
        from parallel_quick import ParallelQuick
        matcher = ParallelQuick()
    c = Session(level + "Play")
    retry = art(pic(level + "Retry"))
    paused = art(pic(level + "Pause"))

    def menu(frame, ref):
        g = frame.gray
        return (similar(g, (936, 155, 1260, 221), ref) > .88 and
                normscore(contrast(g[110:142, 1010:1256]), contrast(ref[110:142, 1010:1256])) > .88)

    def snap(tag):
        c.guard()
        frame = capture(p)
        c.pics[tag] = frame
        h = read_hud(frame.bgr)
        c.events.append((tag, h.score, h.multiplier, h.time_ms, round(frame.received - c.start)))
        return frame, h

    with matcher as match, viewer() as p:
        if match is not None:
            c.matcher = match
            c.ranked = True
        f, _ = snap("before")
        if menu(f, paused):
            p.tap("right", .08)
            sleep(.44)
            f = capture(p)
        if not menu(f, retry):
            ref = art(pic(level + "ResultOne"))

            def title(frame):
                return (similar(frame.gray, (549, 72, 728, 100), ref) > .927 and
                        normscore(contrast(frame.gray[102:151, 545:735]), contrast(ref[102:151, 545:735])) > .85)

            def foot(frame):
                return normscore(contrast(frame.gray[642:668, 1164:1258]), contrast(ref[642:668, 1164:1258])) > .68

            if not title(f):
                raise ValueError("Ukendt Hunting-menu")
            if not foot(f):
                p.tap("up", .066)
                sleep(.54)
                f = capture(p)
            if not title(f) or not foot(f):
                raise ValueError("Kunne ikke bekræfte genstart")
        try:
            p.tap("cross", .08)
            c.start = ms()
            sleep(3.21)
            last = None
            for _ in range(250):
                f = capture(p)
                h = read_hud(f.bgr)
                t = h.time_ms
                if t and last and 0 < last - t < 300 and h.score == 0:
                    c.pics["go"] = f
                    p.press("l2")
                    sleep(.537)
                    snap("view")
                    routine(c, p, snap, 77 if match is not None else 60, goal)
                    break
                last = t
                sleep(.021)
        finally:
            p.release_all()
            try:
                sleep(.46)
                f, h = snap("end")
                if not getattr(c, "frozen", False) and (h.time_ms or c.s.hud(f)):
                    p.tap("options", .08)
                    sleep(.9)
                    snap("pause")
            finally:
                c.save()
