"""Verify and describe the archived Zombie Advanced run offline."""

import hashlib
import json

from motor.saloon_advanced import INPUT_COLUMNS, button_holds


COURSE = "Zombie-Advanced"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-9300"
SOURCE = f"{ARCHIVE}/zombie/spil.py"
LOG = f"{ARCHIVE}/log.json"
RESULT_SHA256 = "bc1f17d1eee566db24e6a7fb5e0f3143ae7a5464816395fc250b76f1f9f92126"
SOURCE_SHA256 = "eebef17da9d55ccbc6c5291f22e0584592b3f98b9755173ae53229926f7a1418"
EXPORT_SHA256 = "3f1157c33e7a0d269aa7e3e444d8626211d98eedcd50549829e316ab8f057718"

EVENT_FIELDS = {
    "start_heading": "heading_deg since_restart_release_ms",
    "camera_turn": "target_heading_deg measured_heading_deg residual_deg ticks gain",
    "start_camera_pose": "camera_offset_model_units crosshair_xy_px since_restart_release_ms",
    "target_detected": "tracked_remaining_ms target match_score",
    "target_selected": "tracked_remaining_ms target",
    "target_still_up": "target",
    "tracked_hud": "tracked_remaining_ms multiplier combo_fifths crosshair_xy_px",
    "trigger_hold": (
        "hold_id press_host_ms release_host_ms hold_ms intended tracked_remaining_at_aim_ms "
        "target_at_aim estimated_aim_error_xy_px ammo_model_before learned_gain "
        "aim_host_ms inferred_outcome target_at_verdict hud_before hud_after"
    ),
    "reload": "reload_id press_host_ms release_host_ms hold_ms ammo_model_before reason tracked_remaining_ms",
    "complete_capture": "late_capture_frame_host_ms",
}


def verify(row, log):
    """Reject index mismatches and changes to the cleaned recording."""
    expected = {
        "enhed": "point", "guld": 8000, "resultat": 9300, "billede_sha256": RESULT_SHA256,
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
        "location": log["setup"]["location"], "range": "Zombie", "guide": "docs/zombie.en.md",
        "caution": (
            "Start with Lucia between the 5 and 6 bay markers on ZOMBIE - ADVANCED COMPLETE "
            "with Restart (Cross) available. Run once and read the fresh COMPLETE screen. "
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
        "last_non_target_detection": log["last_non_target_detection"],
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
            "id", "template", "scale", "estimated_x_px", "estimated_y_px",
            "estimated_x_velocity_px_per_s", "planned_body_rounds_so_far",
        ],
        "hud_columns": ["multiplier", "combo_fifths", "points"],
        "inferred_outcome_codes": {"K": "body", "H": "head", "-": "miss", "null": "unresolved"},
        "measurement_notes": [
            "All controller rows are elapsed host milliseconds. A stick value persists until the next sample. "
            "The original run starts with a 0.5 right-stick input to the right, then one Cross press to restart.",
            "The program logged 33 R2 trigger holds and six manual Square reloads. A hold can cover multiple "
            "rounds. Outcomes are HUD inferences, and the ammo counter is the program's model.",
            "A trigger event is timed at its HUD verdict. Its aim and button edges have separate timestamps. "
            "The unknown outcome is retained alongside its observed score and multiplier transition.",
            "Target IDs refer to the program's tracks, which can be reacquired under another ID. "
            "Target positions are in the original reference coordinate system.",
            "Tracked HUD rows keep changes and the last read. Their clock is the tracker read in milliseconds. "
            "The three hud_samples are separate video HUD readings.",
            "The original continued camera search after the round. The tail starts after the last readable "
            "tracking frame and includes the L2 release and release-all. The first fresh COMPLETE timestamp "
            "is unknown. The portable macro stops when it recognizes a fresh COMPLETE.",
        ],
    }
