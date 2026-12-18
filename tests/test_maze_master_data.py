"""Check the archived Griffin Maze Master gold data offline."""

import json
import unittest
from collections import Counter
from pathlib import Path

from motor.maze_master import LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify

ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms", "guld": 40000, "resultat": 35788, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class MazeMasterData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)

    def test_complete_screen_follows_hud_exit_and_confirms_gold_time(self):
        self.assertEqual(self.data["final_active_hud"], {
            "source_frame_host_ms": 56843.81, "time_ms": 35755, "bullseyes": 20,
            "penalties": 0, "gold_target_ms": 40000,
        })
        result = self.data["result_evidence"]
        self.assertEqual(result["source_frame_host_ms"], 60110.46)
        self.assertEqual(result["screen"], "MAZE - MASTER COMPLETE")
        self.assertEqual((result["time_ms"], result["medal"]), (35788, "gold"))
        self.assertLessEqual(result["time_ms"], result["gold_target_ms"])
        self.assertEqual(result["sha256"], RESULT_SHA256)
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)

        menu = self.data["menu_evidence"]
        self.assertEqual((menu["best_time_ms"], menu["medal"]), (result["time_ms"], result["medal"]))
        self.assertEqual(menu["weapon_classes"], ["pistol", "shotgun", "rifle"])
        timeline = self.data["timeline"]
        self.assertEqual(timeline["first_hud_exit_host_ms"], 56860.48)
        self.assertEqual(timeline["first_legible_complete_host_ms"], 56993.81)
        self.assertLess(timeline["first_hud_exit_host_ms"], timeline["last_leg_neutral_host_ms"])
        self.assertLess(timeline["last_leg_neutral_host_ms"], timeline["first_legible_complete_host_ms"])
        self.assertLess(timeline["first_legible_complete_host_ms"], result["source_frame_host_ms"])
        self.assertLess(result["source_frame_host_ms"], timeline["last_controller_reset_host_ms"])

    def test_all_controller_inputs_from_map_through_final_resets(self):
        inputs, = self.data["inputs"]
        self.assertEqual(self.data["clock_origin"], "host_run_start")
        self.assertIn("Map highlighted", self.data["setup"]["recorded_start"])
        self.assertIn("Restart Challenge highlighted", self.data["setup"]["portable_start"])
        self.assertEqual(Counter(row[1] for row in inputs), {
            "stick": 827, "press": 42, "release": 42, "release_all": 2,
        })
        self.assertEqual(inputs, sorted(inputs, key=lambda row: row[0]))
        self.assertEqual(self.data["button_holds"][:2], [
            [1333.1, 1416.6, "right", 83.5], [1710.1, 1793.6, "cross", 83.5],
        ])
        self.assertEqual(inputs[-2:], [[60132.6, "release_all"], [60146.1, "release_all"]])
        for stick in ("left", "right"):
            last_sample = next(row for row in reversed(inputs) if row[1:3] == ["stick", stick])
            self.assertEqual(last_sample[-2:], [0.0, 0.0])
        pickups = [event for event in self.log["events"] if event[0] == "pickup_confirmed"]
        self.assertEqual([row[2:] for row in pickups], [
            ["pistol", 1, 740.0], ["shotgun", 1, 670.0], ["assault rifle", 1, 670.0],
        ])
        self.assertEqual(sum(hold[2] == "l1" for hold in self.data["button_holds"]), len(pickups))

    def test_one_trigger_per_target_with_recoil_measurements_only_at_01_to_03(self):
        events = self.log["events"]
        shots = [event for event in events if event[0] in ("shot", "rifle_shot")]
        holds = self.data["button_holds"]
        triggers = [hold for hold in holds if hold[2] == "r2"]
        self.assertEqual(Counter(event[2] for event in shots), {"01": 4, "02": 5, "03": 4, "04": 8, "05": 3})
        for shot, hold in zip(shots, triggers, strict=True):
            self.assertLessEqual(hold[0], shot[1])
            self.assertLessEqual(shot[1], hold[0] + 1)
            self.assertLess(shot[1], hold[1])
            if shot[0] == "rifle_shot":
                self.assertLess(shot[4], shot[1])

        self.assertEqual(self.data["original_tracking"], {
            "finish_detected": True, "pause_after_run": False, "recoil_measurement_mode": True,
        })
        waits = [event[1:] for event in events if event[0] == "recoil_wait"]
        self.assertEqual(waits, [[10694.0, "01", 600], [17928.0, "02", 600], [27663.0, "03", 880]])
        inputs, = self.data["inputs"]
        for time, station, delay in waits:
            first_shot = next(shot for shot in shots if shot[2] == station)
            self.assertEqual(time, first_shot[1])
            first_movement = next(row for row in inputs if row[0] > time and row[1:3] == ["stick", "right"]
                                  and row[3:] != [0.0, 0.0])
            self.assertGreaterEqual(first_movement[0] - time, delay)

        setup = self.data["setup"]
        self.assertEqual(setup["pistol_pickup_prompt"], "Gil's Kalinga .50 Pistol")
        self.assertEqual(setup["shotgun_objective"], "Fortune & Son Moreland 850")
        self.assertEqual(setup["weapons"], {
            "pistol": "Fairview Kalinga .50", "shotgun": "Moreland 850 Shotgun",
            "assault rifle": "Duke 556 Assault Rifle",
        })
        self.assertEqual([station["bullseyes_after_station"] for station in setup["stations"]], [4, 9, 13, 19, 20])

    def test_route_aim_and_focus_observations_match_their_columns(self):
        events = self.log["events"]
        self.assertEqual(events, sorted(events, key=lambda event: event[1]))
        self.assertEqual(len(events), 270)
        for event in events:
            self.assertEqual(len(event), len(self.data["event_columns"][event[0]]), event[0])
        self.assertEqual([event[2] for event in events if event[0] == "stage"], [
            "move_to_pistol_and_station_01", "station_01",
            "move_to_station_02", "station_02", "move_to_shotgun_and_station_03", "station_03",
            "move_to_rifle_and_station_04", "station_04", "station_05_from_rifle_table", "move_to_finish",
        ])
        self.assertEqual(sum(event[0] == "waypoints" for event in events), 5)
        finish, = [event for event in events if event[0] == "finish_marker_track"]
        self.assertEqual(finish[2][0], [20.0, -150.6, True, -159.9])
        self.assertEqual(finish[2][-1], [2000.0, -163.3, True, -159.9])
        self.assertLess(finish[1], self.data["timeline"]["last_leg_neutral_host_ms"])
        self.assertEqual([event for event in events if event[0].startswith("focus_")], [
            ["focus_ready", 5398.5, None, 400.0], ["focus_toggle", 36077.0, True],
        ])
        station02, = [event for event in events if event[0] == "station_ready" and event[2] == "02"]
        self.assertEqual([target[2] for target in station02[6]], ["head", "body", "body", "body", "head"])

    def test_verifier_rejects_changes_to_evidence_and_index(self):
        for key in ROW:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "index"):
                verify({**ROW, key: None}, self.log)
        for field in ("inputs", "events", "final_active_hud", "result", "menu", "original_code_sha256"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "data differs"):
                verify(ROW, {**self.log, field: None})
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan"), "release_all"]]})


if __name__ == "__main__":
    unittest.main()
