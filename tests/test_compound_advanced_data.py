"""Verify the single archived Compound Advanced attempt offline."""

import json
import unittest
from collections import Counter
from pathlib import Path

from motor.compound_advanced import LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256, details, verify

ROOT = Path(__file__).resolve().parents[1]
ROW = {
    "enhed": "ms", "guld": 45000, "resultat": 41320, "billede_sha256": RESULT_SHA256,
    "source_sha256": SOURCE_SHA256, "kode": SOURCE, "log": [LOG],
}


class CompoundAdvancedData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((ROOT / LOG).read_bytes())
        verify(ROW, self.log)
        self.data = details(self.log)
        self.inputs = self.data["inputs"][0]
        self.events = self.log["events"]

    def events_of(self, kind):
        return [event for event in self.events if event[0] == kind]

    def test_one_attempt_from_map_through_result_and_release(self):
        self.assertEqual(self.data["setup"]["recorded_attempts"], 1)
        self.assertFalse(self.data["setup"]["paused_during_attempt"])
        self.assertEqual(self.inputs[:4], [
            [1366.5, "press", "right"], [1450.2, "release", "right"],
            [1746.5, "press", "cross"], [1830.3, "release", "cross"],
        ])
        self.assertIn("Restart Challenge highlighted", self.data["setup"]["portable_start"])
        focus = self.data["setup"]["focus_preparation"]
        self.assertEqual((focus["start_line"]["source_frame_host_ms"], focus["start_line"]["meter"]),
                         (6161.21, "hidden"))
        self.assertEqual((focus["station_01"]["source_frame_host_ms"], focus["station_01"]["meter"]),
                         (9577.86, "full"))

        self.assertEqual(self.data["final_active_hud"], {
            "source_frame_index": 3763, "source_frame_host_ms": 63944.31,
            "time_ms": 41286, "gold_target_ms": 45000, "bullseyes": 21, "penalties": 0,
        })
        timeline = self.data["timeline"]
        self.assertEqual(timeline["first_frame_after_active_hud"], {
            "source_frame_index": 3764, "source_frame_host_ms": 63960.98,
        })
        self.assertEqual(timeline["finish_ready"]["time_ms"], 38258)
        self.assertEqual(self.inputs[-3:], [
            [63993.8, "stick", "left", 0.0, 0.0], [63994.0, "release_all"], [69034.7, "release_all"],
        ])
        self.assertEqual(self.data["result_evidence"], {
            "screen": "COMPOUND - ADVANCED COMPLETE", "medal": "gold", "time_ms": 41320,
            "gold_target_ms": 45000, "margin_ms": 3680, "finish_detected": True,
            "source_frame_index": 4067, "source_frame_host_ms": 69010.96, "sha256": RESULT_SHA256,
        })
        self.assertEqual(self.events[-1], ["stage", 69034.5, "complete", 62840.0])
        self.assertEqual(self.data["board_check"]["medal"], "gold")
        self.assertEqual(self.data["board_check"]["best_time_ms"], self.data["result_evidence"]["time_ms"])

    def test_source_rows_and_reference_frames_preserve_recording_order(self):
        self.assertEqual(self.data["clock_origin"], "host_run_start")
        input_indexes = self.data["input_source_row_indexes"]
        self.assertEqual(sorted(set(input_indexes)), input_indexes)
        self.assertEqual(Counter(row[1] for row in self.inputs),
                         {"stick": 1168, "press": 48, "release": 48, "release_all": 2})
        self.assertEqual(len(self.events), 400)
        ordered_times = [None] * self.log["source_rows"]
        for index, row in zip(input_indexes, self.inputs, strict=True):
            ordered_times[index] = row[0]
        event_times = iter(row[1] for row in self.events)
        for index, time in enumerate(ordered_times):
            if time is None:
                ordered_times[index] = next(event_times)
        self.assertEqual(list(event_times), [])
        self.assertEqual(len(ordered_times), 1666)
        self.assertEqual(ordered_times, sorted(ordered_times))
        for event in self.events:
            self.assertEqual(len(event), len(self.data["event_columns"][event[0]]), event)

        frames = self.log["frame_host_ms"]
        self.assertEqual(len(frames), 4069)
        self.assertEqual(self.data["capture"]["frames_dropped"], 0)
        self.assertTrue(all(b > a for a, b in zip(frames, frames[1:])))
        for event in self.events_of("capture"):
            self.assertEqual(event[5], frames[event[4]])
            self.assertLessEqual(abs(event[3] - event[5]), .051)
        for event in self.events_of("aim_confirmed"):
            self.assertLessEqual(abs(event[5] - frames[event[6]]), .051)

    def test_pickups_shot_feedback_and_finish_route(self):
        self.assertEqual([event[2:] for event in self.events_of("pickup_confirmed")], [
            ["Duke 1922", 1, 770.0], ["Duke 556", 1, 710.0], ["Kozlov KVGA-12", 1, 750.0],
        ])
        self.assertEqual([hold[0] for hold in self.data["button_holds"] if hold[2] == "l1"],
                         [8136.5, 28449.5, 42931.0])
        self.assertEqual(self.events_of("focus"), [["focus", 54915.2, True], ["focus", 60537.3, False]])
        counts = [2, 3, 1, 1, 3, 5, 2, 1, 3]
        stations = self.events_of("station_result")
        self.assertEqual([event[3] for event in stations], counts)
        for event, count in zip(stations, counts, strict=True):
            self.assertEqual(event[4:], [count, [1] * count])

        shots = self.events_of("shot")
        presses = [hold for hold in self.data["button_holds"] if hold[2] == "r2"]
        self.assertEqual(len(presses), 21)
        for shot, confirmed, hold in zip(shots, self.events_of("aim_confirmed"), presses, strict=True):
            self.assertEqual(shot[2:4], confirmed[2:4])
            self.assertLess(confirmed[1], hold[0])
            self.assertLessEqual(hold[0], shot[1])
            self.assertLess(shot[1], hold[1])
        self.assertEqual([event[3] for event in shots[-3:]], [2, 1, 0])
        self.assertEqual(len(self.events_of("hit_feedback")), 10)
        self.assertEqual([event[3] for event in self.events_of("hud") if event[2].endswith("_exit")],
                         [2, 5, 6, 7, 10, 15, 16, 17, 21])
        self.assertEqual(self.events_of("route_plan")[-1], [
            "route_plan", 60852.3, [205, 142], [[205, 142], [158, 140], [138, 92], [96, 52], [50, 40], [0, 0]],
        ])
        self.assertEqual(self.events_of("finish_marker_track")[-1][2][-1], [840.0, -137.1, False, -130.3])

    def test_manifest_and_pinned_export_detect_changes(self):
        self.assertEqual(self.data["source_sha256"], SOURCE_SHA256)
        self.assertEqual(self.data["source_manifest_sha256"],
                         "50c196b47e2e8441114c143c96f5bfda22e4860cdc0ff2f6e988d4b0f13cbf03")
        archive = self.data["original_archive_sha256"]
        self.assertEqual(Counter(kind for kind, _ in archive),
                         {"code": 22, "log": 3, "still": 51, "template": 3, "video": 1})
        self.assertEqual(archive[17], ["still", RESULT_SHA256])
        self.assertEqual(archive[25], ["log", SOURCE_SHA256])
        self.assertEqual([digest for kind, digest in archive if kind == "code"], self.data["original_code_sha256"])
        self.assertTrue(all(len(digest) == 64 and int(digest, 16) for _, digest in archive))

        with self.assertRaisesRegex(ValueError, "index does not match"):
            verify({**ROW, "source_sha256": "0" * 64}, self.log)
        with self.assertRaisesRegex(ValueError, "data differs"):
            verify(ROW, {**self.log, "inputs": self.inputs[:-1]})
        with self.assertRaisesRegex(ValueError, "data differs"):
            verify(ROW, {**self.log, "original_archive_sha256": archive[::-1]})
        with self.assertRaisesRegex(ValueError, "invalid recording"):
            verify(ROW, {**self.log, "events": [float("nan")]})
