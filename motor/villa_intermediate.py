"""Verify and describe the archived Griffin Villa Intermediate run offline."""

import hashlib
import json

from .saloon_advanced import INPUT_COLUMNS


COURSE = "Griffin-Villa-Intermediate"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-54-574"
SOURCE = f"{ARCHIVE}/griffin_villa_intermediate/villa.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/villa.en.md"
FORMAT = "griffin_villa_intermediate_v1"
RESULT_SHA256 = "7ce05590cf71a5b50e1c3f253dde137b0731547b7b440ee3ec569e3b8abcbe94"
SOURCE_SHA256 = "4dcb322c06e93dd84837f65899dfec2dd2dab3fb629f33b9a9c0e016f09fce9d"
EXPORT_SHA256 = "8b4a291ff15a60d91aa42f27baf4be189215b193107524d290e0949ff6ba3cb3"
TIME_MS = 54574
TARGET_MS = 50000

EVENT_FIELDS = {
    "capture": "checkpoint input_log_frame_host_ms source_frame_index source_frame_host_ms sha256",
    "screen_observation": "checkpoint observation",
    "map_observation": "checkpoint heading_deg red_target_offsets_xy_map_units arrows_xy_score_px",
    "aim_search_near": "station_target_index search_region_shapes_hw_px",
    "aim_search_left": "station_target_index search_region_shapes_hw_px",
    "aim_track": ("station_target_index arrow_x_px arrow_y_px match "
                  "full_searches local_searches uncertain_searches"),
    "aim_error": "target dx_px dy_px match_score",
    "aim_correction": "dx_aim_units dy_aim_units ticks",
    "shot_confirmed": "target dx_px dy_px match_score",
    "pre_turn": "target next_xy_aim_units",
    "fine_aim": "target dx_aim_units dy_aim_units ticks",
    "camera_turn": "target_heading_deg measured_heading_deg estimated_residual_deg ticks gain",
    "heading_check": "target_heading_deg measured_heading_deg",
    "courtyard_departure": "heading_deg initial_left_stick_x",
    "no_focus": "",
    "courtyard_scale": "scale match_score head_offset_x_px head_offset_y_px",
    "courtyard_direct_aim": "dx_px dy_px",
    "overlapping_arrows": "arrows_xy_px candidate_matches",
    "door_departure": "heading_deg initial_left_stick_x",
    "door_correction": "arch_center_x_px corrected_left_stick_x",
    "stair_target_scale": "match_score scale head_x_px head_y_px",
    "stair_target_match": "target match_score dx_px dy_px",
    "stairs_plan": "movement camera buttons planned_duration_s",
    "stair_foot": "feature_xywh_bottom_px leg_elapsed_s heading_deg",
    "stair_top": "leg_elapsed_s heading_deg red_target_offsets_xy_map_units",
    "stairs_end": "leg_elapsed_s estimated_heading_deg measured_heading_deg",
    "upper_target_match": "target match_score dx_px dy_px template_id scale",
    "await_result": "red_target_markers",
}


def verify(row, log):
    """Reject index mismatches or changes to the reviewed recording."""
    expected = {
        "enhed": "ms_tilbage", "guld": TARGET_MS, "resultat": TIME_MS,
        "billede_sha256": RESULT_SHA256, "source_sha256": SOURCE_SHA256, "kode": SOURCE, "log": [LOG],
    }
    if not isinstance(row, dict) or any(row.get(key) != value for key, value in expected.items()):
        raise ValueError(f"{COURSE}: index does not match the recorded gold run")
    try:
        canonical = json.dumps(log, separators=(",", ":"), sort_keys=True, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{COURSE}: invalid recording") from error
    if hashlib.sha256(canonical.encode()).hexdigest() != EXPORT_SHA256:
        raise ValueError(f"{COURSE}: data differs from the recorded gold run")


def _hold_times(inputs):
    """Pair button edges and non-neutral stick samples with their end times."""
    pressed = {}
    sticks = {}
    button_holds = []
    stick_holds = []
    for now, action, *control in inputs:
        if action == "press":
            pressed[control[0]] = now
        elif action == "release":
            button, = control
            start = pressed.pop(button)
            button_holds.append([start, now, button, round(now - start, 1), action])
        elif action == "stick":
            stick, x, y = control
            previous = sticks.pop(stick, None)
            if previous is not None:
                start, prev_x, prev_y = previous
                stick_holds.append([start, now, stick, prev_x, prev_y, round(now - start, 1), action])
            if x or y:
                sticks[stick] = (now, x, y)
        elif action == "release_all":
            for button, start in pressed.items():
                button_holds.append([start, now, button, round(now - start, 1), action])
            for stick, (start, x, y) in sticks.items():
                stick_holds.append([start, now, stick, x, y, round(now - start, 1), action])
            pressed.clear()
            sticks.clear()
    return sorted(button_holds), sorted(stick_holds)


def details(log):
    button_holds, stick_holds = _hold_times(log["inputs"])
    return {
        "location": log["setup"]["location"], "range": "Villa", "guide": GUIDE,
        "caution": (
            "Use the Villa Intermediate pause menu with Restart Challenge highlighted. "
            "The public macro confirms the selection with Cross and checks the start line. "
            "Set GTA6_CAPTURE_INDEX to the Windows DirectShow index of an external 1080p60 HDMI capture device. "
            "Read the remaining time and medal on a fresh VILLA - INTERMEDIATE COMPLETE screen. "
            "The public DirectShow adaptation has only been tested offline."
        ),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "capture": log["capture"],
        "timeline": log["timeline"],
        "source_rows": log["source_rows"],
        "source_sha256": log["source_sha256"],
        "source_result_sha256": log["source_result_sha256"],
        "frame_times_sha256": log["frame_times_sha256"],
        "source_manifest_sha256": log["source_manifest_sha256"],
        "source_code_manifest_sha256": log["source_code_manifest_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "source_code_sha256": log["source_code_sha256"],
        "result_evidence": log["result"],
        "final_active_hud": log["final_active_hud"],
        "shot_hud": log["shot_hud"],
        "inputs": [log["inputs"]],
        "input_columns": INPUT_COLUMNS,
        "input_source_row_indexes": log["input_source_row_indexes"],
        "button_holds": button_holds,
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms", "end_action"],
        "stick_holds": stick_holds,
        "stick_hold_columns": ["start_host_ms", "end_host_ms", "stick", "x", "y", "hold_ms", "end_action"],
        "event_columns": {
            kind: ["event", "host_elapsed_ms", *fields.split()] for kind, fields in EVENT_FIELDS.items()
        },
        "nested_columns": {
            "map_observation.arrows_xy_score_px": ["x_px", "y_px", "match_score"],
            "screen_observation.observation.arrows_xy_score_px": ["x_px", "y_px", "match_score"],
            "overlapping_arrows.candidate_matches": [
                "match_id", "x_px", "y_px", "match_score", "head_offset_x_px", "head_offset_y_px",
            ],
            "stairs_plan.movement": ["leg_elapsed_s", "heading_deg", "left_stick_magnitude"],
            "stairs_plan.camera": ["leg_elapsed_s", "heading_deg", "pitch_change_deg"],
            "stairs_plan.buttons": ["leg_elapsed_s", "button", "planned_hold_s"],
        },
        "measurement_notes": [
            (
                "The source has one elapsed host clock. Controller timestamps follow the sends. "
                "A stick value persists until the next sample for that stick or release_all. "
                "R2 edges record actual trigger presses. shot_confirmed records the preceding aim check."
            ),
            (
                "Input source row indexes are zero-based. Observations fill the remaining indexes in event order. "
                "The original input log is mapped completely. Capture frame indexes are also zero-based. "
                "The logged capture timestamp is rounded to 0.1 ms, while source frame times have 0.01 ms precision."
            ),
            (
                "The shot HUD readings come from the captured frames. The HUD shows all targets remaining. "
                "Map observations contain only detected local red markers. A nearby off-screen target or "
                "briefly hidden arrow can affect the local detections."
            ),
            (
                "The displayed remaining clock decreases between shots and increases when the game awards time "
                "bonuses. The smaller medal marker in the active HUD changes with the current time. "
                "The final HUD displayed the 50.000 s gold threshold."
            ),
            (
                "Targets 1–4 are at the entrance. The next five are in the courtyard. "
                "For target 8 the tracker compared two almost vertically overlapping arrows. "
                "The door approach used a measured arch correction before target 10. "
                "The stair leg confirmed both the foot and top while moving."
            ),
            (
                "Target 11 is beside the upper window. At the upper crate the capture shows bonus text "
                "and one remaining target on the minimap. The arrow detector returned no match at that "
                "checkpoint. The aiming checks reacquired target 12 above the crate "
                "and reduced the error to (2, 1) pixels before firing. The controller reset during the "
                "result transition and again after the last result capture."
            ),
        ],
    }
