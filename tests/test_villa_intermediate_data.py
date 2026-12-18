"""Verify the uninterrupted Griffin Villa Intermediate gold capture offline."""

import json
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path

from motor.villa_intermediate import FORMAT, LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify


ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms_tilbage", "guld": 50000, "resultat": 54574,
    "billede_sha256": RESULT_SHA256, "source_sha256": SOURCE_SHA256, "kode": SOURCE, "log": [LOG],
}


class VillaIntermediateData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)

    def test_one_uninterrupted_round_from_restart_to_confirmed_gold(self):
        setup = self.data["setup"]
        self.assertEqual((setup["recorded_attempts"], setup["focus_used"], setup["interrupted_by_pause"]),
                         (1, False, False))
        timeline = self.data["timeline"]
        self.assertEqual(timeline["start_in_map_pause"]["selected"], "Map")
        self.assertEqual(timeline["restart_selection"]["selected"], "Restart Challenge")
        self.assertEqual(timeline["start_line"]["source_frame_index"], 270)
        final_hud = self.data["final_active_hud"]
        self.assertEqual((final_hud["targets_remaining"], final_hud["targets_total"]), (0, 12))
        self.assertEqual((final_hud["rounds_in_magazine"], final_hud["rounds_in_reserve"]), (12, 0))
        self.assertEqual((final_hud["remaining_ms"], final_hud["displayed_medal_threshold_ms"]), (54574, 50000))
        result = self.data["result_evidence"]
        self.assertEqual(result["screen"], "VILLA - INTERMEDIATE COMPLETE")
        self.assertEqual((result["source_frame_index"], result["source_frame_host_ms"]), (2743, 47167.36))
        self.assertEqual((result["remaining_ms"], result["medal"], result["sha256"]), (54574, "gold", RESULT_SHA256))
        self.assertGreaterEqual(result["remaining_ms"], result["gold_target_ms"])
        self.assertLess(final_hud["source_frame_host_ms"], 42652.4)
        self.assertLess(42652.4, result["source_frame_host_ms"])
        self.assertLess(result["source_frame_host_ms"], 49684.3)

    def test_all_original_rows_keep_their_order_and_capture_links(self):
        self.assertEqual(self.log["format"], FORMAT)
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertEqual(self.data["source_manifest_sha256"],
                         "a7c714369bfafa08938849823985a0633c40369a69705f1774005f0c52fa3029")
        self.assertEqual(self.data["source_code_manifest_sha256"],
                         "d5707b2a33c91bcfd00f254ef5c1e152eff255d6a459080a0181401d3a9f0961")
        self.assertEqual(self.data["source_rows"], 544)
        self.assertEqual(self.data["clock_origin"], "host_run_start")
        self.assertEqual(self.data["original_code_sha256"], self.data["source_code_sha256"]["runde.py"])
        capture = self.data["capture"]
        self.assertEqual((capture["frames_written"], capture["frames_dropped"]), (2894, 0))
        inputs, = self.data["inputs"]
        events = self.log["events"]
        indexes = self.data["input_source_row_indexes"]
        self.assertEqual((len(inputs), len(events)), (367, 177))
        self.assertEqual(sorted(set(indexes)), indexes)
        rows = [None] * self.data["source_rows"]
        for index, row in zip(indexes, inputs, strict=True):
            rows[index] = row[0]
        event_times = iter(row[1] for row in events)
        for index, time in enumerate(rows):
            if time is None:
                rows[index] = next(event_times)
        self.assertEqual(list(event_times), [])
        self.assertEqual(rows, sorted(rows))
        for event in events:
            self.assertEqual(len(event), len(self.data["event_columns"][event[0]]), event[0])

        frames = {event[2]: event[3:] for event in events if event[0] == "capture"}
        self.assertEqual(len(frames), 51)
        for logged_ms, frame_index, frame_ms, digest in frames.values():
            self.assertLess(frame_index, capture["frames_written"])
            self.assertLessEqual(abs(Decimal(str(logged_ms)) - Decimal(str(frame_ms))), Decimal("0.05"))
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
        for reading in [*self.data["shot_hud"], *self.data["timeline"].values(), self.data["result_evidence"]]:
            self.assertEqual(frames[reading["checkpoint"]][1:],
                             [reading["source_frame_index"], reading["source_frame_host_ms"], reading["sha256"]])

    def test_holds_and_each_target_hud_follow_recorded_controller_edges(self):
        inputs, = self.data["inputs"]
        self.assertEqual(Counter(row[1] for row in inputs),
                         {"stick": 322, "press": 22, "release": 21, "release_all": 2})
        holds = self.data["button_holds"]
        self.assertEqual(Counter(hold[2] for hold in holds), {"right": 1, "cross": 1, "r2": 12, "l2": 4, "l3": 4})
        self.assertEqual(holds[:2], [
            [1946.6, 2031.1, "right", 84.5, "release"], [2229.3, 2312.8, "cross", 83.5, "release"],
        ])
        self.assertIn([36651.8, 42652.4, "l2", 6000.6, "release_all"], holds)
        self.assertEqual(inputs[-2:], [[42652.4, "release_all"], [49684.3, "release_all"]])
        self.assertEqual(self.data["stick_holds"][0], [5975.2, 6979.2, "left", 0.0, -1.0, 1004.0, "stick"])
        shots = [event for event in self.log["events"] if event[0] == "shot_confirmed"]
        triggers = [hold for hold in holds if hold[2] == "r2"]
        readings = self.data["shot_hud"]
        self.assertEqual([reading["remaining_ms"] for reading in readings],
                         [32990, 37289, 41654, 46052, 43221, 47353, 51617, 56082, 59877, 56411, 53150, 54574])
        for target, (shot, hold, hud) in enumerate(zip(shots, triggers, readings, strict=True), 1):
            self.assertEqual((shot[2], hud["target"], hud["targets_remaining"], hud["rounds_in_magazine"]),
                             (target, target, 12 - target, 24 - target))
            self.assertLess(shot[1], hold[0])
            self.assertLess(hold[1], hud["source_frame_host_ms"])
            self.assertTrue(85 <= hold[3] < 87)

    def test_adaptive_observations_preserve_stairs_and_final_aim_corrections(self):
        events = self.log["events"]
        self.assertEqual([event[2] for event in events if event[0] == "camera_turn"], [91.8, 104.5, -139])
        overlap, = [event for event in events if event[0] == "overlapping_arrows"]
        self.assertEqual(overlap[2], [[637, 302], [634, 387]])
        self.assertEqual([candidate[3] for candidate in overlap[3]], [0.83, 0.21])
        correction, = [event for event in events if event[0] == "door_correction"]
        self.assertEqual(correction[2], 606)
        self.assertAlmostEqual(correction[3], -0.07195, places=5)

        stairs, = [event for event in events if event[0] == "stairs_plan"]
        movement, camera, buttons, duration = stairs[2:]
        self.assertEqual([(round(t, 3), h, power) for t, h, power in movement],
                         [(0, 96, 1), (0.674, 14, 1), (3.744, -80, 1)])
        self.assertEqual(camera, [[0.17, 14, -8], [3.714, -80, 0], [4.224, -139, 0]])
        self.assertEqual((buttons[0][1:], round(duration, 3)), (["l3", 0.078], 4.424))
        foot, = [event for event in events if event[0] == "stair_foot"]
        top, = [event for event in events if event[0] == "stair_top"]
        self.assertEqual(foot[2], [162, 633, 35, 40, 650])
        self.assertLess(foot[1], top[1])
        self.assertEqual(top[4], [[-139, -34], [-27, -36]])
        upper = [event for event in events if event[0] == "upper_target_match" and event[2] == 12]
        self.assertEqual([event[4:6] for event in upper],
                         [[108, 29], [-73, -18], [61, 14], [-31, -5], [33, 4], [-7, -1], [2, 1]])
        self.assertIn(["await_result", 42652.1, 0], events)

    def test_verifier_rejects_changes_to_evidence_and_index(self):
        for key in ROW:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "index"):
                verify({**ROW, key: None}, self.log)
        for field in ("format", "inputs", "events", "timeline", "shot_hud", "final_active_hud", "result"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "data differs"):
                verify(ROW, {**self.log, field: None})
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan"), "release_all"]]})


if __name__ == "__main__":
    unittest.main()
