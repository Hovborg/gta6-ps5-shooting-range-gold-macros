"""Verify the single archived Compound Master attempt offline."""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

from motor.compound_master import LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify

ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms", "guld": 55000, "resultat": 54953, "billede_sha256": RESULT_SHA256,
    "source_sha256": SOURCE_SHA256, "kode": SOURCE, "log": [LOG],
}


class CompoundMasterData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)
        self.inputs = self.data["inputs"][0]
        self.events = self.log["events"]

    def events_of(self, kind):
        return [event for event in self.events if event[0] == kind]

    def test_one_attempt_from_barrier_through_result_and_release(self):
        setup = self.data["setup"]
        self.assertEqual(setup["recorded_attempts"], 1)
        self.assertFalse(setup["paused_during_attempt"])
        self.assertIn("already unpaused", self.data["measurement_notes"][0])
        self.assertIn("Map highlighted", setup["portable_start"])
        self.assertEqual(self.inputs[0], [2275.4, "stick", "right", -1.0, -0.0])
        self.assertEqual(setup["focus_preparation"]["ready_after_camera_alignment"]["source_frame_index"], 107)
        self.assertEqual(self.data["timeline"]["first_leg_host_ms"], 3189.3)
        self.assertEqual(self.data["final_active_hud"], {
            "source_frame_index": 4333, "source_frame_host_ms": 73595.26,
            "time_ms": 54919, "gold_target_ms": 55000, "bullseyes": 20, "penalties": 0,
        })
        self.assertEqual(self.data["timeline"]["first_frame_after_active_hud"], {
            "source_frame_index": 4334, "source_frame_host_ms": 73611.93,
        })
        self.assertEqual(self.data["result_evidence"], {
            "screen": "COMPOUND - MASTER COMPLETE", "medal": "gold", "time_ms": 54953,
            "gold_target_ms": 55000, "margin_ms": 47, "finish_detected": True,
            "source_frame_index": 4637, "source_frame_host_ms": 78661.91, "sha256": RESULT_SHA256,
        })
        post_finish = [e for e in self.events_of("capture") if e[2].startswith("post_finish_")]
        self.assertEqual(len(post_finish), 12)
        self.assertEqual(post_finish[9][4:], [4637, 78661.91, RESULT_SHA256])
        self.assertEqual(self.inputs[-2:], [[73647.0, "release_all"], [79691.7, "release_all"]])
        self.assertEqual(self.events[-1], ["stage", 79691.5, "complete", 76500.0])

    def test_source_rows_and_reference_frames_preserve_recording_order(self):
        self.assertEqual(self.data["clock_origin"], "host_run_start")
        input_indexes = self.data["input_source_row_indexes"]
        self.assertEqual(sorted(set(input_indexes)), input_indexes)
        self.assertEqual(Counter(row[1] for row in self.inputs),
                         {"stick": 1649, "press": 43, "release": 43, "release_all": 2})
        self.assertEqual(len(self.events), 345)
        ordered_times = [None] * self.log["source_rows"]
        for index, row in zip(input_indexes, self.inputs, strict=True):
            ordered_times[index] = row[0]
        event_times = iter(row[1] for row in self.events)
        for index, time in enumerate(ordered_times):
            if time is None:
                ordered_times[index] = next(event_times)
        self.assertEqual(list(event_times), [])
        self.assertEqual(len(ordered_times), 2082)
        self.assertEqual(ordered_times, sorted(ordered_times))
        for event in self.events:
            self.assertEqual(len(event), len(self.data["event_columns"][event[0]]), event)

        frames = self.log["frame_host_ms"]
        self.assertEqual(len(frames), 4699)
        self.assertEqual(self.data["capture"]["frames_dropped"], 0)
        self.assertTrue(all(b > a for a, b in zip(frames, frames[1:])))
        self.assertEqual(len(self.events_of("capture")), 51)
        for event in self.events_of("capture"):
            self.assertEqual(event[5], frames[event[4]])
            self.assertLessEqual(abs(event[3] - event[5]), .051)
        for event in self.events_of("aim_confirmed"):
            self.assertLessEqual(abs(event[5] - frames[event[6]]), .051)

    def test_pickups_focus_shot_feedback_and_finish_route(self):
        self.assertEqual([event[2:] for event in self.events_of("pickup_confirmed")], [
            ["Duke 1922", 1, 740.0], ["Kozlov KVGA-12", 1, 710.0], ["Duke 556", 1, 1080.0],
        ])
        self.assertEqual(self.events_of("focus"), [["focus", 62311.7, True], ["focus", 67451.0, False]])
        holds = self.data["button_holds"]
        self.assertEqual(Counter(row[2] for row in holds), {"r2": 20, "l3": 10, "l2": 8, "l1": 3, "r3": 2})
        presses = [hold for hold in holds if hold[2] == "r2"]
        for shot, confirmed, hold in zip(self.events_of("shot"), self.events_of("aim_confirmed"), presses,
                                         strict=True):
            self.assertEqual(shot[2:4], confirmed[2:4])
            self.assertLess(confirmed[1], hold[0])
            self.assertIn(round(shot[1] - hold[0], 1), (0.0, 0.1))
            self.assertLess(shot[1], hold[1])
        self.assertEqual(len(self.events_of("hit_feedback")), 13)

        counts = [5, 2, 2, 3, 2, 2, 4]
        for event, count in zip(self.events_of("station_result"), counts, strict=True):
            self.assertEqual(event[3:], [count, count, [1] * count])
        self.assertEqual([event[3] for event in self.events_of("hud") if event[2].endswith("_exit")],
                         [5, 7, 8, 11, 14, 16, 20])
        self.assertEqual(len(self.events_of("camera_turn")), 10)
        self.assertEqual(len(self.events_of("route_end")), 10)
        self.assertEqual(self.events_of("route_plan")[-1], [
            "route_plan", 68668.6, [164, 0],
            [[164, 0], [192, 26], [206, -6], [173, -52], [145, -42], [77, -6], [37, -2], [0, 0]],
        ])
        self.assertEqual(self.events_of("finish_marker_track")[-1][2][-1], [670.0, -98.8, True, -100.4])

    def test_manifest_and_pinned_export_detect_changes(self):
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertEqual(self.data["source_manifest_sha256"],
                         "086ab88db88d309ebbd636430951c12aeebce816821e3cfc4a590869467b321f")
        self.assertEqual(self.data["original_code_bundle_sha256"],
                         "4180341da99df3c6708a0e46e6e48e39d46b1dc97d88fa242c9e48f310bc5a23")
        archive = self.data["original_archive_sha256"]
        self.assertEqual(Counter(kind for kind, _ in archive),
                         {"code": 43, "log": 3, "still": 52, "template": 18, "video": 1})
        self.assertEqual(archive[24], ["still", RESULT_SHA256])
        self.assertEqual(archive[41], ["log", SOURCE_SHA256])
        self.assertEqual([digest for kind, digest in archive if kind == "code"], self.data["original_code_sha256"])
        self.assertTrue(all(re.fullmatch(r"[a-f0-9]{64}", digest) for _, digest in archive))

        with self.assertRaisesRegex(ValueError, "index does not match"):
            verify({**ROW, "source_sha256": "0" * 64}, self.log)
        with self.assertRaisesRegex(ValueError, "data differs"):
            verify(ROW, {**self.log, "inputs": self.inputs[:-1]})
        with self.assertRaisesRegex(ValueError, "data differs"):
            verify(ROW, {**self.log, "original_archive_sha256": archive[::-1]})
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "events": [float("nan")]})
