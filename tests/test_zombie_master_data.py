"""Verify the Zombie Master gold data without a game connection."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import unittest

from motor.zombie_master import LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify


ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "point", "guld": 10000, "resultat": 14825, "billede_sha256": RESULT_SHA256,
    "kode": SOURCE, "log": [LOG],
}


class ZombieMasterData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)

    def events(self, kind):
        columns = self.data["event_columns"][kind]
        return [dict(zip(columns, row, strict=True)) for row in self.log["events"] if row[0] == kind]

    def test_controller_rows_include_pre_restart_and_original_tail(self):
        inputs, = self.data["inputs"]
        tail, = self.data["tail_inputs"]
        self.assertEqual(inputs[:4], [
            [39.5, "stick", "right", 0.0, 1.0], [1640.1, "stick", "right", 0.0, 0.0],
            [1991.4, "stick", "right", 0.0, -1.0], [2591.8, "stick", "right", 0.0, 0.0],
        ])
        self.assertEqual(Counter(row[1] for row in inputs), {"stick": 303, "press": 50, "release": 49})
        self.assertEqual(Counter(row[1] for row in tail), {"stick": 135, "release": 1, "release_all": 1})
        self.assertEqual(tail[0], [80537.1, "stick", "right", 0.0, -1.0])
        self.assertEqual(tail[-2:], [[119490.6, "release", "l2"], [121995.0, "release_all"]])
        self.assertEqual(self.data["button_holds"][:2], [
            [6051.5, 6136.2, "cross", 84.7], [9921.4, 119490.6, "l2", 109569.2],
        ])
        timeline = self.data["timeline"]
        self.assertLess(inputs[-1][0], timeline["last_tracking_host_ms"])
        self.assertLess(timeline["last_tracking_host_ms"], tail[0][0])
        self.assertIsNone(timeline["first_fresh_complete_host_ms"])
        self.assertEqual(timeline["portable_stop"], "fresh COMPLETE after confirmed running clock")
        self.assertEqual(timeline["portable_verification"], "offline only")
        self.assertEqual(timeline["release_all_host_ms"], tail[-1][0])
        for row in inputs + tail:
            self.assertEqual(len(row), len(self.data["input_columns"][row[1]]))

    def test_trigger_and_reload_events_match_paired_input(self):
        triggers = self.events("trigger_hold")
        reloads = self.events("reload")
        self.assertEqual([row["hold_id"] for row in triggers], list(range(1, 42)))
        self.assertEqual([row["reload_id"] for row in reloads], list(range(1, 8)))
        for events, button in ((triggers, "r2"), (reloads, "square")):
            observed = [row for row in self.data["button_holds"] if row[2] == button]
            for event, hold in zip(events, observed, strict=True):
                self.assertEqual(hold, [event["press_host_ms"], event["release_host_ms"],
                                        button, event["hold_ms"]])
                self.assertLess(event["host_elapsed_ms"], event["press_host_ms"])
        for event in triggers:
            self.assertEqual(event["points"], event["hud_before"][-1])
            self.assertNotIn("inferred_outcome", event)
        self.assertEqual(triggers[0]["planned_cluster"], [
            [1, "D", 0.69, 662, 399, -5], [2, "D", 0.69, 722, 401, 0],
        ])
        self.assertEqual(Counter(len(row["planned_cluster"]) for row in triggers), {1: 31, 2: 10})
        self.assertEqual(triggers[-1]["hud_before"], [4, 3, 14425])
        self.assertEqual([row["ammo_model_before"] for row in reloads], [6, 7, 6, 7, 7, 7, 6])
        self.assertEqual({row["reason"] for row in reloads}, {"between_target_clusters"})

    def test_event_columns_and_group_estimates(self):
        counts = {kind: len(self.events(kind)) for kind in self.data["event_columns"]}
        self.assertEqual(counts, {
            "initial_heading": 1, "camera_turn": 2, "start_heading": 1, "start_camera_pose": 1,
            "aim_adjustment": 93, "tracked_hud": 47, "target_detected": 70, "trigger_hold": 41,
            "group_estimate": 17, "hidden_position_search": 10, "reload": 7, "complete_capture": 1,
        })
        self.assertEqual(set(counts), {event[0] for event in self.log["events"]})
        self.assertEqual([row["group_estimate"] for row in self.events("group_estimate")], [
            "2", "3", "4", "5", "5k", "6", "7", "7k", "8", "9", "10", "11", *(["12"] * 5),
        ])

    def test_hud_and_complete_evidence(self):
        self.assertEqual(self.data["hud_samples"], [
            {"video_elapsed_ms": 76000, "points": 14025, "remaining_ms": 10910, "multiplier": 4, "bullseyes": 39},
            {"video_elapsed_ms": 78000, "points": 14425, "remaining_ms": 8899, "multiplier": 4, "bullseyes": 40},
            {"video_elapsed_ms": 78500, "points": 14825, "remaining_ms": 8732, "multiplier": 4, "bullseyes": 41},
        ])
        self.assertEqual(self.events("tracked_hud")[-1], {
            "event": "tracked_hud", "points": 14825, "host_elapsed_ms": 78833.9,
            "tracked_remaining_ms": 8730, "multiplier": 4, "combo_fifths": 4,
            "crosshair_xy_px": [878, 395], "group_estimate": "12", "assigned_tracks_so_far": 0,
            "group_phase": "waiting",
        })
        self.assertEqual(self.events("complete_capture")[0]["late_capture_frame_host_ms"], 121969.6)
        evidence = self.data["result_evidence"]
        self.assertEqual(evidence["screen"], "ZOMBIE - MASTER COMPLETE")
        self.assertEqual((evidence["medal"], evidence["points"], evidence["gold_target"]), ("gold", 14825, 10000))
        self.assertEqual(evidence["sha256"], RESULT_SHA256)
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertEqual(self.data["original_source_sha256"]["input.json"], SOURCE_SHA256)

    def test_rejects_index_inputs_event_and_provenance_tampering(self):
        with self.assertRaisesRegex(ValueError, "index does not match"):
            verify(dict(ROW, guld=9900), self.log)
        for field in ("inputs", "tail_inputs", "events", "source_sha256"):
            with self.subTest(field=field):
                log = deepcopy(self.log)
                if field in ("inputs", "tail_inputs"):
                    log[field][0][0] += 0.1
                elif field == "events":
                    next(row for row in log[field] if row[0] == "trigger_hold")[8] = "99"
                else:
                    log[field] = "0" * 64
                with self.assertRaisesRegex(ValueError, "data differs"):
                    verify(ROW, log)
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "inputs": [[float("nan")]]})
