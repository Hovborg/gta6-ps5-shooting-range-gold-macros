"""Verify and describe the archived Griffin Maze Intermediate run offline."""

import hashlib
import json

from .saloon_advanced import INPUT_COLUMNS, button_holds


COURSE = "Griffin-Maze-Intermediate"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-34-277"
SOURCE = f"{ARCHIVE}/griffin_maze/spil.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/maze.en.md"
RESULT_SHA256 = "82a693093f1581fbede82a586f1bf36c82e5da28bc7c3c102e886a1b04afd3bf"
SOURCE_SHA256 = "2f557471dd416ec31427c49a57619b005eb4609598317063fda3b50e0ec10250"
EXPORT_SHA256 = "a7959a4f7883ac5ea8c4aeef81dfb98c4d3453054339961097511eb4fb98a90d"
TIME_MS = 34277
TARGET_MS = 35000

EVENT_FIELDS = {
    "stage": "stage since_route_start_ms",
    "capture": "checkpoint frame_host_ms",
    "hud": "checkpoint bullseyes heading_deg red_target_offsets_map_units marker_offset_map_units",
    "waypoints": "estimated_start_xy_map_units planned_xy_map_units",
    "waypoint_callback": "",
    "waypoints_end": "leg_duration_ms estimated_xy_map_units speed_map_units_s heading_deg track",
    "coast": "estimated_xy_map_units speed_map_units_s remaining_map_units",
    "pickup_attempt": "weapon attempt",
    "pickup_confirmed": "weapon attempt delay_since_pickup_ms",
    "station_ready": "station stable_after_ms estimated_xy_map_units heading_deg targets",
    "shot": "station target dx_aim_units dy_aim_units visible_center",
    "target_gone_on_minimap": "station target delay_since_shot_ms",
    "station_pass": "station local_pass_counter targets_in_pass shots_per_target",
    "scope_lock": "station estimated_aim_xy_px fit_error expected_aim_xy_px observation observations",
    "camera_turn": "target_heading_deg measured_heading_deg residual_deg ticks gain",
    "focus_toggle": "active",
    "targets_still_standing": "station targets",
    "finish_marker_track": "track",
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


def details(log):
    prep = log["focus_preparation"]
    return {
        "location": log["setup"]["location"], "range": "Maze", "guide": GUIDE,
        "caution": (
            "Start with Lucia paused in Maze Intermediate with Restart Challenge highlighted. "
            "The portable macro presses Cross once and waits behind the start line for Focus. "
            "Run once and read the time and medal on a fresh MAZE - INTERMEDIATE COMPLETE. "
            "The portable macro was tested offline."
        ),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "timeline": log["timeline"],
        "source_sha256": log["source_sha256"],
        "source_result_sha256": log["source_result_sha256"],
        "frame_times_sha256": log["frame_times_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "result_evidence": log["result"],
        "menu_evidence": log["menu"],
        "final_active_hud": log["final_active_hud"],
        "original_tracking": log["original_tracking"],
        "focus_preparation": {**prep, "button_holds": button_holds(prep["inputs"])},
        "inputs": [log["inputs"]],
        "tail_inputs": [log["tail_inputs"]],
        "input_columns": INPUT_COLUMNS,
        "button_holds": button_holds(log["inputs"] + log["tail_inputs"]),
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms"],
        "event_columns": {
            kind: ["event", "host_elapsed_ms", *fields.split()] for kind, fields in EVENT_FIELDS.items()
        },
        "nested_columns": {
            "waypoints_end.track": [
                "leg_elapsed_ms", "measured_xy_map_units", "minimap_anchor", "heading_deg",
                "position_error_xy_map_units",
            ],
            "station_ready.targets": [
                "id", "standing", "aim_region", "arrow_dx_from_screen_center_px",
                "arrow_dy_from_screen_center_px", "head_body_separation_ratio",
            ],
            "scope_lock.centers": ["x_from_crosshair_px", "y_from_crosshair_px"],
            "scope_lock.head_body_pairs": ["x_from_crosshair_px", "head_y_from_crosshair_px", "separation_px"],
            "finish_marker_track.track": ["leg_elapsed_ms", "steering_heading_deg", "marker_visible", "compass_deg"],
        },
        "measurement_notes": [
            "Focus preparation and the timed route use separate host clocks. The original controller waited "
            "behind the start line during preparation and entered the timed route from the ready screen.",
            "Controller times follow each send. The left stick moves Lucia and the right stick moves the camera. "
            "Each stick holds its value until its next row or a controller reset.",
            "The planned waypoints and tracked positions use each leg's minimap coordinate frame. "
            "The original guided the final leg by the pink finish marker. The route times and game time "
            "use separate clocks. The active HUD read 34.244 s and the result screen read 34.277 s.",
            "Stations 01 to 03 count targets that the local tracker sees fall. Station 04 counts "
            "targets for which the controller sent a shot in that pass. Aim deltas use the aiming "
            "model for each weapon view.",
            "The original logged 25 trigger pulls across 24 targets. At station 04, the recovery pass "
            "re-shot target 6 and overwrote the local pass counter. The HUD recorded 22 bullseyes and zero penalties.",
            "first_fresh_complete_host_ms marks the first match after HUD exit in the offline video check. "
            "Weapon names follow the pickup prompts, confirmed by L1, weapon changes and subsequent shots.",
            "The original detector missed COMPLETE against a bright sky and pressed Options in its fallback. "
            "The game result and challenge menu both show gold at 34.277 s. The recorded tail includes Options "
            "and the portable macro omits this pause.",
        ],
    }
