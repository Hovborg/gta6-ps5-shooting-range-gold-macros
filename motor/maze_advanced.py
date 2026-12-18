"""Verify and describe the archived Griffin Maze Advanced run offline."""

import hashlib
import json

from .saloon_advanced import INPUT_COLUMNS, button_holds

COURSE = "Griffin-Maze-Advanced"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-34-618"
SOURCE = f"{ARCHIVE}/griffin_maze_advanced/advanced.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/maze-advanced.en.md"
RESULT_SHA256 = "b739472d674162d989a22b8cd2c9c22f12f055fbed71d6c458068f098831d169"
SOURCE_SHA256 = "e52812dfe166cafd21b82cc610ee19ac9f91e5617d1e1472be1d892e4fded7ad"
EXPORT_SHA256 = "1ec78ebd76d44c96b7524560b5bd82318f46da163fe8fc25b9b8c6567b8a8634"
TIME_MS = 34618
TARGET_MS = 35000

EVENT_FIELDS = {
    "stage": "stage since_route_start_ms",
    "capture": "checkpoint frame_host_ms",
    "hud": "checkpoint bullseyes heading_deg red_target_offsets_map_units marker_offset_map_units",
    "focus_ready": "meter_fraction charge_duration_ms",
    "focus_toggle": "active",
    "camera_turn": "target_heading_deg measured_heading_deg residual_deg ticks gain",
    "waypoints": "estimated_start_xy_map_units planned_xy_map_units",
    "navigation_status": "status",
    "waypoints_end": "leg_duration_ms estimated_xy_map_units speed_map_units_s heading_deg track",
    "coast": "estimated_xy_map_units speed_map_units_s remaining_map_units",
    "pickup_attempt": "weapon attempt",
    "pickup_confirmed": "weapon attempt delay_since_pickup_ms",
    "station_ready": "station stable_after_ms estimated_xy_map_units heading_deg targets",
    "aim_model": "target dx_aim_units dy_aim_units observation aim_region",
    "aim_movement": "dx_aim_units dy_aim_units planned_samples estimated_movement_aim_units",
    "shot": "station target dx_aim_units dy_aim_units visible_center",
    "target_gone_on_minimap": "station target delay_since_shot_ms",
    "station_pass": "station cleared_targets expected_targets shots_per_target",
    "aim_pitch_estimate": "pitch_deg",
    "reload_wait": "wait_ms",
    "shotgun_targets": "target_offsets_map_units",
    "moving_reticle": "target before_xy_offset_px after_xy_offset_px",
    "rifle_arrival": "estimated_xy_map_units heading_deg",
    "rifle_arrows": "station arrows",
    "rifle_aim": "station arrow_count dx_from_crosshair_px dy_from_crosshair_px center_below_arrow_px",
    "rifle_shot": (
        "station shot_index frame_host_ms dx_from_crosshair_px dy_from_crosshair_px center_below_arrow_px"
    ),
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
    return {
        "location": log["setup"]["location"], "range": "Maze", "guide": GUIDE,
        "caution": (
            "Start with Lucia paused in Maze Advanced with Restart Challenge highlighted. "
            "Set GTA6_CAPTURE_INDEX to the Windows DirectShow index of an external 1080p60 HDMI capture device. "
            "Run once and read the time and medal on a fresh MAZE - ADVANCED COMPLETE screen. "
            "The public DirectShow adaptation has only been tested offline."
        ),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "capture": log["capture"],
        "timeline": log["timeline"],
        "source_sha256": log["source_sha256"],
        "source_result_sha256": log["source_result_sha256"],
        "frame_times_sha256": log["frame_times_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "result_evidence": log["result"],
        "menu_evidence": log["menu"],
        "final_active_hud": log["final_active_hud"],
        "original_tracking": log["original_tracking"],
        "inputs": [log["inputs"]],
        "input_columns": INPUT_COLUMNS,
        "button_holds": button_holds(log["inputs"]),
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
            "rifle_arrows.arrows": ["x_px", "y_px", "candidate_centers_below_arrow_px"],
            "finish_marker_track.track": ["leg_elapsed_ms", "steering_heading_deg", "marker_visible", "compass_deg"],
        },
        "measurement_notes": [
            ("The original run starts from Map. D-pad Right highlights Restart Challenge and Cross selects it. "
            "The right stick then makes two pairs of short camera nudges while Focus charges behind the start line."),
            ("Controller sends, capture frames and route observations share an elapsed host clock. The game clock "
            "starts when Lucia crosses the line and reflects Focus and time bonuses. Stick values persist until "
            "their next sample or a controller reset."),
            ("The route waypoints and tracked positions use each leg's minimap coordinate frame. At 05 the marker "
            "at the right edge gives direction only. The final leg starts at the estimated position (200, 285), "
            "uses the minimap again when the marker moves inwards and follows the pink zone from the gap."),
            ("The rifle uses normal aim. Coordinates in rifle_arrows refer to the 1280 by 720 recorded image and "
            "each candidate offset is measured down from its arrow. Stations 01–03 use separate aim model offsets "
            "and zero-based local target IDs. Rifle shot indexes are zero-based sequences at each station."),
            ("The complete-screen match compares the title, COMPLETE text and final time against the saved "
            "results frame. The separate challenge menu verifies the best time, medal and weapon classes."),
            ("The original code hash combines the two saved original modules in entry-then-rifle order. "
            "The catalog source path points to the adapted implementation."),
        ],
    }
