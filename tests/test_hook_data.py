"""Verify the Hook archive and its portable input and camera data offline."""

import json
from pathlib import Path
import unittest

from motor.hook_data import details, verify


ARCHIVE = Path("arkiv/Griffin-Hook-Beginner/Guldrunde-20-201")
FOLDER = Path(__file__).resolve().parents[1] / ARCHIVE
ROW = {
    "enhed": "ms",
    "resultat": 20201,
    "guld": 25000,
    "billede_sha256": "2e325fc32789fc48b2ff8dc11670e603ab05d3541af55df6a79e62cdfae88b85",
    "log": [(ARCHIVE / "log.json").as_posix()],
    "kode": (ARCHIVE / "griffin_hook/spil.py").as_posix(),
}


class HookData(unittest.TestCase):
    def setUp(self):
        self.log = json.loads((FOLDER / "log.json").read_bytes())

    def test_recording_and_camera_schema(self):
        verify(self.log, FOLDER, ROW)
        export = details(self.log, FOLDER)
        for event in self.log["events"]:
            self.assertEqual(len(event), len(export["event_columns"][event[0]]), event[0])
        self.assertEqual(len(self.log["events"]), 152)
        self.assertEqual(len(export["inputs"][0]), 584)
        self.assertEqual(export["guide"], "docs/hook.en.md")
        self.assertEqual(export["camera_model"]["wheel_radius_px"], 123.5)
        self.assertEqual(export["original_code_sha256"]["hook.py"],
                         "288745512d6e4aa94b77b99713bb2e1ae0b69c1bd427e77a86856f85f327af21")

    def test_original_menu_and_aim_observations(self):
        export = details(self.log, FOLDER)
        self.assertEqual(export["button_holds"][:2],
                         [[76.8, 160.4, "right", 83.6], [460.7, 544.4, "cross", 83.7]])
        self.assertEqual(export["inputs"][0][-1], [32620.0, "stick", "left", 0.0, 0.0])
        self.assertEqual(sum(r[2] == "r2" for r in export["button_holds"]), 17)
        self.assertEqual([e[2] for e in self.log["events"] if e[0] == "wheel_shot"], list(range(5)))
        self.assertEqual([e[2:5] for e in self.log["events"] if e[0] == "station_end"],
                         [["01", 3, 3], ["02", 3, 3], ["04", 4, 4]])

    def test_hud_and_result_screen_keep_game_and_host_times(self):
        export = details(self.log, FOLDER)
        self.assertEqual(export["prefinish_hud"], {
            "screen": "HUD", "frame_host_ms": 32378.55, "time_ms": 20168,
            "bullseyes": 16, "penalties": 0, "target_ms": 25000,
        })
        self.assertEqual(export["result_evidence"], {
            "screen": "COMPLETE", "time_ms": 20201, "medal": "gold", "frame_host_ms": 35618.8,
            "sha256": ROW["billede_sha256"],
        })

    def test_modified_input_timing_is_rejected(self):
        self.log["inputs"][0][0] += 0.1
        with self.assertRaisesRegex(ValueError, "Controller rows differ"):
            verify(self.log, FOLDER, ROW)

    def test_modified_calibration_is_rejected(self):
        self.log["camera_model"]["wheel_radius_px"] += 0.1
        with self.assertRaisesRegex(ValueError, "Camera calibration differs"):
            verify(self.log, FOLDER, ROW)

    def test_modified_observation_is_rejected(self):
        self.log["events"][-3][3] += 0.1
        with self.assertRaisesRegex(ValueError, "Observation rows differ"):
            verify(self.log, FOLDER, ROW)
