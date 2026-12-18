"""Verify and describe the archived Griffin Maze Master run offline."""

import hashlib
import json

from .maze_advanced import EVENT_FIELDS as ADVANCED_EVENT_FIELDS
from .saloon_advanced import INPUT_COLUMNS, button_holds

COURSE = "Griffin-Maze-Master"
ARCHIVE = f"arkiv/{COURSE}/Guldrunde-35-788"
SOURCE = f"{ARCHIVE}/griffin_maze_master/master.py"
LOG = f"{ARCHIVE}/log.json"
GUIDE = "docs/maze-master.en.md"
RESULT_SHA256 = "530f9114f52de56474dd3af22b6e279e73f4ed572aecef28806919b39de8872e"
SOURCE_SHA256 = "d3bb23f1bd4225947a1d98e3190d3dd65e38054a3faaf75113f0ca8ec4f8c894"
EXPORT_SHA256 = "3f38191a57dceb5ce95dcc2cc57b1dc1ddf50cf2a564b2fa024755599c878d66"
TIME_MS = 35788
TARGET_MS = 40000

EVENT_FIELDS = {
    **{kind: fields for kind, fields in ADVANCED_EVENT_FIELDS.items() if kind != "reload_wait"},
    "aim_model": ADVANCED_EVENT_FIELDS["aim_model"] + " correction_gain",
    "recoil_wait": "station requested_frame_delay_since_first_shot_ms",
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
            "Start with Lucia paused in Maze Master with Restart Challenge highlighted. "
            "Set GTA6_CAPTURE_INDEX to the Windows DirectShow index of an external 1080p60 HDMI capture device. "
            "Run once and read the time and medal on a fresh MAZE - MASTER COMPLETE screen. "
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
            ("The recording starts from Map. D-pad Right highlights Restart Challenge and Cross selects it. "
             "The recorded start-line check allowed a missing meter reading after four consecutive frames. "
             "The focus_ready event therefore carries a null meter fraction."),
            ("Controller sends, capture frames and route observations share an elapsed host clock. The game clock "
             "starts when Lucia crosses the line and reflects Focus and time bonuses. Stick values persist until "
             "their next sample or a controller reset."),
            ("This first completed gold used recoil measurement mode. After the first shot on each of 01–03, "
             "the requested frame delay was 600 ms, 600 ms and 880 ms from the shot. The input and event rows "
             "give the actual times. The recorded rifle leg used its usual timing, with Focus activated at 04."),
            ("Stations 01–03 use separate aim model offsets and zero-based local target IDs. Each target has a "
             "single scoring zone, with the upper zone used for the outer targets at 02. "
             "Rifle arrow coordinates refer to the 1280 by 720 recording and rifle shot indexes start at zero."),
            ("Route waypoints and tracked positions use each leg's minimap coordinate frame. The final leg "
             "starts at the estimated position (200, 285) and follows the pink finish zone from the gap. "
             "The complete screen supplies the final time and the challenge menu confirms the record and medal."),
            ("The combined original code hash uses the archived entry, rifle and capture module bytes in that "
             "order, followed by the original measurement mode argument encoded as bytes. The catalog source "
             "points to the adapted implementation."),
        ],
    }
