"""Check the exported gold recording with no console or source files."""

import json
from pathlib import Path
import unittest

from motor.loop_advanced import COURSE, RESULT_SHA256, details, verify

ROOT = Path(__file__).resolve().parents[1]
LOG = f"arkiv/{COURSE}/Guldrunde-36-161/log.json"
ROW = {"log": [LOG], "enhed": "ms", "guld": 45000, "resultat": 36161, "billede_sha256": RESULT_SHA256}


class AdvancedData(unittest.TestCase):
    def setUp(self):
        path = ROOT / LOG
        self.folder = path.parent
        self.log = json.loads(path.read_bytes())

    def test_controller_rows_and_stage_schema(self):
        verify(self.log, self.folder, ROW)
        data = details(self.log, self.folder)
        self.assertEqual(data["clock_origin"], "host_run_start")
        self.assertEqual(data["opening_start_ms"], 3968.9)
        self.assertEqual(len(data["inputs"][0]), 1112)
        self.assertEqual(data["inputs"][0][:4], [
            [68.8, "press", "right"], [152.2, "release", "right"],
            [487.6, "press", "cross"], [571.2, "release", "cross"],
        ])
        for row in data["inputs"][0]:
            self.assertEqual(len(row), len(data["input_columns"][row[1]]))
        shots = [r for r in data["button_holds"] if r[2] == "r2"]
        self.assertEqual(len(shots), 32)
        self.assertEqual(shots[0], [6897.3, 6973.3, "r2", 76.0])
        self.assertEqual([x["stage"] for x in data["stages"] if x["stage"].startswith("station_")],
                         [f"station_{i:02}" for i in range(2, 8)])
        self.assertEqual(len(self.log["events"]), 284)

    def test_counters_and_finish_detector_disagree_on_when_round_ended(self):
        data = details(self.log, self.folder)
        self.assertEqual(data["result_evidence"], {
            "screen": "complete", "time_ms": 36161, "medal": "gold", "frame_host_ms": 63528.3,
            "sha256": RESULT_SHA256,
        })
        hud = data["prefinish_hud"]
        self.assertEqual((hud["time_ms"], hud["bullseyes"], hud["penalties"], hud["target_ms"]),
                         (35794, 31, 0, 45000))
        checks = [e for e in self.log["events"] if e[0] == "finish_check"]
        self.assertEqual([e[4] for e in checks], [False, False, False])
        self.assertEqual([e[5] for e in checks], ["reach_finish", "complete", "complete"])
        self.assertTrue(all(e[0] != "board" for e in self.log["events"]))

    def test_rejects_another_source_or_altered_recording(self):
        for key, index, col, value in [
            ("source_sha256", None, None, "0" * 64),
            ("inputs", 1, 1, "press"),
            ("events", 2, 2, 0),
        ]:
            with self.subTest(key=key):
                log = json.loads((self.folder / "log.json").read_bytes())
                if index is None:
                    log[key] = value
                else:
                    log[key][index][col] = value
                with self.assertRaises(ValueError):
                    verify(log, self.folder, ROW)
        with self.assertRaises(ValueError):
            verify(self.log, self.folder, dict(ROW, guld=40000))
