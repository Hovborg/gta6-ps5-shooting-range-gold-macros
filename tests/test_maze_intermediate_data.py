"""Verify the Griffin Maze Intermediate gold data without a game connection."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import unittest

from motor.maze_intermediate import LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify


ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms", "guld": 35000, "resultat": 34277, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class MazeIntermediateData(unittest.TestCase):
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
            "source_frame_host_ms": 51694.92, "time_ms": 34244, "bullseyes": 22,
            "penalties": 0, "gold_target_ms": 35000,
        })
        self.assertLess(hud["source_frame_host_ms"], timeline["first_finish_capture_host_ms"])
        self.assertLess(timeline["first_finish_capture_host_ms"], timeline["first_fresh_complete_host_ms"])
        self.assertEqual(timeline["first_fresh_complete_host_ms"], 51853)
        self.assertEqual(self.data["setup"]["weapons"]["scoped rifle"], "Hillinger M306")
        self.assertEqual(result["screen"], "MAZE - INTERMEDIATE COMPLETE")
        self.assertEqual(result["time_ms"], menu["best_time_ms"])
        self.assertEqual(result["medal"], menu["medal"])
        self.assertEqual((result["time_ms"], result["medal"]), (34277, "gold"))
        self.assertLessEqual(result["time_ms"], result["gold_target_ms"])
        self.assertEqual(result["sha256"], RESULT_SHA256)
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertFalse(self.data["original_tracking"]["complete_detected"])

    def test_controller_rows_keep_separate_clocks_and_the_post_run_pause(self):
        inputs, = self.data["inputs"]
        tail, = self.data["tail_inputs"]
        prep = self.data["focus_preparation"]
        self.assertEqual(prep["clock_origin"], "host_preparation_start")
        self.assertEqual(prep["button_holds"], [
            [409.8, 493.3, "right", 83.5], [833.8, 917.1, "cross", 83.3],
        ])
        self.assertEqual(prep["inputs"][-1], [88778.9, "release_all"])
        self.assertEqual(Counter(row[1] for row in inputs), {"stick": 807, "press": 47, "release": 47})
        self.assertEqual(inputs[-1], [51744.9, "stick", "left", 0.0, 0.0])
        self.assertEqual(tail, [
            [57782.3, "release_all"], [57929.9, "press", "options"],
            [58013.2, "release", "options"], [58750.0, "release_all"],
        ])
        for rows in (prep["inputs"], inputs + tail):
            self.assertEqual(rows, sorted(rows, key=lambda row: row[0]))
        for stick in ("left", "right"):
            last_stick = next(row for row in reversed(inputs) if row[1:3] == ["stick", stick])
            self.assertEqual(last_stick[-2:], [0.0, 0.0])

    def test_shot_rows_are_linked_to_trigger_holds_and_target_six_recovery(self):
        shots = [row for row in self.log["events"] if row[0] == "shot"]
        triggers = [hold for hold in self.data["button_holds"] if hold[2] == "r2"]
        self.assertEqual(Counter(row[2] for row in shots), {"01": 4, "02": 5, "03": 4, "04": 9, "05": 3})
        for event, hold in zip(shots, triggers, strict=True):
            self.assertLessEqual(hold[0], event[1])
            self.assertLessEqual(event[1], hold[0] + 1)
            self.assertLess(event[1], hold[1])
        self.assertEqual([row[3] for row in shots if row[2] == "04"], [1, 2, 3, 5, 6, 8, 7, 4, 6])
        still_standing = [row for row in self.log["events"] if row[0] == "targets_still_standing"]
        self.assertEqual(still_standing, [["targets_still_standing", 36805.9, "04", [6]]])
        self.assertEqual(self.data["original_tracking"]["station_04_last_pass_counter"], 1)

    def test_focus_toggles_overlap_aim_and_release_both_stick_buttons(self):
        focus = self.data["timeline"]["focus_toggle_host_ms"]
        self.assertEqual(focus, [28245.8, 34464.0])
        holds = self.data["button_holds"]
        aim, = [hold for hold in holds if hold[2] == "l2" and hold[0] < focus[0] < focus[1] < hold[1]]
        toggle_holds = [hold for hold in holds if hold[2] in ("l3", "r3") and aim[0] < hold[0] < aim[1]]
        self.assertEqual(toggle_holds, [
            [28162.4, 28245.6, "l3", 83.2], [28162.8, 28245.8, "r3", 83.0],
            [34380.5, 34463.9, "l3", 83.4], [34381.3, 34464.0, "r3", 82.7],
        ])

    def test_route_and_focus_preparation_have_described_observation_fields(self):
        columns = self.data["event_columns"]
        for event in self.log["events"] + self.data["focus_preparation"]["events"]:
            self.assertEqual(len(event), len(columns[event[0]]), event[0])
        self.assertEqual(
            [row[2] for row in self.log["events"] if row[0] == "stage"],
            [
                "move_to_pistol_and_station_01", "station_01",
                "move_to_station_02", "station_02", "move_to_shotgun_and_station_03", "station_03",
                "move_to_rifle_and_station_04", "station_04", "station_05_from_rifle_table",
                "move_to_finish", "route_end",
            ],
        )
        finish, = [row for row in self.log["events"] if row[0] == "finish_marker_track"]
        self.assertTrue(finish[2][0][2])
        self.assertFalse(finish[2][-1][2])

    def test_verifier_rejects_changes_to_evidence_and_index(self):
        for key in ROW:
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "index"):
                    verify({**ROW, key: None}, self.log)
        for field in ("inputs", "tail_inputs", "focus_preparation", "final_active_hud", "result", "events"):
            with self.subTest(field=field):
                log = deepcopy(self.log)
                log.pop(field)
                with self.assertRaisesRegex(ValueError, "data differs"):
                    verify(ROW, log)
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan"), "release_all"]]})


if __name__ == "__main__":
    unittest.main()
