"""Verify and describe the archived Griffin Compound Advanced run offline."""

import hashlib
import json

from .saloon_advanced import INPUT_COLUMNS, button_holds

COURSE = "Griffin-Compound-Advanced"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-41-320"
SOURCE = f"{ARCHIVE}/griffin_compound_advanced/compound.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/compound-advanced.en.md"
RESULT_SHA256 = "25a7cac1657d81cb16a4034914ac80fcf20a3e1172ab44d12dd59460b97a14cb"
SOURCE_SHA256 = "298c7ccef905bb08b15eb21f1ebe3d7464b524d1f71e738ad61dda3bdd79255c"
EXPORT_SHA256 = "693d4c4be99ee5d90a4b0d5dad4349db31cb8b86f0a6b507f6b9d6cbc2a336b2"
TIME_MS = 41320
TARGET_MS = 45000

EVENT_FIELDS = {
    "capture": "checkpoint input_log_frame_host_ms source_frame_index source_frame_host_ms sha256",
    "camera_turn": "target_heading_deg measured_heading_deg estimated_residual_deg ticks gain",
    "stage": "stage route_elapsed_ms",
    "route_plan": "estimated_start_xy_map_units planned_xy_map_units",
    "route_stop": "estimated_xy_map_units speed_map_units_s remaining_map_units",
    "route_end": "leg_duration_ms estimated_xy_map_units speed_map_units_s heading_deg track",
    "route_reached": "",
    "hud": "checkpoint bullseyes heading_deg red_target_offsets_xy_map_units marker_offset_xy_map_units",
    "pickup_attempt": "weapon attempt",
    "pickup_confirmed": "weapon attempt reported_delay_ms",
    "station_ready": "station reported_ready_delay_ms estimated_xy_map_units heading_deg targets",
    "aim_target": "target dx_aim_units dy_aim_units observation region_code correction_gain",
    "aim_correction": "dx_aim_units dy_aim_units planned_ticks planned_movement_aim_units",
    "aim_confirmed": "station target reported_match frame_host_ms source_frame_index",
    "shot": "station target dx_aim_units dy_aim_units",
    "hit_feedback": "station target reported_feedback_delay_ms",
    "station_result": "station targets_marked_down tracked_targets trigger_presses_by_target",
    "arrow_lost": "target visible_arrow_x_offsets_px",
    "target_offsets": "target_offsets_xy_map_units",
    "focus": "active",
    "still_visible": "target reported_feedback_delay_ms",
    "target_removed_from_minimap": "station target",
    "targets_still_standing": "station target_ids",
    "finish_marker_track": "track",
}


def verify(row, log):
    """Reject index mismatches or changes to the reviewed recording."""
    expected = {
        "enhed": "ms", "guld": TARGET_MS, "resultat": TIME_MS, "billede_sha256": RESULT_SHA256,
        "source_sha256": SOURCE_SHA256, "kode": SOURCE, "log": [LOG],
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
        "location": log["setup"]["location"], "range": "Compound", "guide": GUIDE,
        "caution": (
            "Start with Lucia paused in Compound Advanced with Restart Challenge highlighted. "
            "Set GTA6_CAPTURE_INDEX to the Windows DirectShow index of an external 1080p60 HDMI capture device. "
            "Run once and read the time and medal on a fresh COMPOUND - ADVANCED COMPLETE screen. "
            "The public DirectShow adaptation has only been tested offline."
        ),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "capture": log["capture"],
        "timeline": log["timeline"],
        "source_sha256": log["source_sha256"],
        "source_result_sha256": log["source_result_sha256"],
        "frame_times_sha256": log["frame_times_sha256"],
        "source_manifest_sha256": log["source_manifest_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "original_archive_sha256": log["original_archive_sha256"],
        "result_evidence": log["result"],
        "board_check": log["board_check"],
        "final_active_hud": log["final_active_hud"],
        "inputs": [log["inputs"]],
        "input_columns": INPUT_COLUMNS,
        "input_source_row_indexes": log["input_source_row_indexes"],
        "button_holds": button_holds(log["inputs"]),
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms"],
        "event_columns": {
            kind: ["event", "host_elapsed_ms", *fields.split()] for kind, fields in EVENT_FIELDS.items()
        },
        "nested_columns": {
            "route_end.track": [
                "leg_elapsed_ms", "measured_xy_map_units", "minimap_anchor", "heading_deg",
                "position_error_xy_map_units",
            ],
            "station_ready.targets": [
                "id", "standing", "aim_region", "arrow_dx_from_screen_center_px",
                "arrow_dy_from_screen_center_px", "head_body_separation_ratio",
            ],
            "finish_marker_track.track": ["leg_elapsed_ms", "steering_heading_deg", "marker_visible", "compass_deg"],
            "original_archive_sha256": ["artifact_kind", "sha256"],
        },
        "measurement_notes": [
            (
                "The recording starts from Map. D-pad Right highlights Restart Challenge and Cross selects it. "
                "The start-line check accepted 45 consecutive frames with an unreadable or nearly full meter. "
                "The meter is hidden at the saved start-line frame and visibly full at station 01. Stick values "
                "persist until the next sample for that stick or a controller reset."
            ),
            (
                "Controller sends, capture frames and route observations share an elapsed host clock. "
                "The route clock starts at the first leg. The game clock starts when Lucia crosses the line and "
                "reflects Focus and time bonuses. Source row and frame indexes both start at zero. "
                "The full frame timestamp series is in frame_host_ms in the archive log. The capture events "
                "give the rounded input-log timestamp and the matching timestamp from that series."
            ),
            (
                "Waypoints use the local minimap frame of each leg. The track anchor m identifies a pink marker, "
                "and r1 to r5 indicate positioning using one to five red target markers."
            ),
            (
                "Target identifiers are zero-based and local to each station. The aim region h is the original "
                "model label. Each of the 21 trigger presses follows a recorded aim confirmation. The tracker "
                "also reports hit feedback where available, including temporary target and arrow visibility. The "
                "last active HUD confirms 21 bullseyes and 0 penalties. A later check at the table matches "
                "the COMPLETE time. This separate best time is outside the attempt's clock and manifest."
            ),
            (
                "The third-person HUD sample at the exit from station 07 reports 16 bullseyes. "
                "The next sample shows 17. Station 08 likewise shows 17 at exit and 18 on the stair approach. "
                "The station results preserve both targets marked down and the separately sampled HUD counts."
            ),
            (
                "Focus was activated for station 09 with combined L3 and R3 taps. After nine shooting stations, "
                "the route enters the finish field and releases the controller. Ten post-finish captures follow "
                "at approximately half-second intervals, including the sampled COMPLETE screen. The final "
                "controller release follows the last capture."
            ),
            (
                "The original archive digests follow the recorded SHA-256 manifest order. The original code "
                "digests are listed in that same order. Only measurements and hash values are distributed."
            ),
        ],
    }
