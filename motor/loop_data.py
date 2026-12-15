"""Checks and portable input data for one continuous Loop run. No game imports."""
import json
from math import dist

SITES = (1, 2, 4, 5, 7, 8)
TAPES = ("til-01.json", "til-02.json", "til-04.json", "til-05-kort.json", "til-07.json", "til-08.json")
ACTIONS = {
    "press": ["offset_ms", "action", "button"],
    "release": ["offset_ms", "action", "button"],
    "stick": ["offset_ms", "action", "stick", "x", "y"],
}


def movement(folder, name, tapes=TAPES):
    if name not in tapes:
        raise ValueError("Unexpected Loop segment")
    seq = json.loads((folder / "legs" / name).read_bytes())
    for item in seq:
        offset = round(1000 * item["t"], 3)
        if "s" in item:
            yield [offset, "stick", item["s"], item["x"], item["y"]]
        else:
            yield [offset, item["a"], item["b"]]


def check_run(log, folder, time_ms):
    def require(ok):
        if not ok:
            raise ValueError("Inconsistent Griffin Loop run")

    rows = log["events"]
    require(log["time_ms"] == time_ms and log["medal"] == "gold")
    require(rows[-2][0] == "result" and rows[-2][2:] == [time_ms, "gold"])
    require(rows[-1][0] == "board" and rows[-1][2:] ==
            [time_ms, "gold", log["bullseyes"], log["penalties"]])
    require(all(a[1] <= b[1] for a, b in zip(rows, rows[1:])))
    require(log["inputs"][0] == [0, "press", "cross"])
    starts = [i for i, row in enumerate(rows) if row[0] == "leg"]
    require(len(starts) == len(SITES))
    for i, (site, name) in enumerate(zip(SITES, TAPES, strict=True)):
        start = starts[i]
        require(rows[start][2:] == [site, name])
        elapsed = rows[start + 1]
        scheduled = list(movement(folder, name))[-1][0]
        require(elapsed[0] == "elapsed" and elapsed[2] == site and elapsed[4] is True)
        require(scheduled - 55 <= elapsed[3] <= scheduled + 175)
        if site == 8:
            require(start + 2 == len(rows) - 2)
            continue
        block = rows[start + 2:starts[i + 1]]
        require(block[-1][0] == "closed" and block[-1][2] == site)
        require(block[-1][3] == sum(row[0] == "confirmed_input" for row in block))
        gate = block[-3 if site == 4 else -2]
        require(gate[0] == "gate" and gate[2] == site and gate[-1] == ["ready"])
        a, b = gate[3:5]
        require(a and b and dist(a["p"], b["p"]) <= 4 and abs(a["h"] - b["h"]) <= 2.9)
        if site == 4:
            require(block[-2][0] == "route4" and block[-2][2:] == ["kort", b["p"], b["h"]])


def details(log, folder):
    legs = [{"to": site, "file": name, "start_ms": t, "inputs": list(movement(folder, name))}
            for event, t, site, name, *_ in log["events"] if event == "leg"]
    return {
        "location": "Griffin", "range": "Loop", "guide": "docs/loop.en.md",
        "caution": ("Use Lucia in blue. Highlight Restart Challenge in Loop Beginner. "
                    "The macro checks the minimap before each departure. Read TIME and the medal "
                    "on the current result. The public adaptation has only been tested offline."),
        "inputs": [log["inputs"]], "legs": legs,
        "input_columns": {k: ["host_elapsed_ms", *v[1:]] for k, v in ACTIONS.items()},
        "leg_input_columns": ACTIONS,
        "event_columns": {
            "leg": ["event", "host_elapsed_ms", "to", "file"],
            "elapsed": ["event", "host_elapsed_ms", "to", "duration_ms", "playback_seen"],
            "approach": ["event", "host_elapsed_ms", "station", "pose", "decision"],
            "view": ["event", "host_elapsed_ms", "station", "remaining", "markers", "matches", "decision"],
            "confirmed_input": ["event", "host_elapsed_ms", "station", "remaining", "confidence", "anchor"],
            "gate": ["event", "host_elapsed_ms", "station", "first_pose", "second_pose", "anchor", "decision"],
            "route4": ["event", "host_elapsed_ms", "variant", "marker_px", "heading_deg"],
            "closed": ["event", "host_elapsed_ms", "station", "confirmations"],
            "result": ["event", "host_elapsed_ms", "game_time_ms", "medal"],
            "board": ["event", "host_elapsed_ms", "game_time_ms", "medal", "bullseyes", "penalties"],
        },
    }
