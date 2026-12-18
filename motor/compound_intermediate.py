"""Verify and describe the archived Griffin Compound Intermediate run offline."""

import hashlib
import json

from .saloon_advanced import INPUT_COLUMNS

COURSE = "Griffin-Compound-Intermediate"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-56-142"
SOURCE = f"{ARCHIVE}/griffin_compound/compound.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/compound.en.md"
RESULT_SHA256 = "aea801f0d29fd894ff20c33b107abe272e534dfb42483ce8bf5fefbddd145c0d"
SOURCE_HASHES = (
    "0a21330bd82a16bad949b4e813c47e1424a19bae6074aefafa38d296ce8dfabc",
    "1ab8f1f0fe1c0ea79411b561b4af75f19207257325eb1ab908fea6c4f60ecf37",
)
EXPORT_SHA256 = "9421e78fe7970f60ff86b35bba5135f985022b14c842403242b34715322619d0"
TIME_MS = 56142
TARGET_MS = 60000

EVENT_FIELDS = {
    "capture": "checkpoint frame_host_ms",
    "hud": ("checkpoint heading_deg marker_offset_xy_map_units path_point_xy_map_units "
            "red_target_offsets_xy_map_units bullseyes active"),
    "stage": "stage",
    "waypoints": "estimated_start_xy_map_units planned_xy_map_units",
    "waypoint_callback": "",
    "waypoints_end": "leg_duration_ms estimated_xy_map_units speed_map_units_s heading_deg track",
    "coast": "estimated_xy_map_units speed_map_units_s remaining_map_units",
    "pickup_attempt": "weapon attempt",
    "pickup_confirmed": "weapon attempt reported_delay_ms",
    "target_offsets": "target_offsets_xy_map_units",
    "aim_target": "target dx_aim_units dy_aim_units observation region_code correction_gain",
    "aim_correction": "dx_aim_units dy_aim_units planned_ticks expected_total_aim_units",
    "shot": "station target dx_aim_units dy_aim_units center_visible",
    "station_pass": "station targets_marked_down tracked_targets trigger_presses_by_target",
    "focus_toggle": "active",
    "camera_turn": "target_heading_deg measured_heading_deg estimated_residual_deg ticks gain",
    "aim_still_moving": "target previous_arrow_offset_xy_px current_arrow_offset_xy_px",
    "targets_still_standing": "station target_ids",
    "arrow_missing": "target visible_arrow_x_offsets_px",
    "pause_confirmed": "accepted",
    "tracker_abort": "error_type reason station",
}


def verify(row, log):
    """Reject index mismatches or changes to the reviewed recording."""
    expected = {
        "enhed": "ms", "guld": TARGET_MS, "resultat": TIME_MS, "billede_sha256": RESULT_SHA256,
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


def _button_holds(inputs):
    """Pair button edges, including any buttons still down when the controller resets."""
    pressed = {}
    holds = []
    for elapsed, action, *control in inputs:
        if action == "press":
            pressed[control[0]] = elapsed
        elif action == "release":
            button, = control
            start = pressed.pop(button)
            holds.append([start, elapsed, button, round(elapsed - start, 1), action])
        elif action == "release_all":
            for button, start in pressed.items():
                holds.append([start, elapsed, button, round(elapsed - start, 1), action])
            pressed.clear()
    return sorted(holds)


def details(log):
    return {
        "location": log["setup"]["location"], "range": "Compound", "guide": GUIDE,
        "caution": (
            "Start with Lucia at the Compound Intermediate start line, paused with Map highlighted. "
            "Set GTA6_CAPTURE_INDEX to the Windows DirectShow index of an external 1080p60 HDMI capture device. "
            "The macro resumes with Options and requires the finish prompt after the last pair. "
            "Read the time and medal on a fresh COMPOUND - INTERMEDIATE COMPLETE screen. "
            "The public DirectShow adaptation has only been tested offline."
        ),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "capture": log["capture"],
        "segments": log["segments"],
        "timeline": log["timeline"],
        "source_sha256": [segment["source_sha256"] for segment in log["segments"]],
        "source_result_sha256": [segment["source_result_sha256"] for segment in log["segments"]],
        "frame_times_sha256": [segment["frame_times_sha256"] for segment in log["segments"]],
        "original_code_sha256": log["original_code_sha256"],
        "source_arguments_hash_method": log["source_arguments_hash_method"],
        "result_evidence": log["result"],
        "final_active_hud": log["final_active_hud"],
        "inputs": log["inputs"],
        "input_columns": INPUT_COLUMNS,
        "input_source_row_indexes": log["input_source_row_indexes"],
        "button_holds": [_button_holds(inputs) for inputs in log["inputs"]],
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms", "end_action"],
        "event_columns": {
            kind: ["event", "segment", "host_elapsed_ms", *fields.split()] for kind, fields in EVENT_FIELDS.items()
        },
        "nested_columns": {
            "waypoints_end.track": [
                "leg_elapsed_ms", "measured_xy_map_units", "minimap_anchor", "heading_deg",
                "position_error_xy_map_units",
            ],
        },
        "measurement_notes": [
            (
                "Each segment has its own elapsed host clock. The game clock resumed from the same paused attempt. "
                "Controller timestamps are logged after each send. Stick values persist until the next sample for "
                "that stick or a controller reset."
            ),
            (
                "Inputs and button holds are grouped by segment. Input source row indexes are zero-based and "
                "preserve interleaving with observations, which occupy the remaining indexes in event order. "
                "Capture evidence uses zero-based frame indexes and the original frame timestamps where available."
            ),
            (
                "Waypoints use the local minimap frame of each leg. The track anchor m identifies a pink marker, "
                "and r1 to r3 indicate localization using one to three red target markers."
            ),
            (
                "Aim offsets in aim units are scaled camera angles from the 720p model. Arrow offsets are pixels "
                "relative to screen center with recoil compensation. Target identifiers are zero-based within each "
                "station pass. The aim region code h is the original model label. A shot event records a trigger "
                "and the aim model's estimate. The HUD supplies the bullseye and penalty counts."
            ),
            (
                "Focus was full at the first aim checkpoint and was activated at 02, 06 and 10. Only the manual "
                "toggle off at 02 was logged. Station 08 used two passes. The Square reload command between "
                "08 and 09 and the L2 release at the first controller reset remain in the input record."
            ),
            (
                "After two shots at 10, the tracker reported a missing target. The fresh HUD at the finish "
                "prompt showed no red target markers, 23 bullseyes and 0 penalties. The capture stopped with "
                "the game paused and resumed with Options in the second segment. The finish movement and "
                "controller release occurred before the final HUD disappeared."
            ),
            (
                "The pistol's pickup prompt reads Gil's Kalinga .50 Pistol and the objective names "
                "Fairview Kalinga .50. The original controller label for the pistol was replaced by the "
                "actual pickup name in this export."
            ),
        ],
    }
