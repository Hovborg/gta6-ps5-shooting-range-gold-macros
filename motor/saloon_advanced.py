"""Verify and describe the archived Saloon Advanced run offline."""

import hashlib
import json


COURSE = "Saloon-Advanced"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-6650"
SOURCE = f"{ARCHIVE}/saloon/spil.py"
LOG = f"{ARCHIVE}/log.json"
RESULT_SHA256 = "61982fcdc8f2b43ea4f10cb49cd450594fd4090fa4277282ce2535097253e165"
SOURCE_SHA256 = "9c2b4f252b7c1a97f5d6b1e2b0689279a405d1333448b3847ae4bd884c1cb0b9"
EXPORT_SHA256 = "f304660451ef1ec36012fc58ded7294c2f32793fbc54a83d4ee61e6dfa6c3f61"

INPUT_COLUMNS = {
    "stick": ["host_elapsed_ms", "action", "stick", "x", "y"],
    "press": ["host_elapsed_ms", "action", "button"],
    "release": ["host_elapsed_ms", "action", "button"],
    "release_all": ["host_elapsed_ms", "action"],
}
EVENT_FIELDS = {
    "shot": ("shot_id target_id intended observed points_added multiplier_after streak_after "
             "verdict_host_ms requested_offset_px estimated_offset_px estimated_target_xy_px rounds_since_reload"),
    "score": "points_added shot_id",
    "focus": "active",
    "focus_bar": "fraction reserve_fraction",
    "reload": "rounds_fired_since_reload",
    "camera_turn": "target_heading_deg measured_heading_deg residual_deg ticks gain",
    "aim_start": "camera_offset_model_units pose_matches since_restart_release_ms",
    "first_running_clock_read": "",
    "empty_slots": "reference_xy_px slot_ids estimated_game_elapsed_ms",
    "waiting_for_target": "target_id estimated_game_elapsed_ms rounds_since_reload",
    "target_selected": ("target_id estimated_target_xy_px estimated_game_elapsed_ms rounds_since_reload "
                        "multiplier planned_body_shots estimated_time_left_ms other_target_ids"),
    "target_found": "target_id x_px y_px standing_match empty_match estimated_game_elapsed_ms standing_for_ms",
    "moving_target_found": "target_id match x_px y_px observations estimated_game_elapsed_ms track_elapsed_ms",
    "moving_target_track": "target_id match target_xy_px horizontal_drift_px",
    "moving_target_shot_setup": "target_id vertical_error_px scheduled_lateness_ms observations",
    "aim_correction": "target_id offset_px movement_gain ticks",
    "target_gone": "target_id estimated_game_elapsed_ms estimated_time_left_ms empty_reads consecutive_misses",
    "no_camera_pose": "pose_matches",
    "total": "",
    "complete_capture": "frame_host_ms",
}


def verify(row, log):
    """Reject index mismatches and changes to the cleaned recording."""
    expected = {
        "enhed": "point", "guld": 6500, "resultat": 6650, "billede_sha256": RESULT_SHA256,
        "kode": SOURCE, "log": [LOG],
    }
    if not isinstance(row, dict) or any(row.get(key) != value for key, value in expected.items()):
        raise ValueError(f"{COURSE}: index does not match the recorded gold run")
    try:
        canonical = json.dumps(log, separators=(",", ":"), sort_keys=True, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{COURSE}: invalid recording") from error
    if hashlib.sha256(canonical.encode()).hexdigest() != EXPORT_SHA256:
        raise ValueError(f"{COURSE}: data differs from the recorded gold run")


def button_holds(inputs):
    """Return hold intervals from the paired presses and releases in the verified log."""
    pressed = {}
    holds = []
    for elapsed, action, *control in inputs:
        if action == "press":
            pressed[control[0]] = elapsed
        elif action == "release":
            button = control[0]
            started = pressed.pop(button)
            holds.append([started, elapsed, button, round(elapsed - started, 1)])
    return sorted(holds)


def details(log):
    events = log["events"]
    focus = [elapsed for name, _, elapsed, *_ in events if name == "focus"]
    completed = next(event for event in events if event[0] == "complete_capture")
    return {
        "location": "Rodgers Ranch", "range": "Saloon", "guide": "docs/saloon.en.md",
        "caution": ("Start with Lucia between the 3 and 4 bay markers on SALOON - ADVANCED COMPLETE "
                    "with Restart (Cross) available. Run once and read the new COMPLETE screen. "
                    "The portable macro was tested offline."),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "capture": log["capture"],
        "source_sha256": log["source_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "gold_menu_image_sha256": log["gold_menu_image_sha256"],
        "result_evidence": {**log["result"], "frame_host_ms": completed[3],
                            "frame_sha256": log["capture_image_sha256"], "sha256": log["result_image_sha256"]},
        "hud_samples": log["hud_samples"],
        "inputs": [log["inputs"]],
        "input_columns": INPUT_COLUMNS,
        "button_holds": button_holds(log["inputs"]),
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms"],
        "focus_windows": [[start, end] for start, end in zip(focus[::2], focus[1::2], strict=True)],
        "focus_window_columns": ["start_host_ms", "end_host_ms"],
        "event_columns": {kind: ["event", "points", "host_elapsed_ms", *fields.split()]
                          for kind, fields in EVENT_FIELDS.items()},
        "measurement_notes": [
            "The original run starts with a right-stick camera adjustment, then presses Cross once to restart. "
            "The stick values persist until the next sample. L2 stays held until the end of the round.",
            "The log timestamps are elapsed host milliseconds. Values labelled estimated_game_elapsed_ms come "
            "from the original game-clock model. The two remaining-time values are HUD readings.",
            "Target IDs are zero-based identifiers from the original program. Target positions and offsets "
            "use its reference image coordinates. The original source inferred each shot's outcome from "
            "HUD point changes and ammo readings. The estimated aim and observed outcome can differ.",
            "The Focus events mark the program's toggles after L3 and R3 are released. Square taps are logged "
            "manual reload commands.",
            "The last HUD sample shows 6650 points with 2881 ms remaining, multiplier x4 and no penalties. "
            "The recorded gold medal comes from the original COMPLETE screen.",
        ],
    }
