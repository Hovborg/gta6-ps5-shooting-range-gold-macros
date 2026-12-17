"""Verify the Zombie Advanced gold data without a game connection."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import unittest

from motor.zombie_advanced import LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify


ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "point", "guld": 8000, "resultat": 9300, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class ZombieAdvancedData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        self.data = details(self.log)

    def events(self, kind):
        columns = self.data["event_columns"][kind]
        return [
            dict(zip(columns, row, strict=True))
            for row in self.log["events"] if row[0] == kind
        ]

    def test_controller_rows_include_pre_restart_and_original_tail(self):
        verify(ROW, self.log)
        inputs, = self.data["inputs"]
        tail, = self.data["tail_inputs"]
        self.assertEqual(inputs[:4], [
            [33.3, "stick", "right", 0.5, 0.0], [133.8, "stick", "right", 0.0, 0.0],
            [1236.4, "press", "cross"], [1319.9, "release", "cross"],
        ])
        self.assertEqual(Counter(row[1] for row in inputs),
                         {"stick": 402, "press": 41, "release": 40})
        self.assertEqual(Counter(row[1] for row in tail),
                         {"stick": 135, "release": 1, "release_all": 1})
        self.assertEqual(tail[0], [82543.9, "stick", "right", 0.0, -1.0])
        self.assertEqual(tail[-2:], [[119825.5, "release", "l2"], [122332.0, "release_all"]])
        self.assertEqual(self.data["button_holds"][1], [5421.8, 119825.5, "l2", 114403.7])
        self.assertEqual(self.data["timeline"]["last_tracking_host_ms"], 81196.1)
        self.assertIsNone(self.data["timeline"]["first_fresh_complete_host_ms"])
        self.assertEqual(self.data["timeline"]["portable_verification"], "offline only")
        for row in inputs + tail:
            self.assertEqual(len(row), len(self.data["input_columns"][row[1]]))

    def test_all_trigger_and_reload_events_match_paired_input(self):
        for kind in self.data["event_columns"]:
            self.assertTrue(self.events(kind), kind)
        self.assertEqual(len(self.events("target_detected")), 43)
        triggers = self.events("trigger_hold")
        reloads = self.events("reload")
        self.assertEqual([row["hold_id"] for row in triggers], list(range(1, 34)))
        self.assertEqual([row["reload_id"] for row in reloads], list(range(1, 7)))
        for events, button in ((triggers, "r2"), (reloads, "square")):
            observed = [row for row in self.data["button_holds"] if row[2] == button]
            for event, hold in zip(events, observed, strict=True):
                self.assertEqual(hold, [event["press_host_ms"], event["release_host_ms"],
                                        button, event["hold_ms"]])
        for event in triggers:
            self.assertLessEqual(event["aim_host_ms"], event["press_host_ms"])
            self.assertLessEqual(event["release_host_ms"], event["host_elapsed_ms"])
            self.assertEqual(event["target_at_aim"][0], event["target_at_verdict"][0])
            self.assertEqual(event["points"], event["hud_after"][-1])
        self.assertEqual(Counter(row["inferred_outcome"] for row in triggers),
                         {"KK": 18, "H": 6, "HK": 4, "KH": 1, "-": 1, "K": 1, None: 1, "H-": 1})
        self.assertIsNone(triggers[30]["inferred_outcome"])
        self.assertEqual(triggers[30]["hud_before"], [5, 5, 8300])
        self.assertEqual(triggers[30]["hud_after"], [4, 1, 8700])
        self.assertEqual(triggers[-1]["points"], ROW["resultat"])
        self.assertEqual([row["ammo_model_before"] for row in reloads], [19, 21, 18, 18, 23, 23])

    def test_hud_and_complete_evidence(self):
        self.assertEqual(self.data["hud_samples"], [
            {"points": 8900, "remaining_ms": 4085, "multiplier": 4, "penalties": 0},
            {"points": 9300, "remaining_ms": 3482, "multiplier": 3, "penalties": 1},
            {"points": 9300, "remaining_ms": 1541, "multiplier": 3, "bullseyes": 13, "penalties": 1},
        ])
        self.assertEqual(self.events("tracked_hud")[-1], {
            "event": "tracked_hud", "points": 9300, "host_elapsed_ms": 81196.1,
            "tracked_remaining_ms": 1540, "multiplier": 3, "combo_fifths": 0,
            "crosshair_xy_px": [567, 439],
        })
        self.assertEqual(self.events("complete_capture")[0]["late_capture_frame_host_ms"], 122295.2)
        evidence = self.data["result_evidence"]
        self.assertEqual(evidence["screen"], "ZOMBIE - ADVANCED COMPLETE")
        self.assertEqual((evidence["medal"], evidence["points"], evidence["gold_target"]), ("gold", 9300, 8000))
        self.assertEqual(evidence["sha256"], RESULT_SHA256)
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertEqual(self.data["original_source_sha256"]["input.json"], SOURCE_SHA256)

    def test_rejects_index_inputs_outcome_and_provenance_tampering(self):
        with self.assertRaisesRegex(ValueError, "index does not match"):
            verify(dict(ROW, guld=7900), self.log)
        for field in ("inputs", "tail_inputs", "events", "source_sha256"):
            with self.subTest(field=field):
                log = deepcopy(self.log)
                if field in ("inputs", "tail_inputs"):
                    log[field][0][0] += 0.1
                elif field == "events":
                    next(row for row in log[field] if row[0] == "trigger_hold")[14] = "HH"
                else:
                    log[field] = "0" * 64
                with self.assertRaisesRegex(ValueError, "data differs"):
                    verify(ROW, log)
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan")]]})
