"""Griffin Loop Intermediate. Validate the seven recorded legs without a viewer."""
from math import dist

from .loop_data import ACTIONS, movement

ROUTE = ((1, "til-1.json"), (2, "til-2.json"), (3, "til-3.json"), (4, "til-dyb4.json"),
         (5, "til-midt-bue.json"), (7, "til-7.json"), (8, "til-8.json"))
FILES = tuple(name for _, name in ROUTE)
COLUMNS = {
    "leg": "to file",
    "elapsed": "to duration_ms playback_seen",
    "arrival": "station observation",
    "view": "station observation",
    "wheel": "station observation",
    "field": "station phase markers matches",
    "rotation": "focus_level observation ids angle angular_velocity predicted",
    "counter": "bullseyes",
    "wheel_tap": "circle dx_px dy_px",
    "focus": "circle focus_level dx_px dy_px observation",
    "last_circle": "dx_px dy_px observation",
    "last_tap": "dx_px dy_px",
    "wheel_clear": "tries",
    "match": "station markers heading_deg expected_x_px matches selection",
    "tap": "station counter dx_px dy_px",
    "extra_focus": "focus_level",
    "gate": "station first_pose second_pose anchor decision",
    "to3": "first_heading_and_marker heading_deg markers",
    "frame_pose": "station measured_pose",
    "to7": "first_pose second_pose",
    "result": "game_time_ms medal",
    "board": "game_time_ms medal bullseyes penalties",
}


def require(ok):
    if not ok:
        raise ValueError("Inconsistent Griffin Loop Intermediate run")


def check_departure(site, block, inputs):
    tag, t, *data = block[-1]
    require(not inputs or inputs[-1][0] <= t)
    if site == 2:
        require(tag == "to3")
        (first, point), heading, markers = data
        require(len(markers) == 1 and abs(first - heading) <= 1.8 and dist(point, markers[0]) <= 4)
        x, y = markers[0]
        require(66 < heading < 76 and 48 <= x < 81 and 74 < y < 109)
    elif site == 3:
        # These two poses were read back from saved frames on either side of the turn.
        require(tag == "frame_pose" and data[0] == site)
        require(60 <= data[1]["h"] < 68 and dist(data[1]["p"], (-29, 76)) < 16)
        require(block[-2][0] == "frame_pose" and 74 < block[-2][3]["h"] < 102)
        require(inputs[-2][2:] == ["right", -.943, 0] and inputs[-1][2:] == ["right", 0, 0])
        require(block[-2][1] <= inputs[-2][0] and 330 <= inputs[-1][0] - inputs[-2][0] <= 345)
    else:
        if site == 5:
            require(tag == "to7")
            a, b = data
            require(abs(b["h"] - 77.82) <= 5 and dist(b["p"], (139, -35)) <= 12)
        else:
            require(tag == "gate" and data[0] == site and data[-1] == ["ready"])
            a, b = data[1:3]
            if site == 4:
                require(not a["edge"] and not b["edge"] and 90 <= b["p"][0] < 106)
                require(-23 <= b["p"][1] < -10 and -2.55 <= b["h"] <= 8.44)
            if site == 7:
                require(block[-2][0] == "gate" and block[-2][-1] == ["step", .489, .901, .512])
                require(inputs[-2][2:] == ["left", .901, .512] and inputs[-1][2:] == ["left", 0, 0])
                require(block[-2][1] <= inputs[-2][0] and 485 <= inputs[-1][0] - inputs[-2][0] <= 500)
                require(b["p"] == [110, 72] and not b["edge"])
        require(dist(a["p"], b["p"]) <= 4 and abs(a["h"] - b["h"]) <= 2.9)


def check_controls(controls):
    held = set()
    moving = set()
    for _, action, key, *args in controls:
        if action == "stick":
            require(key in ("left", "right") and len(args) == 2 and max(map(abs, args)) <= 1)
            if args == [0, 0]:
                require(key in moving)
                moving.remove(key)
            else:
                require(key not in moving)
                moving.add(key)
        else:
            require(not args and key in ("l1", "l2", "r2", "l3", "r3"))
            if action == "press":
                require(key not in held)
                held.add(key)
            else:
                require(action == "release" and key in held)
                held.remove(key)
    require(not held and not moving)


def verify(log, folder, row):
    rows, inputs = log["events"], log["inputs"]
    require(row["billede_sha256"] == "bdf865db3482dba66dfc056ecd833f1dadc5f4438e69f761b491b2781a955f3c")
    require(log["board_sha256"] == "c7ce751337f2255e1a2253eeacbc904e468d6928de5ac1ec874891286ff244af")
    require(log["source_sha256"] == "4e13486d60ccc496a0e83999e713228b47c6fac65f4a82696cd61baa397cc12d")
    require(len(row["log"]) == 1 and row["enhed"] == "ms" and row["guld"] == 40000)
    require(row["resultat"] == log["time_ms"] == 37527 and log["medal"] == "gold")
    require(log["bullseyes"] == 27 and log["penalties"] == 0)
    require(rows[-2][0] == "result" and rows[-2][2:] == [log["time_ms"], "gold"])
    require(rows[-1][0] == "board" and rows[-1][2:] == [log["time_ms"], "gold", 27, 0])
    require(all(e[0] in COLUMNS and len(e) == len(COLUMNS[e[0]].split()) + 2 for e in rows))
    require(all(a[1] <= b[1] for a, b in zip(rows, rows[1:])))
    require(all(a[0] <= b[0] for a, b in zip(inputs, inputs[1:])))
    starts = [i for i, e in enumerate(rows) if e[0] == "leg"]
    require(len(starts) == len(ROUTE) and starts[0] == 0 and rows[0][1] == 0)
    require(starts[-1] + 4 == len(rows))
    total = 0
    for i, (site, name) in enumerate(ROUTE):
        start = starts[i]
        leg, elapsed = rows[start:start+2]
        require(leg[2:] == [site, name])
        duration = list(movement(folder, name, FILES))[-1][0]
        require(elapsed[0] == "elapsed" and elapsed[2] == site and elapsed[4] is True)
        require(duration - 55 <= elapsed[3] <= duration + 175)
        require(abs(elapsed[1] - leg[1] - elapsed[3]) < 2)
        if site == 8:
            break
        block = rows[start+2:starts[i+1]]
        controls = [x for x in inputs if elapsed[1] <= x[0] < rows[starts[i+1]][1]]
        check_controls(controls)
        total += len(controls)
        require(block[0][0] in ("arrival", "frame_pose") and block[0][2] == site)
        require(any(e[0] == "arrival" and e[2] == site and e[3]["active"] for e in block))
        presses = [x[0] for x in controls if x[1:] == ["press", "r2"]]
        releases = [x[0] for x in controls if x[1:] == ["release", "r2"]]
        taps = [e for e in block if e[0] in ("tap", "wheel_tap", "last_tap")]
        require(len(presses) == len(taps) == (8, 4, 1, 5, 4, 5)[i])
        for press, release, tap in zip(presses, releases, taps, strict=True):
            require(abs(tap[1] - (release if tap[0] == "tap" else press)) < 1)
            require(65 <= release - press <= 73)
        require(sum(x[1:3] == ["stick", "right"] for x in controls) == (32, 20, 4, 28, 20, 24)[i])
        if site == 5:
            require(controls[0][1:] == ["stick", "left", .94, -.235])
            require(controls[1][1:] == ["stick", "left", 0, 0])
            require(390 <= controls[1][0] - controls[0][0] <= 405)
            require([x[1:] for x in controls[2:4]] == [["press", "l1"], ["release", "l1"]])
        check_departure(site, block, controls)
    require(total == len(inputs) == 212)


def details(log, folder):
    return {
        "location": "Griffin", "range": "Loop", "guide": "docs/loop.en.md",
        "caution": ("Use Lucia in blue and highlight Restart Challenge on Loop Intermediate. "
                    "The reference clock starts at the first movement leg. The macro checks the "
                    "screen between legs. Read TIME and the medal after the finish. "
                    "The public adaptation has only been tested offline."),
        "clock_origin": "first_leg",
        "inputs": [log["inputs"]],
        "legs": [{"to": site, "file": name, "start_ms": t,
                  "inputs": list(movement(folder, name, FILES))}
                 for tag, t, site, name in (e for e in log["events"] if e[0] == "leg")],
        "input_columns": {k: ["host_elapsed_ms", *v[1:]] for k, v in ACTIONS.items()},
        "leg_input_columns": ACTIONS,
        "event_columns": {key: ["event", "host_elapsed_ms", *cols.split()]
                          for key, cols in COLUMNS.items()},
    }
