"""Check the Saloon Advanced gold archive without importing the game client."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import unittest

from motor.saloon_advanced import LOG, RESULT_SHA256, SOURCE, details, verify


ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "point", "guld": 6500, "resultat": 6650, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class SaloonAdvancedData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())

    def test_controller_rows_include_preparation_restart_focus_and_cleanup(self):
        verify(ROW, self.log)
        data = details(self.log)
        inputs, = data["inputs"]
        counts = Counter(action for _, action, *_ in inputs)
        self.assertEqual(counts, {"stick": 264, "press": 65, "release": 65, "release_all": 1})
        self.assertEqual(inputs[0], [55.6, "stick", "right", 0.5, 0.0])
        self.assertEqual(inputs[-1], [77924.6, "release_all"])
        self.assertEqual(data["button_holds"][:2],
                         [[3786.8, 3872.9, "cross", 86.1], [5073.5, 76519.5, "l2", 71446.0]])
        self.assertEqual(Counter(row[2] for row in data["button_holds"]),
                         {"cross": 1, "l2": 1, "r2": 40, "l3": 8, "r3": 8, "square": 7})
        self.assertEqual(data["focus_windows"], [[15882.1, 17854.2], [22576.1, 24355.7],
                                                 [62413.9, 63729.7], [67267.6, 68859.8]])
        for row in inputs:
            self.assertEqual(len(row), len(data["input_columns"][row[1]]))

    def test_shot_verdicts_align_with_trigger_and_score_updates(self):
        data = details(self.log)
        for event in self.log["events"]:
            self.assertEqual(len(event), len(data["event_columns"][event[0]]), event[0])
        score = [event for event in self.log["events"] if event[0] == "score"]
        shots = [event for event in self.log["events"] if event[0] == "shot"]
        triggers = [row for row in data["button_holds"] if row[2] == "r2"]
        self.assertEqual(len(shots), 40)
        self.assertEqual(len(score), 38)
        self.assertEqual(Counter(shot[6] for shot in shots), {"body": 25, "face": 13, "miss": 2})
        self.assertEqual([shot[4] for shot in shots if shot[6] == "miss"], [14, 13])
        self.assertEqual([shot[3] for shot in shots], list(range(1, 41)))
        self.assertTrue(all(down <= shot[2] <= up for shot, (down, up, _, _) in zip(shots, triggers, strict=True)))
        points = 0
        for _, observed_points, elapsed, change, shot_id in score:
            points += change
            shot = shots[shot_id - 1]
            self.assertEqual(points, observed_points)
            self.assertEqual(shot[7], change)
            self.assertLessEqual(shot[2], elapsed)
            self.assertLessEqual(elapsed, shot[10])
        self.assertEqual(points, ROW["resultat"])

    def test_final_hud_is_distinct_from_complete_evidence(self):
        data = details(self.log)
        self.assertEqual(data["hud_samples"], [
            {"points": 6250, "remaining_ms": 3149},
            {"points": 6650, "remaining_ms": 2881, "multiplier": 4, "penalties": 0},
        ])
        self.assertEqual(data["result_evidence"], {
            "screen": "SALOON - ADVANCED COMPLETE", "medal": "gold", "points": 6650, "gold_target": 6500,
            "outcomes": {"body": 25, "face": 13, "miss": 2}, "frame_host_ms": 77892.4, "sha256": RESULT_SHA256,
            "frame_sha256": "7b36e7cb12f19ff76c4b89fcd7229105e7639a0f04948fc5a7c09b496a55929a",
        })

    def test_rejects_altered_index_input_score_and_provenance(self):
        with self.assertRaisesRegex(ValueError, "index does not match"):
            verify(dict(ROW, guld=6250), self.log)
        for key in ("inputs", "events", "source_sha256"):
            with self.subTest(key=key):
                log = deepcopy(self.log)
                if key == "inputs":
                    log[key][0][0] += 0.1
                elif key == "events":
                    next(row for row in log[key] if row[0] == "score")[1] += 25
                else:
                    log[key] = "0" * 64
                with self.assertRaisesRegex(ValueError, "data differs"):
                    verify(ROW, log)
