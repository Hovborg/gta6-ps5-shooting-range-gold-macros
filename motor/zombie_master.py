"""Verify and describe the archived Zombie Master run offline."""

import hashlib
import json

from motor.saloon_advanced import INPUT_COLUMNS, button_holds


COURSE = "Zombie-Master"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-14825"
SOURCE = f"{ARCHIVE}/zombie_master/master.py"
LOG = f"{ARCHIVE}/log.json"
RESULT_SHA256 = "971e8d0b2856c5fbd95a27f05a83dc920f478f67f438676ea18b2ec002b70bca"
SOURCE_SHA256 = "25d4d91c21ff37cd68fca643edb3b0ed2cc2afabf18495ff8c136750d430bd46"
EXPORT_SHA256 = "e2679a0234d28dd167f88db8d903002715cbda36ae0b0186330a319fdcda19fa"

EVENT_FIELDS = {
    "initial_heading": "heading_deg",
    "camera_turn": "target_heading_deg measured_heading_deg residual_deg ticks gain",
    "start_heading": "heading_deg since_restart_release_ms",
    "start_camera_pose": "camera_offset_model_units crosshair_xy_px since_restart_release_ms",
    "aim_adjustment": "requested_offset_xy_px ticks planned_movement_model_units",
    "tracked_hud": (
        "tracked_remaining_ms multiplier combo_fifths crosshair_xy_px "
        "group_estimate assigned_tracks_so_far group_phase"
    ),
    "target_detected": "tracked_remaining_ms target match_score",
    "trigger_hold": (
        "hold_id press_host_ms release_host_ms hold_ms tracked_remaining_at_aim_ms group_estimate "
        "planned_cluster estimated_aim_adjustment_xy_px estimated_cluster_value ammo_model_before hud_before"
    ),
    "group_estimate": "group_estimate tracked_remaining_ms ammo_model_remaining",
    "hidden_position_search": "requested_search_x_px",
    "reload": "reload_id press_host_ms release_host_ms hold_ms ammo_model_before reason tracked_remaining_ms",
    "complete_capture": "late_capture_frame_host_ms",
}


def verify(row, log):
    """Reject index mismatches and changes to the cleaned recording."""
    expected = {
        "enhed": "point", "guld": 10000, "resultat": 14825, "billede_sha256": RESULT_SHA256,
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
        "location": log["setup"]["location"], "range": "Zombie", "guide": "docs/zombie-master.en.md",
        "caution": (
            "Start with Lucia between the 5 and 6 bay markers on ZOMBIE - MASTER COMPLETE "
            "with Restart (Cross) available. Run once and read the fresh COMPLETE screen after a running clock. "
            "The portable macro was tested offline."
        ),
        "clock_origin": log["clock_origin"],
        "setup": log["setup"],
        "timeline": log["timeline"],
        "capture": log["capture"],
        "source_sha256": log["source_sha256"],
        "original_source_sha256": log["original_source_sha256"],
        "gold_menu_image_sha256": log["gold_menu_image_sha256"],
        "result_evidence": {
            **log["result"], "sha256": log["result_image_sha256"],
            "late_capture_sha256": log["capture_image_sha256"],
        },
        "hud_samples": log["hud_samples"],
        "inputs": [log["inputs"]],
        "tail_inputs": [log["tail_inputs"]],
        "input_columns": INPUT_COLUMNS,
        "button_holds": button_holds(log["inputs"] + log["tail_inputs"]),
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms"],
        "event_columns": {
            kind: ["event", "points", "host_elapsed_ms", *fields.split()]
            for kind, fields in EVENT_FIELDS.items()
        },
        "target_columns": [
            "id", "template", "scale", "estimated_x_px", "estimated_y_px", "estimated_x_velocity_px_per_s",
        ],
        "hud_columns": ["multiplier", "combo_fifths", "points"],
        "measurement_notes": [
            "Controller rows use elapsed host milliseconds. Each stick value persists until the next sample. "
            "The original run adjusts its camera before one Cross press to restart.",
            "The original controller reacquired visible tracks and chose aims for estimated shotgun clusters. "
            "Group labels are controller estimates and can repeat. Track positions use its reference coordinates.",
            "The original issued 41 R2 holds and seven manual Square reloads. Trigger events are timed at aim "
            "and include the separate measured button edges. Cluster targets and ammo counts are model estimates. "
            "The trigger records carry the score read just before firing. Per-trigger hit feedback is unavailable.",
            "Tracked HUD rows keep changes to score, multiplier or combo and the last readable sample. "
            "The three video HUD samples use elapsed video milliseconds and include the displayed bullseye count.",
            "The tail retains the original camera search after the last readable tracking frame, the L2 release "
            "and release-all. The first fresh COMPLETE timestamp is unknown. The portable macro stops when it "
            "recognizes a fresh COMPLETE after confirming the running clock.",
        ],
    }
