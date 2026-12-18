"""Verify the Griffin Maze Advanced gold data without a game connection."""

import json
import unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path

from motor.maze_advanced import (
    LOG,
    RESULT_SHA256,
    SOURCE,
    SOURCE_SHA256,
    details,
    verify,
)

ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms", "guld": 35000, "resultat": 34618, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class MazeAdvancedData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)

    def test_complete_and_menu_confirm_gold_after_the_last_hud(self):
        hud = self.data["final_active_hud"]
        result = self.data["result_evidence"]
        menu = self.data["menu_evidence"]
        timeline = self.data["timeline"]
        self.assertEqual(hud, {
            "source_frame_host_ms": 85653.94, "time_ms": 34585, "bullseyes": 17,
            "penalties": 0, "gold_target_ms": 35000,
        })
        self.assertEqual(timeline["first_hud_exit_host_ms"], 85670.6)
        self.assertLess(hud["source_frame_host_ms"], timeline["first_hud_exit_host_ms"])
        self.assertLess(timeline["first_hud_exit_host_ms"], timeline["last_leg_neutral_host_ms"])
        self.assertLess(timeline["last_leg_neutral_host_ms"], timeline["first_full_complete_match_host_ms"])
        self.assertLess(timeline["first_full_complete_match_host_ms"], result["source_frame_host_ms"])
        self.assertEqual(timeline["first_full_complete_match_host_ms"], 85837.27)
        self.assertEqual(result["source_frame_host_ms"], 88920.59)
        self.assertEqual(result["screen"], "MAZE - ADVANCED COMPLETE")
        self.assertEqual((result["time_ms"], result["medal"]), (34618, "gold"))
        self.assertLessEqual(result["time_ms"], hud["gold_target_ms"])
        self.assertEqual(result["time_ms"], menu["best_time_ms"])
        self.assertEqual(result["medal"], menu["medal"])
        self.assertEqual(menu["weapon_classes"], ["pistol", "shotgun", "rifle"])
        self.assertEqual(result["sha256"], RESULT_SHA256)
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertTrue(self.data["original_tracking"]["finish_detected"])
        self.assertFalse(self.data["original_tracking"]["pause_after_run"])

    def test_controls_share_one_clock_from_map_to_both_final_resets(self):
        inputs, = self.data["inputs"]
        self.assertEqual(self.data["clock_origin"], "host_run_start")
        self.assertIn("Map highlighted", self.data["setup"]["recorded_start"])
        self.assertIn("Restart Challenge highlighted", self.data["setup"]["portable_start"])
        self.assertEqual(Counter(row[1] for row in inputs), {
            "stick": 783, "press": 42, "release": 42, "release_all": 2,
        })
        self.assertEqual(inputs, sorted(inputs, key=lambda row: row[0]))
        self.assertEqual(self.data["button_holds"][:2], [
            [1318.6, 1402.3, "right", 83.7], [1694.1, 1777.4, "cross", 83.3],
        ])
        self.assertEqual(inputs[-2:], [[88951.2, "release_all"], [88965.4, "release_all"]])
        for stick in ("left", "right"):
            last_stick = next(row for row in reversed(inputs) if row[1:3] == ["stick", stick])
            self.assertEqual(last_stick[-2:], [0.0, 0.0])

    def test_focus_charge_and_activation_share_the_route_input_clock(self):
        timeline = self.data["timeline"]
        inputs, = self.data["inputs"]
        nudges = [row for row in inputs
                  if 1777.4 < row[0] < timeline["focus_ready_host_ms"] and row[1] == "stick"]
        self.assertEqual([row[3] for row in nudges], [
            0.65, 0.0, -0.65, 0.0, 0.65, 0.0, -0.65, 0.0, -0.6882, 0.0,
        ])
        self.assertEqual(timeline["route_start_host_ms"], 37011.2)
        events = self.log["events"]
        self.assertEqual([event for event in events if event[0] == "focus_ready"],
                         [["focus_ready", 36999.5, 0.984, 31900.0]])
        active, = timeline["focus_toggle_host_ms"]
        self.assertEqual([event for event in events if event[0] == "focus_toggle"],
                         [["focus_toggle", active, True]])
        holds = self.data["button_holds"]
        aim, = [hold for hold in holds if hold[2] == "l2" and hold[0] < active < hold[1]]
        toggles = [hold for hold in holds if hold[2] in ("l3", "r3") and aim[0] < hold[0] < aim[1]]
        self.assertEqual(toggles, [
            [64930.6, 65013.7, "l3", 83.1], [64931.5, 65013.7, "r3", 82.2],
        ])

    def test_trigger_holds_match_all_five_station_counts(self):
        shots = [event for event in self.log["events"] if event[0] in ("shot", "rifle_shot")]
        triggers = [hold for hold in self.data["button_holds"] if hold[2] == "r2"]
        self.assertEqual(Counter(event[2] for event in shots), {"01": 4, "02": 5, "03": 4, "04": 8, "05": 3})
        for event, hold in zip(shots, triggers, strict=True):
            self.assertLessEqual(hold[0], event[1])
            self.assertLessEqual(event[1], hold[0] + 1)
            self.assertLess(event[1], hold[1])
            if event[0] == "rifle_shot":
                self.assertLess(event[4], event[1])
        stations = self.data["setup"]["stations"]
        self.assertEqual([station["bullseyes_after_station"] for station in stations], [4, 6, 10, 16, 17])
        self.assertEqual(self.data["setup"]["weapons"]["assault rifle"], "Duke 556 Assault Rifle")

    def test_route_and_aim_observations_have_documented_fields(self):
        events = self.log["events"]
        for event in events:
            self.assertEqual(len(event), len(self.data["event_columns"][event[0]]), event[0])
        self.assertEqual([row[2] for row in events if row[0] == "stage"], [
            "move_to_pistol_and_station_01", "station_01",
            "move_to_station_02", "station_02", "move_to_shotgun_and_station_03", "station_03",
            "move_to_rifle_and_station_04", "station_04", "station_05_from_rifle_table", "move_to_finish",
        ])
        self.assertEqual(sum(event[0] == "waypoints" for event in events), 5)
        finish, = [row for row in events if row[0] == "finish_marker_track"]
        self.assertEqual(finish[2][0], [10.0, -150.4, True, -159.9])
        self.assertEqual(finish[2][-1], [1840.0, -164.6, True, -159.9])
        self.assertLess(finish[1], self.data["timeline"]["last_leg_neutral_host_ms"])

    def test_verifier_rejects_changes_to_evidence_and_index(self):
        for key in ROW:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "index"):
                verify({**ROW, key: None}, self.log)
        for field in ("inputs", "events", "final_active_hud", "result", "menu", "original_code_sha256"):
            with self.subTest(field=field):
                log = deepcopy(self.log)
                log.pop(field)
                with self.assertRaisesRegex(ValueError, "data differs"):
                    verify(ROW, log)
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan"), "release_all"]]})


if __name__ == "__main__":
    unittest.main()
