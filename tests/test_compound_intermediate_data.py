"""Check both parts of the archived Griffin Compound Intermediate round offline."""

import json
import unittest
from collections import Counter
from pathlib import Path

from motor.compound_intermediate import (
    LOG,
    RESULT_SHA256,
    SOURCE,
    SOURCE_HASHES,
    details,
    verify,
)

ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms", "guld": 60000, "resultat": 56142, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class CompoundIntermediateData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)

    def test_one_round_resumes_after_false_alarm_and_finishes_with_gold(self):
        timeline = self.data["timeline"]
        first_hud = timeline["finish_prompt"]
        self.assertEqual((first_hud["segment"], first_hud["source_frame_host_ms"]), (1, 73928.12))
        self.assertEqual((first_hud["bullseyes"], first_hud["penalties"], first_hud["red_target_markers"]), (23, 0, 0))
        self.assertEqual(first_hud["prompt"], "Reach the finish")
        pause = timeline["pause_after_target_10"]
        self.assertEqual((pause["source_frame_host_ms"], pause["tracker_reported_missing_target"]), (75061.45, "10"))
        self.assertTrue(pause["false_alarm"])
        self.assertFalse(timeline["resume_same_attempt"]["restart"])
        self.assertEqual(timeline["resume_same_attempt"]["bullseyes"], 23)
        self.assertEqual(self.data["setup"]["recorded_attempts"], 1)

        final_hud = self.data["final_active_hud"]
        self.assertEqual(final_hud, {
            "segment": 2, "source_frame_index": 262, "source_frame_host_ms": 5552.34,
            "time_ms": 56108, "bullseyes": 23, "penalties": 0, "gold_target_ms": 60000,
        })
        result = self.data["result_evidence"]
        self.assertEqual((result["segment"], result["source_frame_index"], result["source_frame_host_ms"]),
                         (2, 456, 8785.67))
        self.assertEqual(result["screen"], "COMPOUND - INTERMEDIATE COMPLETE")
        self.assertEqual((result["time_ms"], result["medal"], result["sha256"]), (56142, "gold", RESULT_SHA256))
        self.assertLessEqual(result["time_ms"], result["gold_target_ms"])
        self.assertLess(timeline["finish_door_push"]["reset_host_ms"], final_hud["source_frame_host_ms"])
        self.assertLess(final_hud["source_frame_host_ms"], timeline["first_frame_after_active_hud"]["source_frame_host_ms"])
        self.assertLess(timeline["first_frame_after_active_hud"]["source_frame_host_ms"], result["source_frame_host_ms"])
        self.assertLess(result["source_frame_host_ms"], timeline["final_reset"]["host_elapsed_ms"])

    def test_two_independent_clocks_preserve_source_row_order_and_hashes(self):
        self.assertEqual(self.data["clock_origin"], "per_segment_host_run_start")
        self.assertEqual(tuple(self.data["source_sha256"]), SOURCE_HASHES)
        self.assertEqual(self.data["original_code_sha256"], "eb72de0e0f7851211f008ca8c20d67e2e64ea7a1374233d98296a2e1873375d6")
        self.assertEqual([x["profile_sha256"] for x in self.data["segments"]], [
            "b495cee982555f3700a691311f2698abd15d4b39b35e6f4b984e1172cd811c27",
            "0a013c149017925ac9b025862596cee5c886bdbc466a23af312990f8f59bb43b",
        ])
        self.assertEqual([x["frames_written"] for x in self.data["segments"]], [4434, 681])
        self.assertEqual([x["frames_dropped"] for x in self.data["segments"]], [0, 0])
        self.assertEqual([len(x) for x in self.data["inputs"]], [1302, 95])
        self.assertEqual(Counter(row[1] for row in self.log["events"]), {1: 311, 2: 21})
        for segment, inputs, input_indexes in zip(self.data["segments"], self.data["inputs"],
                                                  self.data["input_source_row_indexes"], strict=True):
            with self.subTest(segment=segment["number"]):
                times = [None] * segment["source_rows"]
                self.assertEqual(sorted(set(input_indexes)), input_indexes)
                for index, row in zip(input_indexes, inputs, strict=True):
                    times[index] = row[0]
                event_times = (row[2] for row in self.log["events"] if row[1] == segment["number"])
                for index, elapsed in enumerate(times):
                    if elapsed is None:
                        times[index] = next(event_times)
                self.assertEqual(list(event_times), [])
                self.assertEqual(times, sorted(times))
                self.assertEqual(inputs[-1][1], "release_all")

    def test_controller_holds_and_finish_movement(self):
        first, second = self.data["inputs"]
        self.assertEqual(Counter(row[1] for row in first),
                         {"stick": 1201, "press": 50, "release": 49, "release_all": 2})
        self.assertEqual(Counter(row[1] for row in second),
                         {"stick": 91, "press": 1, "release": 1, "release_all": 2})
        holds, finish_holds = self.data["button_holds"]
        self.assertEqual([hold for hold in holds if hold[2] == "options"], [
            [1294.7, 1378.4, "options", 83.7, "release"], [73963.0, 74046.7, "options", 83.7, "release"],
        ])
        self.assertEqual(finish_holds, [[1302.0, 1385.4, "options", 83.4, "release"]])
        self.assertIn([70001.3, 73577.4, "l2", 3576.1, "release_all"], holds)
        self.assertIn([59426.5, 59509.9, "square", 83.4, "release"], holds)
        self.assertEqual(second[-4:], [
            [4681.4, "stick", "left", -1.0, -0.01], [5531.9, "stick", "left", 0.0, 0.0],
            [5532.1, "release_all"], [12533.2, "release_all"],
        ])
        shots = [event for event in self.log["events"] if event[0] == "shot"]
        triggers = [hold for hold in holds if hold[2] == "r2"]
        for shot, hold in zip(shots, triggers, strict=True):
            self.assertLessEqual(hold[0], shot[2])
            self.assertLess(shot[2], hold[1])
        self.assertEqual(len(shots), 24)

    def test_pickups_focus_camera_and_waypoints_match_their_columns(self):
        events = self.log["events"]
        for event in events:
            self.assertEqual(len(event), len(self.data["event_columns"][event[0]]), event[0])
        self.assertEqual([e[3:] for e in events if e[0] == "pickup_confirmed"], [
            ["Gil's Kalinga .50 Pistol", 1, 780.0], ["Duke 556 Assault Rifle", 1, 710.0],
            ["Moreland 850 Shotgun", 1, 1080.0],
        ])
        self.assertEqual([row["objective"] for row in self.data["setup"]["pickups"]],
                         ["Fairview Kalinga .50", "Duke 556", "Fortune & Son Moreland 850"])
        first_aim = self.data["setup"]["focus_preparation"]
        self.assertEqual((first_aim["meter"], first_aim["source_frame_index"]), ("full", 244))
        self.assertEqual([e[2:] for e in events if e[0] == "focus_toggle"], [
            [10479.0, True], [14123.8, False], [34488.9, True], [70582.0, True],
        ])
        self.assertEqual([e[4] for e in events if e[0] == "camera_turn"],
                         [56.1, 138.2, 151.0, 47.8, 132.0, -146.5, 165.6, -85.6, -60.2])
        self.assertEqual(sum(event[0] == "aim_correction" for event in events), 58)
        finish_waypoints, = [e for e in events if e[:2] == ["waypoints", 2]]
        self.assertEqual(finish_waypoints[4], [[139, -151], [112, -78], [85, -44], [17, -8], [-12, 6]])
        finish_track, = [e for e in events if e[:2] == ["waypoints_end", 2]]
        self.assertEqual(finish_track[-1][-1], [2050.0, [34, 3], "m", -61, [0, 3]])
        self.assertIn(["tracker_abort", 1, 75102.0, "RuntimeError", "target_missing", "10"], events)

    def test_verifier_rejects_changes_to_evidence_and_index(self):
        for key in ROW:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "index"):
                verify({**ROW, key: None}, self.log)
        for field in ("inputs", "events", "segments", "timeline", "final_active_hud", "result", "original_code_sha256"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "data differs"):
                verify(ROW, {**self.log, field: None})
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan"), "release_all"]]})


if __name__ == "__main__":
    unittest.main()
