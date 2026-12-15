"""Use fixed data, a simulated clock and a dummy pad. No game connection."""
import ast
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import baner
import spil
from motor.ai_catalog import data
from motor.ai_session import probe


class Alien(unittest.TestCase):
    def setUp(self):
        try:
            import alien
        except ImportError as exc:
            if exc.name not in ("numpy", "cv2"):
                raise
            self.skipTest("Install requirements.txt for the image checks")
        self.alien = alien
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_timeline_and_pc_measurements_are_aligned(self):
        for name, row in baner.INDEX.items():
            if name.startswith("Alien-"):
                with self.subTest(name=name):
                    tree = ast.parse((baner.ROOT / row["kode"]).read_bytes())
                    events = ast.literal_eval(next(n.value for n in tree.body if isinstance(n, ast.Assign)))
                    log = json.loads((baner.ROOT / row["log"][0]).read_bytes())
                    packet = data(name, self.root)
                    self.assertEqual(packet["inputs"], [log["inputs"]])
                    self.assertEqual(packet["timing_ms"], [log["timing_ms"]])
                    self.assertEqual(packet["missing"], packet["files"])
                    commands = [list(s) for s in self.alien.expand(events)]
                    self.assertEqual(commands, log["inputs"])
                    self.assertEqual(commands[-1][1:], ["release", "l2"])
                    for cmd, timing in zip(commands, log["timing_ms"], strict=True):
                        self.assertEqual(len(cmd), len(packet["input_columns"][cmd[1]]))
                        self.assertEqual(len(timing), len(packet["timing_columns"]))
                        self.assertTrue(0 <= timing[0] - cmd[0] <= 35)
                    self.assertTrue(all(len(r) == len(packet["columns"]) for r in log["events"]))
                    self.assertEqual(log["events"][-1][1], row["resultat"])

    def test_intermediate_releases_control_without_replaying_the_training_pause(self):
        packet = data("Alien-Intermediate", self.root)
        self.assertEqual(packet["target"], {"unit": "points", "operator": ">=", "value": 4500})
        self.assertIn("timer", packet["caution"])
        self.assertIn(["hud", 4650, 3, 25434, 15, 57000], packet["runs"][0])
        self.assertEqual(len(packet["inputs"][0]), 130)
        self.assertEqual(packet["inputs"][0][-1], [58670, "release", "l2"])
        self.assertNotIn("options", [cmd[2] for cmd in packet["inputs"][0]])
        self.assertEqual(packet["files"], ["timing_live/alien/intermediate-hud.jpg",
                                           "timing_live/alien/intermediate-map.png"])

    def test_advanced_keeps_three_segments_in_one_round(self):
        packet = data("Alien-Advanced", self.root)
        self.assertEqual(packet["target"], {"unit": "points", "operator": ">=", "value": 6000})
        self.assertEqual(packet["segment_offsets_ms"], [[0, 89975, 106647]])
        self.assertEqual(packet["estimated_offsets"], [[False, True, True]])
        self.assertEqual(packet["files"], ["timing_live/alien/advanced-hud.jpg",
                                          "timing_live/alien/advanced-map.png"])
        commands, = packet["inputs"]
        observations, = packet["runs"]
        self.assertEqual(len(commands), 124)
        self.assertEqual([commands[i][0] for i in (0, 108, 116)], packet["segment_offsets_ms"][0])
        self.assertEqual([t for t, op, key, *_ in commands if (op, key) == ("press", "options")],
                         [71700, 90115, 94695, 106787])
        self.assertEqual(commands[-1], [110677, "release", "l2"])
        self.assertEqual(len(observations), 29)
        self.assertIn(["hud", 3200, 4, 85871, 12, 42540], observations)
        self.assertIn(["hud", 6025, 5, 50027, 18, 109787], observations)
        for a, b in zip(observations, observations[1:]):
            self.assertLess(a[-1], b[-1])
            self.assertGreater(a[3], b[3])
            self.assertLessEqual(a[4], b[4])

    def test_master_has_one_long_pause_and_finishes_on_the_results_screen(self):
        packet = data("Alien-Master", self.root)
        self.assertEqual(packet["target"], {"unit": "points", "operator": ">=", "value": 14000})
        self.assertEqual(packet["segment_offsets_ms"], [[0, 210978]])
        self.assertEqual(packet["estimated_offsets"], [[False, True]])
        self.assertIn("129 seconds", packet["caution"])
        self.assertEqual(packet["files"], ["timing_live/alien/master-hud.jpg",
                                          "timing_live/alien/master-map.png"])
        commands, = packet["inputs"]
        samples, = packet["runs"]
        self.assertEqual(len(commands), 214)
        self.assertEqual(commands[202], [210978, "press", "l2"])
        self.assertEqual([t for t, op, key, *_ in commands if (op, key) == ("press", "options")],
                         [81900, 211118])
        self.assertEqual(commands[-1], [217348, "release", "l2"])
        self.assertEqual(len(samples), 50)
        self.assertEqual(samples[-1], ["hud", 14025, 5, 11121, 30, 215178])
        self.assertEqual(samples[-5], ["hud", 13400, 5, 13665, 29, 212508])
        self.assertEqual(len({s[1] for s in samples}), 46)
        for a, b in zip(samples, samples[1:]):
            self.assertLess(a[-1], b[-1])
            self.assertGreater(a[3], b[3])
            self.assertLessEqual(a[4], b[4])

    def test_ambiguous_clock_can_use_one_fresh_frame_without_repeating_input(self):
        screen = self.alien.Screens.__new__(self.alien.Screens)
        screen.level = "Master"
        screen.title = Mock(return_value=False)
        self.assertEqual(screen.start_time, 90000)
        uncertain = Mock(score=13400, time_ms=None)
        visible = Mock(score=13400, time_ms=13665)
        pad, previous, first, second = Mock(), Mock(), Mock(), Mock()
        with patch.object(self.alien, "capture", side_effect=[first, second]), \
                patch.object(self.alien, "read_hud", side_effect=[uncertain, visible]), \
                patch.object(spil.local, "guarded_wait"):
            self.assertIs(self.alien.check_frame(pad, previous, screen.require_active), second)
        for more in ([first, first], [first, second]):
            with patch.object(self.alien, "capture", side_effect=more), \
                    patch.object(self.alien, "read_hud", return_value=uncertain), \
                    patch.object(spil.local, "guarded_wait"), self.assertRaises(ValueError):
                self.alien.check_frame(pad, previous, screen.require_active)
        with patch.object(self.alien, "capture", return_value=first) as capture, \
                patch.object(self.alien, "read_hud", return_value=Mock(score=None, time_ms=None)), \
                self.assertRaises(ValueError):
            self.alien.check_frame(pad, previous, screen.require_active)
        capture.assert_called_once_with(pad)
        self.assertEqual(pad.mock_calls, [])

    def test_advanced_stops_at_each_failed_pause_or_resume_check(self):
        row = baner.INDEX["Alien-Advanced"]
        events = json.loads((baner.ROOT / row["log"][0]).read_bytes())["inputs"]
        for fail in [*range(6), None]:
            with self.subTest(fail=fail):
                pad, screens = Mock(), Mock()
                calls = []

                def check(phase):
                    calls.append(phase)
                    if len(calls) - 1 == fail:
                        raise ValueError("unexpected screen")

                def check_menu(frame):
                    if screens.require_map.call_count > 2:
                        check("map")

                screens.require_active.side_effect = lambda frame: check("playing")
                screens.require_map.side_effect = check_menu
                with patch.object(self.alien, "capture", side_effect=lambda pad: Mock()), \
                        patch.object(self.alien, "wait_until"), patch.object(self.alien.local, "guard"), \
                        patch.object(self.alien, "time") as clock, patch.object(spil.local, "guarded_wait"):
                    clock.perf_counter_ns.return_value = 0
                    if fail is None:
                        self.assertTrue(self.alien.play(pad, screens, events))
                    else:
                        with self.assertRaisesRegex(ValueError, "unexpected screen"):
                            self.alien.play(pad, screens, events)
                checks = 6 if fail is None else fail + 1
                self.assertEqual(calls, (["playing", "map", "playing"] * 2)[:checks])
                self.assertEqual(sum(call.args == ("options",) for call in pad.press.call_args_list),
                                 [0, 1, 2, 2, 3, 4][checks - 1])
                pad.release_all.assert_called_once()

    def test_only_map_on_the_correct_level_passes_the_offline_probe(self):
        import cv2
        import numpy as np
        key = "Alien-Beginner"
        image = np.zeros((720, 1280), dtype=np.uint8)
        image[115:130, 1100:1200] = 255
        image[145:185, 25:225] = 255
        image[180:190, 1100:1220] = 255
        image[522:535, 1128:1160] = 255
        for rel in spil.references(key, self.root):
            target = self.root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(cv2.imencode(target.suffix, image)[1].tobytes())
        menu = self.root / "current.png"
        menu.write_bytes(cv2.imencode(".png", image)[1].tobytes())
        self.assertEqual(probe(key, self.root, menu)["first_button"], "right")
        wrong = image.copy()
        wrong[110:141] = 0
        retry = image.copy()
        retry[145:185, 25:225] = 0
        retry[164:206, 940:1258] = 255 - retry[164:206, 940:1258]
        for frame in (wrong, retry):
            menu.write_bytes(cv2.imencode(".png", frame)[1].tobytes())
            with self.assertRaisesRegex(RuntimeError, "Map"):
                probe(key, self.root, menu)

    def test_stale_frames_never_send_a_menu_input(self):
        pad, screens = Mock(), Mock()
        with patch.object(self.alien, "capture"), patch.object(spil.local, "guarded_wait"):
            with self.assertRaisesRegex(ValueError, "fresh"):
                self.alien.play(pad, screens, [(0, "tap", "right", .085)])
        pad.press.assert_not_called()

    def test_interruption_never_retries_or_leaves_inputs_held(self):
        events = [(0, "tap", "right", .085), (550, "tap", "cross", .09), (8420, "tap", "r2", .07)]
        for fail, presses in (("require_restart", 1), ("require_transition", 2),
                              ("require_countdown", 2), ("require_hud", 2), (None, 3)):
            with self.subTest(fail=fail):
                pad, screens = Mock(), Mock()
                if fail:
                    getattr(screens, fail).side_effect = KeyboardInterrupt
                with patch.object(self.alien, "capture", side_effect=lambda pad: Mock()), \
                        patch.object(self.alien, "wait_until"), \
                        patch.object(self.alien.time, "perf_counter_ns", return_value=0), \
                        patch.object(spil.local, "guarded_wait"), patch.object(spil.local, "guard"):
                    if fail:
                        with self.assertRaises(KeyboardInterrupt):
                            self.alien.play(pad, screens, events)
                    else:
                        self.assertTrue(self.alien.play(pad, screens, events))
                self.assertEqual(pad.press.call_count, presses)
                pad.release_all.assert_called_once()
