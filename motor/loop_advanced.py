"""Validate the Griffin Loop Advanced observation export without game imports."""

import hashlib
import json

from .loop_data import ACTIONS

COURSE = "Griffin-Loop-Advanced"
SOURCE_SHA256 = "55609423a4c0affcd2790c97141e61f4084c0919318d5a2acbc115b1127fa784"
RESULT_SHA256 = "637b417bec9a4fe3b7ec381f9edf189ced88afb51389bf824c57bcdb2f7321b7"
FINISH_SHA256 = [
    "b59ba4dd66b834d4802ef381cf42fea6879ee6e46b1b816c118c7d1a8ff8c265",
    "cf7f6bb930f6cae71f85570c593a46d487566babb537bf7f6d4e1d2e1c033ea5",
    "d64de3d09bee9d7da5dd0c6aef65a5dc4fc0ae1c641e7fe321aac6786a8d281e",
]
TIME_MS = 36161
TARGET_MS = 45000
BUTTONS = {"cross", "right", "l1", "l2", "l3", "r2", "square", "options"}
STEPS = [step for n in range(2, 8) for step in (f"move_{n:02}", f"station_{n:02}")]
STEPS += ["move_finish", "end_route"]
COLUMNS = {
    "capture": "capture_id frame_host_ms",
    "start_view": "north_offset_px path_marker_offset_px",
    "opening_heading": "estimated_heading_deg",
    "heading_plan": "movement_schedule camera_schedule button_schedule planned_duration_ms",
    "heading_end": "duration_ms estimated_heading_deg measured_heading_deg",
    "heading": "measured_heading_deg",
    "scope_ready": "since_opening_ms",
    "scope_scan": "anchor cumulative_dx_px cumulative_dy_px",
    "aim_move": "dx_aim_units dy_aim_units planned_ticks model_travel",
    "scope_shot": "row",
    "wheel_hub": "x_px y_px angle_deg visible_points",
    "wheel": "target observed_hub_px model_hub_px predicted_deg fitted_deg rotation_rad_s visible_points",
    "wheel_shot": "target",
    "opening_end": "since_opening_ms",
    "step": "stage since_opening_ms",
    "hud": "view bullseyes heading_deg red_target_offsets_map_units marker_offset_map_units",
    "movement_recording": "scheduled_inputs planned_duration_ms",
    "red_arrows_ready": "station stable_after_ms arrow_points_px",
    "pistol_targets": "station targets",
    "aim_sample": "target dx_aim_units dy_aim_units evidence aim_anchor gain",
    "shot": "station target dx_aim_units dy_aim_units visible_center",
    "station_end": "station cleared total shots_per_target internal_errors",
    "departure_heading_02": "estimated_heading_deg",
    "waypoints": "start_xy_map_units path_xy_map_units",
    "coast": "estimated_xy_map_units speed_map_units_s remaining_map_units",
    "waypoints_end": "duration_ms estimated_xy_map_units speed_map_units_s heading_deg track",
    "station_ready": "station stable_after_ms estimated_xy_map_units heading_deg targets",
    "hit_seen": "station target delay_since_shot_ms",
    "shotgun_pickup": "attempt wait_ms targets_visible",
    "aim_assist_free": "target measured_travel_ratio",
    "aim_assist_slow": "target measured_travel_ratio correction_gain",
    "finish_check": "index frame_host_ms detector_match shown_screen game_time_ms bullseyes penalties target_ms",
    "result": "frame_host_ms game_time_ms medal shown_screen",
    "controls_cleanup": "",
}


def require(ok, message):
    if not ok:
        raise ValueError(f"{COURSE}: {message}")


def payload_hash(rows):
    return hashlib.sha256(json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def button_holds(inputs):
    held = {}
    axes = {"left": [0, 0], "right": [0, 0]}
    holds = []
    for t, action, key, *values in inputs:
        if action == "stick":
            require(key in axes and len(values) == 2 and max(map(abs, values)) <= 1,
                    "Invalid stick state")
            axes[key] = values
        else:
            require(key in BUTTONS and not values, "Invalid button state")
            if action == "press":
                require(key not in held, "Button pressed twice")
                held[key] = t
            else:
                require(action == "release" and key in held, "Button release without press")
                start = held.pop(key)
                holds.append([start, t, key, round(t - start, 3)])
    require(not held and all(axis == [0, 0] for axis in axes.values()), "Controller must end neutral")
    return sorted(holds)


def verify(log, folder, row):
    require(isinstance(log, dict) and log.keys() == {
        "schema", "course", "clock_origin", "source_sha256", "original_code_sha256", "result_image_sha256",
        "finish_check_image_sha256", "time_ms", "medal", "gold_target_ms", "inputs", "events",
    }, "Unexpected log fields")
    require(log["schema"] == 1 and log["course"] == COURSE and log["clock_origin"] == "host_run_start",
            "Wrong course or clock")
    require(len(row["log"]) == 1 and row["enhed"] == "ms" and row["guld"] == log["gold_target_ms"] == TARGET_MS,
            "Wrong gold target")
    require(row["resultat"] == log["time_ms"] == TIME_MS and log["medal"] == "gold", "Wrong result")
    require(log["source_sha256"] == SOURCE_SHA256 and
            log["result_image_sha256"] == row["billede_sha256"] == RESULT_SHA256 and
            log["finish_check_image_sha256"] == FINISH_SHA256, "Wrong source evidence hashes")

    require("kode" not in row or row["kode"] == f"arkiv/{COURSE}/{folder.name}/griffin_loop/spil.py",
            "Wrong Advanced entry point")
    require(log["original_code_sha256"] == {
        "bane.py": "3bd6c767a5eaadc7608153ca336f3c89eea481df24e5af7cbd52688786c94f60",
        "sigte.py": "a779eb762d866d8ce45c51d1c35538ca9330e79db8e5b2252528fd9c07775f9b",
        "kortpost.py": "4aae14804fd0a53607cae7ba818639c3017bc4791a1b1faf317c7010f6e57fbe",
        "vej.py": "ee5f1e45faeafb6502799353656e9ffc82ba877e1e947253b6bab288f6505340",
    }, "Wrong original code revision")
    tape = folder / "griffin_loop" / "til-2.json"
    require(hashlib.sha256(tape.read_bytes()).hexdigest() ==
            "e771ed91b9a9b3c50f196a8d89aedffe67a1e54f4a2fd3e8d10e22f7b3fdfa7c", "Wrong recording for 02")

    # Pin the recorded payload independently of JSON layout. A plausible route with altered
    # timings or controller values is a different recording even when its result looks valid.
    inputs, events = log["inputs"], log["events"]
    require(payload_hash(inputs) == "2873cb4a5690e1daef0b6d027f8a66d05afe180ee0a3c18879c1b385b7cef91b",
            "Controller rows differ from the recording")
    require(payload_hash(events) == "2ce75155c7497da1279fe18b2e2f5b4ce173f1156050b0356f74083dac5f5048",
            "Observation rows differ from the export")
    require(all(e[0] in COLUMNS and len(e) == len(COLUMNS[e[0]].split()) + 2 for e in events),
            "Observation schema does not describe the export")
    require(all(a[1] <= b[1] for a, b in zip(events, events[1:])) and
            all(a[0] <= b[0] for a, b in zip(inputs, inputs[1:])), "Records out of order")
    require([e[2] for e in events if e[0] == "step"] == STEPS, "Course stages are out of order")
    shots = [e[1] for e in events if e[0] in ("shot", "scope_shot", "wheel_shot")]
    triggers = [t for t, _, button, _ in button_holds(inputs) if button == "r2"]
    require(len(shots) == len(triggers) == 32 and
            all(abs(t - s) < 1 for t, s in zip(triggers, shots)), "Shot observations disagree with R2")


def details(log, _folder):
    events = log["events"]
    opening = next(e[1] for e in events if e[0] == "opening_heading")
    steps = [{"stage": e[2], "host_elapsed_ms": e[1], "since_opening_ms": e[3]}
             for e in events if e[0] == "step"]
    prefinish = next(e for e in events if e[0] == "finish_check")
    result = next(e for e in events if e[0] == "result")
    return {
        "location": "Griffin", "range": "Loop", "guide": "docs/loop.en.md#griffin-loop-advanced",
        "caution": ("Highlight Restart Challenge. The original log includes Map selection and movement after the finish. "
                    "Use the measured inputs for analysis. On a new attempt read the time and medal on COMPLETE."),
        "clock_origin": log["clock_origin"],
        "source_sha256": log["source_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "weapons": {"01": "Tactical Rifle (scoped)", "02-04": "Pistol", "05-07": "Shotgun"},
        "movement": {"tick_hz": 29.97, "02": "recorded", "03-finish": "minimap and compass",
                     "recording_02": "arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/til-2.json"},
        "result_evidence": {"screen": result[5], "time_ms": result[3], "medal": result[4],
                            "frame_host_ms": result[2], "sha256": log["result_image_sha256"]},
        "prefinish_hud": {"frame_host_ms": prefinish[3], "time_ms": prefinish[6],
                          "bullseyes": prefinish[7], "penalties": prefinish[8], "target_ms": prefinish[9],
                          "sha256": log["finish_check_image_sha256"][0]},
        "inputs": [log["inputs"]],
        "input_columns": {k: ["host_elapsed_ms", *v[1:]] for k, v in ACTIONS.items()},
        "button_holds": button_holds(log["inputs"]),
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms"],
        "opening_start_ms": opening,
        "stages": steps,
        "event_columns": {key: ["event", "host_elapsed_ms", *cols.split()] for key, cols in COLUMNS.items()},
        "nested_columns": {
            "heading_plan.movement_schedule": ["offset_ms", "heading_deg", "strength"],
            "heading_plan.camera_schedule": ["offset_ms", "heading_deg", "pitch_change_deg"],
            "heading_plan.button_schedule": ["offset_ms", "button", "hold_ms"],
            "pistol_targets.targets": ["arrow_dx_px", "arrow_dy_px", "center_offset_from_arrow_px"],
            "station_ready.targets": ["id", "standing", "arrow_dx_px", "center_dy_px", "distance_map_units"],
            "waypoints_end.track": ["leg_elapsed_ms", "measured_xy_map_units", "map_anchor", "heading_deg",
                                    "position_error_xy_map_units"],
        },
        "measurement_notes": [
            "The host clock begins before any recorded input. Game time appears separately on the HUD and COMPLETE.",
            "Left stick moves Lucia and right stick turns the camera. Each stick value persists until its next row.",
            "The route uses local map frames with different origins per leg. XY coordinates are east and north in map "
            "units. Track anchor m is the pink marker and rN means N matched red target dots.",
            "Waypoints contain planned positions and the start estimate. Track samples contain observed positions. "
            "Coast and final position come from the movement model. The recorded heading comes from the HUD compass.",
            "Aim offsets are screen or aim-model units, depending on the weapon and phase. The scope scan anchors "
            "FH, BH, NAV, FV, BV are front right, back right, wheel hub, front left and back left.",
            "The first finish check saw Reach the finish. The next two saved frames already showed COMPLETE even "
            "though the detector still missed it. The repeated approaches belong to this same run.",
        ],
    }
