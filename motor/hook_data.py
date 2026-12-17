"""Verify and describe the archived Hook Beginner run without loading a game client."""

import hashlib
import json

from .loop_data import ACTIONS

COURSE = "Griffin-Hook-Beginner"
ROUND = "Guldrunde-20-201"
GUIDE = "docs/hook.en.md"
SOURCE_SHA256 = "09396f990e3afbcf76cbd692760270422b08189fa4ac13c239c628a1691f21a8"
RESULT_SHA256 = "2e325fc32789fc48b2ff8dc11670e603ab05d3541af55df6a79e62cdfae88b85"
RESULT_METADATA_SHA256 = "6f1356d8af739ba7fd06dcce829f815578f68c9a3f2d07a43313ce6d629fba2d"
ORIGINAL_CODE_SHA256 = {
    "hook.py": "288745512d6e4aa94b77b99713bb2e1ae0b69c1bd427e77a86856f85f327af21",
    "gl.py": "794541424017375aeba00d21522eb0edad400ac1992af1032bf2c4c5925128b7",
    "udf.py": "3427455cac645d4ee0db90ab329d5611da143e02244e2d6b193a0ea605bb9194",
    "vej.py": "33bedd2e189e7a0ed21dfa2906334ec653ff0e5aabe937f05795737a10438e6d",
    "kortpost.py": "37fc343f4171074b367179fe49a909da477c01d74d0e6287aa8365bdc6d244eb",
    "sigte.py": "747846af0fe21fd3492992a922a1213b0f5a2faa80d535a17d84283052272281",
    "kikpost.py": "35ee45846e97df9863eb376e20f8ad4204496729a09fdd501dec7ee85c11fe8d",
    "hjulpost.py": "320c7b98cdb0402f2b37d56871b412933583db81143d5a9114446a6b12540391",
    "hjulet.py": "c25a73e944f71284d83edc6f196d38ec303328c6e1e8f4c8b7641515a4813849",
}
TIME_MS = 20201
TARGET_MS = 25000
STAGES = [
    "move_to_pistol_and_station_01", "station_01", "station_02", "move_to_rifle",
    "station_03", "move_to_shotgun", "station_04", "move_to_finish", "route_end",
]
COLUMNS = {
    "capture": "capture_id frame_host_ms",
    "stage": "stage since_route_start_ms",
    "waypoints": "estimated_start_xy_map_units planned_path_xy_map_units",
    "waypoint_callback": "",
    "waypoints_end": "elapsed_ms estimated_xy_map_units speed_map_units_s heading_deg track",
    "coast": "estimated_xy_map_units speed_map_units_s remaining_map_units",
    "pickup_attempt": "weapon attempt",
    "pickup_confirmed": "weapon attempt delay_since_pickup_ms",
    "station_ready": "station stable_after_ms estimated_xy_map_units heading_deg targets",
    "aim_sample": "target dx_aim_units dy_aim_units evidence center_offset_from_arrow_px",
    "aim_move": "dx_aim_units dy_aim_units planned_ticks model_travel",
    "shot": "station target dx_aim_units dy_aim_units visible_center",
    "scope_shot": "target dx_scope_px dy_scope_px",
    "hit_seen": "station target delay_since_shot_ms",
    "station_end": "station cleared total shots_per_target",
    "hud": "view bullseyes heading_deg red_target_offsets_map_units marker_offset_map_units",
    "scope_wheel_hub": "hub_offset_from_scope_center_px visible_plates",
    "scope_target_sample": "target scope_model_xy_px screen_offset_px",
    "wheel_initial": "hub_xy_px fitted_deg visible_plates",
    "wheel_shot": "plate dx_scope_px dy_scope_px",
    "wheel_track": "remaining_plates hit_model fit_cost hub_xy_px predicted_deg fitted_deg rotation_rad_s visible_plates",
    "prefinish_hud": "shown_screen game_time_ms bullseyes penalties target_ms",
    "result": "frame_host_ms game_time_ms medal shown_screen",
    "controls_cleanup": "",
}


def require(ok, message):
    if not ok:
        raise ValueError(f"{COURSE}: {message}")


def payload_hash(value):
    payload = json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def button_holds(inputs):
    held = {}
    axes = {"left": [0, 0], "right": [0, 0]}
    holds = []
    for t, action, key, *values in inputs:
        if action == "stick":
            require(key in axes and len(values) == 2 and max(map(abs, values)) <= 1, "Invalid stick state")
            axes[key] = values
        elif action == "press":
            require(not values and key not in held, "Invalid button press")
            held[key] = t
        else:
            require(action == "release" and not values and key in held, "Button release without press")
            start = held.pop(key)
            holds.append([start, t, key, round(t - start, 3)])
    require(not held and all(axis == [0, 0] for axis in axes.values()), "Controller must end neutral")
    return sorted(holds)


def verify(log, folder, row):
    require(isinstance(log, dict) and log.keys() == {
        "schema", "course", "clock_origin", "source_sha256", "original_code_sha256",
        "result_metadata_sha256", "result_image_sha256", "time_ms", "medal", "gold_target_ms",
        "camera_model", "inputs", "events",
    }, "Unexpected log fields")
    require(log["schema"] == 1 and log["course"] == COURSE and log["clock_origin"] == "host_run_start",
            "Wrong course or clock")
    archive_path = f"arkiv/{COURSE}/{ROUND}"
    require(folder.name == ROUND and row["log"] == [f"{archive_path}/log.json"] and
            row["kode"] == f"{archive_path}/griffin_hook/spil.py", "Wrong archive or entry point")
    require(row["enhed"] == "ms" and row["guld"] == log["gold_target_ms"] == TARGET_MS, "Wrong gold target")
    require(row["resultat"] == log["time_ms"] == TIME_MS and log["medal"] == "gold", "Wrong result")
    require(log["source_sha256"] == SOURCE_SHA256 and
            log["result_image_sha256"] == row["billede_sha256"] == RESULT_SHA256 and
            log["result_metadata_sha256"] == RESULT_METADATA_SHA256, "Wrong source evidence hashes")
    require(log["original_code_sha256"] == ORIGINAL_CODE_SHA256, "Wrong original code revision")
    require(payload_hash(log["camera_model"]) == "947d43c4f76e079abed51f4ffc072842c0a3a2da146b8f114dbd61289ecf6f53",
            "Camera calibration differs from the export")

    inputs, events = log["inputs"], log["events"]
    require(payload_hash(inputs) == "d447d7a633b4dbc58561f8fc693f4f49a3ab730a3f88f7b2e2e114a6b0b73e38",
            "Controller rows differ from the recording")
    require(payload_hash(events) == "ae3725358ee83f65cd3487497a109e7f65b8725c23d868abfcad5a797ecedae4",
            "Observation rows differ from the export")
    require(all(e[0] in COLUMNS and len(e) == len(COLUMNS[e[0]].split()) + 2 for e in events),
            "Observation schema does not describe the export")
    require(all(a[1] <= b[1] for a, b in zip(events, events[1:])) and
            all(a[0] <= b[0] for a, b in zip(inputs, inputs[1:])), "Records out of order")
    require([e[2] for e in events if e[0] == "stage"] == STAGES, "Course stages are out of order")
    shots = [e[1] for e in events if e[0] in ("shot", "scope_shot", "wheel_shot")]
    triggers = [t for t, _, button, _ in button_holds(inputs) if button == "r2"]
    require(len(shots) == len(triggers) == 17 and
            all(abs(t - s) < 1 for t, s in zip(triggers, shots)), "Shot observations disagree with R2")
    captures = {e[2]: e[3] for e in events if e[0] == "capture"}
    require([e[2:] for e in events if e[0] == "result"] ==
            [[captures["after_finish_05"], TIME_MS, "gold", "COMPLETE"]], "Result frame does not match the archive")


def details(log, _folder):
    events = log["events"]
    hud = next(e for e in events if e[0] == "prefinish_hud")
    result = next(e for e in events if e[0] == "result")
    return {
        "location": "Griffin", "range": "Hook", "guide": GUIDE,
        "caution": ("Highlight Restart Challenge. Run once and inspect the result before any further input. "
                    "The original recording begins on Map and includes a Right tap. "
                    "Use the recorded inputs for analysis. On a new attempt read the game time and medal on COMPLETE."),
        "clock_origin": log["clock_origin"],
        "source_sha256": log["source_sha256"],
        "original_code_sha256": log["original_code_sha256"],
        "result_metadata_sha256": log["result_metadata_sha256"],
        "weapons": {"01-02": "Fairview Kalinga .50", "03": "Hillinger M306 (scoped)", "04": "Kozlov KVGA-12"},
        "camera_model": log["camera_model"],
        "result_evidence": {"screen": result[5], "time_ms": result[3], "medal": result[4],
                            "frame_host_ms": result[2], "sha256": log["result_image_sha256"]},
        "prefinish_hud": {"screen": hud[2], "frame_host_ms": hud[1], "time_ms": hud[3],
                          "bullseyes": hud[4], "penalties": hud[5], "target_ms": hud[6]},
        "inputs": [log["inputs"]],
        "input_columns": {key: ["host_elapsed_ms", *cols[1:]] for key, cols in ACTIONS.items()},
        "button_holds": button_holds(log["inputs"]),
        "button_hold_columns": ["press_host_ms", "release_host_ms", "button", "hold_ms"],
        "stages": [{"stage": e[2], "host_elapsed_ms": e[1], "since_route_start_ms": e[3]}
                   for e in events if e[0] == "stage"],
        "event_columns": {key: ["event", "host_elapsed_ms", *cols.split()] for key, cols in COLUMNS.items()},
        "nested_columns": {
            "waypoints_end.track": ["leg_elapsed_ms", "measured_xy_map_units", "minimap_anchor", "heading_deg",
                                    "position_error_xy_map_units"],
            "station_ready.targets": ["id", "standing", "arrow_dx_from_screen_center_px",
                                      "center_dy_from_arrow_px", "predicted_arrow_to_center_px"],
        },
        "measurement_notes": [
            "The host clock begins before any input. The last visible HUD game clock is 20.168 s. "
            "The COMPLETE result is 20.201 s. Frame capture and observation logging use the host clock.",
            "The left stick moves the character. The right stick moves the camera. Each value persists until "
            "the next event for that stick.",
            "Waypoints are planned coordinates. Track positions and headings come from the minimap and compass. "
            "The final position and coast speed are model estimates. XY uses east and north in map units. "
            "The route switches from station 01 coordinates to a finish-relative frame for the last leg. "
            "Track anchor m means the map marker, and rN means N matched red target dots.",
            "Aim units depend on the aiming view. The camera model describes the calibration used for the recording. "
            "Station 03's scope uses pixel offsets and the wheel model estimates rotation from visible plates.",
            "The waypoint callback stopped the first leg at the pickup and the last leg as the timer disappeared. "
            "The final input neutralizes movement after crossing. Cleanup follows the post-finish capture sequence.",
        ],
    }
