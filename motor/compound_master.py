"""Verify and describe the archived Griffin Compound Master run offline."""

import hashlib
import json

from .saloon_advanced import INPUT_COLUMNS, button_holds

COURSE = "Griffin-Compound-Master"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-54-953"
SOURCE = f"{ARCHIVE}/griffin_compound_master/compound.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/compound-master.en.md"
RESULT_SHA256 = "b8499e5da1926fe7e26faaedd99e79819e37856de214b3270f975d624d0caecf"
SOURCE_SHA256 = "f3a781fdb058dc9c205a6067e1e540bf2cfa591025e730f57bc9a3ee4241859f"
EXPORT_SHA256 = "2dae7b121ca0dac243c1b02a68c12534aecc05a419f4c221302bf70a5973b51c"
TIME_MS = 54953
TARGET_MS = 55000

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
    "pickup_alignment": "weapon estimated_xy_map_units",
    "target_offsets": "target_offsets_xy_map_units",
    "station_ready": "station reported_ready_delay_ms estimated_xy_map_units heading_deg targets",
    "aim_target": "target dx_aim_units dy_aim_units observation region_code correction_gain",
    "aim_correction": "dx_aim_units dy_aim_units planned_ticks expected_total_aim_units",
    "aim_confirmed": "station target reported_match input_log_frame_host_ms source_frame_index",
    "aim_adjustment_in_progress": "target previous_arrow_offset_xy_px current_arrow_offset_xy_px",
    "shot": "station target dx_aim_units dy_aim_units source_state_code",
    "hit_feedback": "station target reported_feedback_delay_ms",
    "station_result": "station targets_marked_down tracked_targets trigger_presses_by_target",
    "focus": "active",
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
            "Start with Lucia behind the pink start barrier in Compound Master, paused with Map highlighted. "
            "Set GTA6_CAPTURE_INDEX to the Windows DirectShow index of an external 1080p60 HDMI capture device. "
            "The public macro resumes with one Options press and checks the start heading, marker and Focus. "
            "Read the time and medal on a fresh COMPOUND - MASTER COMPLETE screen. "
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
        "original_code_bundle_sha256": log["original_code_bundle_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "original_archive_sha256": log["original_archive_sha256"],
        "result_evidence": log["result"],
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
                "The recorded attempt starts behind the line with Lucia already unpaused. "
                "The first controller send turns the camera. The recorded Focus preparation accepted "
                "45 consecutive frames with a hidden meter or a reading above 0.985, then realigned "
                "the camera before the first leg. Stick values persist until the next sample for that "
                "stick or a controller reset."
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
                "head label. Each of the 20 trigger presses follows a recorded confirmation of the head center. "
                "The tracker recorded 13 separate hit feedback events and marked all 20 targets down. The exit "
                "HUD samples at stations 03 and 04 report 8 and 11 bullseyes, followed by updates to 9 and 12."
            ),
            (
                "Focus was toggled on and off with L3 and R3 taps around station 07. The last active HUD shows "
                "54.919 seconds, 20 bullseyes and 0 penalties. At the finish line the controller releases, "
                "then the recording captures 12 post-finish images about half a second apart. "
                "The archived COMPLETE evidence is the tenth of those captures. A final release ends the log."
            ),
            (
                "The original archive digests follow the recorded SHA-256 manifest order. The original code "
                "digests follow that order, and the code bundle digest covers the concatenated original Python files."
            ),
        ],
    }
