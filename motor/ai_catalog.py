"""Portable challenge data. Keep local observations and user paths out of the export."""
import json
from pathlib import Path

import baner
import spil

REPO = "https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros"
UNITS = {"point": ("points", ">="), "ms": ("elapsed_ms", "<="),
         "ms_tilbage": ("remaining_ms", ">=")}


def challenge(name):
    row = baner.INDEX[name]
    count = baner.check_row(name, row)
    unit, comparison = UNITS[row["enhed"]]
    entry = {
        "range": name.rsplit("-", 1)[0].replace("Cops", "Cops & Robbers"),
        "difficulty": name.rsplit("-", 1)[1],
        "target": {"unit": unit, "operator": comparison, "value": row["guld"]},
        "source": row["kode"], "logs": row["log"], "observations": count,
        "details": f"python ai.py data {name}",
    }
    if "Kildekopi" in Path(row["kode"]).parts:
        entry["caution"] = "Later source copy. Exact code used for this run is unknown."
    if name == "Saloon-Beginner":
        entry["caution"] = ("Use booth 4. Highlight retry in the challenge pause menu. "
                            "If paused over the results, close the overlay to read the medal.")
        entry["columns"] = ["event", "points", "multiplier", "remaining_ms", "bullseyes",
                            "match_score", "x", "y", "template_group", "host_elapsed_ms"]
    if "koder" in row:
        entry["run_sources"] = row["koder"]
    if name.startswith("Griffin-3-Point-"):
        entry.update(location="Griffin", range="3-Point")
        entry["columns"] = ["event", "host_elapsed_ms", "frame_crc32", "hud_visible"]
    if name == "Griffin-3-Point-Beginner":
        entry["caution"] = ("One attempt paused at station 02. The launcher uses the revised version "
                            "from the start. Host times reset. Read the finish time on the results screen.")
    if name == "Griffin-3-Point-Intermediate":
        entry["caution"] = ("Save Focus for station 03. The game clock slows during Focus. "
                            "Read the finish time on the results screen.")
    logs = [json.loads((baner.ROOT / path).read_bytes()) for path in row["log"]]
    entry["runs"] = [log["events"] for log in logs]
    if name in ("Griffin-Loop-Beginner", "Griffin-Loop-Intermediate",
                "Griffin-Loop-Advanced", "Griffin-Hook-Beginner"):
        if name == "Griffin-Hook-Beginner":
            from motor.hook_data import details
        elif name == "Griffin-Loop-Advanced":
            from motor.loop_advanced import details
        elif name == "Griffin-Loop-Intermediate":
            from motor.loop_intermediate import details
        else:
            from motor.loop_data import details
        entry.update(details(logs[0], (baner.ROOT / row["log"][0]).parent))
    if name == "Griffin-3-Point-Advanced":
        entry["caution"] = ("Start with full Focus. Station 03 uses the R3 view and Focus. "
                            "Stick settings affect movement. Read the finish time on the results screen.")
        entry["event_columns"] = {
            "step": ["event", "station", "station_elapsed_ms", "dx_px", "dy_px", "markers", "valid"],
            "grid": ["event", "iteration", "marker_id", "visible_ids", "x_px", "y_px"],
        }
    if name == "Hunting-Master":
        entry["caution"] = ("Use booth 6. Highlight Restart Challenge in the challenge pause menu. "
                            "Check stick settings. If paused over the results, close the overlay to read the medal.")
        entry["columns"] = ["event", "points", "multiplier", "remaining_ms", "since_restart_ms"]
        entry["event_columns"] = {
            tag: ["event", "points", "multiplier", "remaining_ms", "before_restart_host_ms"]
            for tag in ("before", "resumed")
        }
        entry["tracking_columns"] = [
            "event", "points", "multiplier", "remaining_ms", "board_match", "board_dx", "board_dy",
            "match_score", "x", "y", "template_id", "group", "upper_right_count",
        ]
    if name == "Griffin-Maze-Intermediate":
        from motor.maze_intermediate import details
        entry.update(details(logs[0]))
    if name == "Griffin-Maze-Advanced":
        from motor.maze_advanced import details
        entry.update(details(logs[0]))
    if name == "Griffin-Maze-Master":
        from motor.maze_master import details
        entry.update(details(logs[0]))
    if name == "Griffin-Compound-Intermediate":
        from motor.compound_intermediate import details
        entry.update(details(logs[0]))
    if name == "Griffin-Compound-Advanced":
        from motor.compound_advanced import details
        entry.update(details(logs[0]))
    if name == "Griffin-Compound-Master":
        from motor.compound_master import details
        entry.update(details(logs[0]))
    if name == "Griffin-Villa-Intermediate":
        from motor.villa_intermediate import details
        entry.update(details(logs[0]))
    if name == "Zombie-Advanced":
        from motor.zombie_advanced import details
        entry.update(details(logs[0]))
    if name == "Zombie-Master":
        from motor.zombie_master import details
        entry.update(details(logs[0]))
    if name == "Saloon-Advanced":
        from motor.saloon_advanced import details
        entry.update(details(logs[0]))
    if name in ("Saloon-Intermediate", "Saloon-Master"):
        entry["caution"] = ("Use booth 4. Highlight Restart Challenge in the challenge pause menu. "
                            "Skip the recorded menu movement. Close any pause overlay to read the medal.")
        common = ["event", "points", "multiplier", "remaining_ms", "bullseyes"]
        entry["columns"] = common + ["slot"]
        entry["tracking_columns"] = common + [
            "board_dx", "board_dy", "board_match", "slot", "x", "y", "match_score",
        ]
        if name == "Saloon-Master":
            entry["columns"].append("penalties")
            entry["tracking_columns"].append("penalties")
    from_log_start = name in ("Hunting-Master", "Saloon-Intermediate", "Saloon-Master")
    if from_log_start:
        entry["start_ms"] = [log["start_ms"] for log in logs]
    alien = name.startswith("Alien-")
    if alien:
        entry["caution"] = ("Pause an active Alien challenge with Map highlighted. Use Lucia. "
                            "Inputs are fixed after startup. Camera settings and timing affect the result.")
        entry["columns"] = ["event", "points", "multiplier", "remaining_ms", "bullseyes", "frame_ms"]
        entry["timing_columns"] = ["sent_ms", "call_ms"]
        entry["timing_ms"] = [log["timing_ms"] for log in logs]
        if name == "Alien-Intermediate":
            entry["caution"] += (" The macro omits the pause after scoring. Let the timer expire "
                                 "and inspect a fresh result screen before reporting a medal.")
        if name in ("Alien-Advanced", "Alien-Master"):
            entry["segment_offsets_ms"] = [log["segment_offsets_ms"] for log in logs]
            entry["estimated_offsets"] = [log["estimated_offsets"] for log in logs]
            if name == "Alien-Master":
                pause = (" One automatic pause of about 129 seconds. Leave Map selected. "
                         "The second segment offset is an estimate.")
                finish = "Check the medal on the results screen."
            else:
                pause = (" One round with two automatic pauses. Leave the menus alone. "
                         "The last two segment offsets are estimates.")
                finish = "Let the timer expire and check the medal."
            entry["caution"] += (pause + " Subtract the segment offset from scheduled_ms, sent_ms or frame_ms "
                                 "for local times. Combined playback tested offline only. " + finish)
    if name == "Griffin-3-Point-Advanced" or from_log_start or alien:
        clock = "scheduled_ms" if alien else ("log_elapsed_ms" if from_log_start else "host_elapsed_ms")
        entry["input_columns"] = {
            "press": [clock, "action", "button"],
            "release": [clock, "action", "button"],
            "stick": [clock, "action", "stick", "x", "y"],
        }
        if from_log_start:
            entry["input_columns"]["release_all"] = [clock, "action"]
        entry["inputs"] = [log["inputs"] for log in logs]
    return entry


def export():
    return {
        "schema": 1,
        "game": "GTA VI Story Mode / PS5 / shooting ranges",
        "project": REPO, "download": REPO + "/archive/refs/heads/main.zip",
        "setup": "docs/setup.en.md", "guide": "docs/agent.en.md",
        "log_format": [
            "Each runs array follows the corresponding logs path. Times are in milliseconds. Null means unreadable.",
            "Use event_columns for named events and tracking_columns for h rows in Hunting Master, Saloon Intermediate and Saloon Master. Use columns for other rows where provided.",
            "Inputs follow log order. Griffin 3-Point Advanced starts at first movement. Hunting Master includes menu input. Subtract start_ms[i] from inputs[i] timestamps to measure time since restart. The before and resumed events use the original host clock.",
            "Saloon Intermediate inputs include the menu. Here start_ms[i] marks the first clock check, about 2950 ms after releasing Cross. The pt rows record score checks, including attempts with no change in score.",
            "Zombie Advanced tracks moving targets from the live view. Use event_columns to interpret the recording. Do not replay its inputs or the camera search after tracking ended.",
            "Zombie Master resets the camera before Cross and aims at single targets or pairs. Group labels are estimates. Use the live view for each shot and ignore the recorded tail after tracking ends.",
            "Saloon Advanced tracks targets and changes aim after each shot. Its inputs describe one attempt, starting with the camera turn before Cross. Use event_columns for its runs.",
            "Saloon Master inputs start at the pause overlay on a result. Here start_ms[i] marks zero points and 60000 ms on the clock before L2. Both h and pt rows end with the penalty count.",
            "Loop uses PC milliseconds from Cross on Beginner and from the first leg on Intermediate. A leg contains scheduled movement relative to its own start. Nested camera and step durations are in seconds. Use the board time for gold.",
            "Maze Intermediate has separate clocks for Focus preparation and the run. Start at Restart Challenge. Confirm the new time and medal on MAZE - INTERMEDIATE COMPLETE.",
            "Loop Advanced and Hook Beginner use PC milliseconds from the start of the log, before the menu input. The original starts on Map. The portable macro starts on Restart Challenge and stops at COMPLETE. Check the game time and medal there.",
            "Maze Advanced needs GTA6_CAPTURE_INDEX for 1080p60 HDMI video. Highlight Restart Challenge. The log starts one menu action earlier on Map. Confirm the new time and medal on MAZE - ADVANCED COMPLETE.",
            "Maze Master also starts at Restart Challenge. Each target has one scoring area. The log includes the move from Map and recoil checks at 01–03. Read the new time and medal on MAZE - MASTER COMPLETE.",
            "Compound Intermediate starts at the line with Map highlighted. Options resumes play. The two input arrays use separate host clocks around a pause in the same attempt. Check COMPOUND - INTERMEDIATE COMPLETE.",
            "Compound Advanced starts on Restart Challenge. Skip the recorded move from Map. Use HDMI feedback at all nine stations and check the new time and medal on COMPOUND - ADVANCED COMPLETE.",
            "Villa Intermediate starts on Restart Challenge. Use HDMI feedback for 12 targets. Gold requires at least 50000 ms remaining. Read the medal and remaining time on VILLA - INTERMEDIATE COMPLETE.",
            "Compound Master starts on Map behind the pink start barrier. Options resumes play. The recording starts unpaused. Use HDMI feedback at all seven stations and check COMPOUND - MASTER COMPLETE.",
            "Alien frame_ms and scheduled_ms start at the first menu input. Each timing_ms row gives the corresponding PC dispatch time and call duration. The final input releases L2.",
            "Points rows start with event, points, multiplier, remaining time. Five-field rows end with host elapsed time.",
            "Longer Hunting rows end with matching data. Market rows start with event and elapsed game time, then matching data and host time.",
            "The result screen is authoritative. The last clock sample can differ from the finish time."
        ],
        "requires": ["Local Windows shell and image viewing", "Python 3.14 and requirements.txt",
                     "PS5 Remote Play via PsConnector v0.0.1-dev.2",
                     "Maze Advanced, Maze Master, all Compound courses and Villa Intermediate require 1080p60 HDMI capture with GTA6_CAPTURE_INDEX set to its DirectShow device index",
                     "Player's own reference images from a 1280x720 feed in lokalt/work or --data DIR"],
        "workflow": [
            "Use the project folder and its virtual environment. Check python baner.py tjek and python ai.py plan.",
            "For missing files see python ai.py data ID. Use recorded inputs for analysis only. Run the macro against the current screen.",
            "Only with the player's permission in Story Mode, use python ai.py screen --live CLIENT. Inspect the returned local image.",
            "Use python ai.py menu KEY --seen TOKEN --live CLIENT for one visible menu choice. Inspect each new screen.",
            "Check range and difficulty. For Zombie Advanced, Zombie Master and Saloon Advanced stay on COMPLETE with Restart available. Highlight Map for Alien, Compound Intermediate and Compound Master, Restart Challenge for Griffin Loop, Hook, Maze, Compound Advanced and Villa Intermediate, or retry for other challenges. Use python ai.py run ID --seen TOKEN --live CLIENT once.",
            "Inspect the new screen. Check for a pause overlay. Read the medal on the current results screen.",
            "Read the current result. Use python ai.py record ID MEDAL VALUE --seen TOKEN with points or integer milliseconds.",
            "Refresh the plan. Continue with the next unresolved challenge. Stop on unknown screens, STOP or a player interruption."
        ],
        "challenges": {name: challenge(name) for name in baner.INDEX},
    }


def missing(name, refs):
    return [rel for rel in spil.references(name, refs) if not (refs / rel).is_file()]


def data(name, refs):
    entry = challenge(name)
    return dict(entry, id=name, files=spil.references(name, refs), missing=missing(name, refs))


def plan(refs, progress):
    rows = {}
    ready = []
    for name in baner.INDEX:
        count = len(missing(name, refs))
        done = name in progress.get("gold", {})
        attempts = progress.get("attempts", {}).get(name, {})
        rows[name] = {"missing": count, "gold_reported": done,
                      "attempts": attempts.get("count", 0), "last_medal": attempts.get("medal")}
        if not done and not count:
            ready.append(name)
    ready.sort(key=lambda name: rows[name]["attempts"])
    pending = progress.get("pending")
    stopped = (baner.ROOT / "STOP").exists() or (refs / "timing_live" / "STOP").exists()
    return {"next": ready[0] if ready and not pending and not stopped else None,
            "pending": pending, "stopped": stopped, "challenges": rows,
            "complete": all(row["gold_reported"] for row in rows.values())}
