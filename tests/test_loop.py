"""Offline checks for the Loop release. No PS5 client, network or saved images."""
from contextlib import redirect_stdout
import copy
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import baner
import spil
from motor.ai_catalog import challenge
from motor.loop_data import check_run

NAME = "Griffin-Loop-Beginner"
ROW = baner.INDEX[NAME]
PACKAGE = (baner.ROOT / ROW["kode"]).parent
FOLDER = PACKAGE.parent


def load_module(name):
    spec = spec_from_file_location(name, PACKAGE / (name + ".py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LoopData(unittest.TestCase):
    def test_scanner_finds_new_level_without_repeating_beginner(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path / "Makrooversigt.md").touch()
            for item in (ROW["kilderunde"], "Intermediate-00-001"):
                (path / ROW["kildemappe"] / item).mkdir(parents=True)
            (path / "Griffin-Loop/Advanced/Guld/00-002").mkdir(parents=True)
            out = StringIO()
            with redirect_stdout(out):
                baner.new_rounds(path)
            self.assertEqual(out.getvalue().splitlines(), [
                "Kontrollér Griffin-Loop/Advanced/Guld/00-002",
                "Kontrollér Griffin-Loop/Guld/Intermediate-00-001",
            ])

    def test_route_and_recorded_observations(self):
        entry = challenge(NAME)
        self.assertEqual(entry["target"], dict(unit="elapsed_ms", operator="<=", value=30000))
        self.assertEqual(entry["runs"][0][-1][2:], [29595, "gold", 13, 0])
        self.assertEqual(entry["observations"], 87)
        self.assertEqual([x["to"] for x in entry["legs"]], [1, 2, 4, 5, 7, 8])
        self.assertEqual(len(entry["inputs"][0]), 108)
        self.assertEqual(entry["inputs"][0][0], [0, "press", "cross"])
        for event in entry["runs"][0]:
            self.assertEqual(len(event), len(entry["event_columns"][event[0]]))
        route = load_module("rute").prepare()
        variant = load_module("afgang4").variant
        gates = [r for r in entry["runs"][0] if r[0] == "gate" and r[2] == 4]
        self.assertIsNone(variant(*gates[0][3:5]))
        self.assertIsNone(variant(*gates[1][3:5]))
        name = variant(*gates[-1][3:5])
        self.assertEqual(name, "kort")
        self.assertEqual(len(route.to5), 5)
        route[5] = route.to5[name]
        for part in entry["legs"]:
            leg = route[part["to"]]
            self.assertEqual(part["file"], leg.path.name)
            self.assertAlmostEqual(part["inputs"][-1][0], leg.seconds * 1000)
        self.assertEqual(entry["legs"][3]["inputs"][-1][0], 1045)

    def test_rejects_mismatched_times_routes_and_departures(self):
        data = json.loads((FOLDER / "log.json").read_bytes())
        for event, idx, value in (("board", 2, 30001), ("leg", 3, "../x.json"),
                                  ("route4", 2, "lang"), ("gate", -1, ["wait"]),
                                  ("elapsed", 4, False)):
            changed = copy.deepcopy(data)
            row = next(e for e in changed["events"] if e[0] == event)
            row[idx] = value
            with self.assertRaises(ValueError):
                check_run(changed, FOLDER, 29595)


class LoopPlayback(unittest.TestCase):
    def setUp(self):
        try:
            self.link = load_module("bro")
        except ModuleNotFoundError as e:
            if e.name not in ("numpy", "cv2"):
                raise
            self.skipTest("Install requirements.txt to check the video adapter")

    def test_unaccepted_play_never_stops_a_different_run(self):
        for error in (RuntimeError("busy"), TimeoutError()):
            pad = Mock()
            pad.play.side_effect = error
            direct = self.link.Direct(pad)
            with self.assertRaises(RuntimeError):
                direct.play(Path("leg.json"), wait=False)
            direct.close()
            pad.stop.assert_not_called()
            pad.release_all.assert_not_called()

    def test_frozen_frame_interrupts_own_segment(self):
        pad = Mock()
        pad.call.return_value = 'ok {"running": false}'
        pad.playing.side_effect = [False, True]
        live = self.link.Live(pad, load_module("rute").prepare())
        live.stream.latest = (live.now() - 2, b"")
        with self.assertRaisesRegex(self.link.NoView, "Video stopped"):
            live.leg(8)
        live.pad.close()
        pad.stop.assert_called_once()

    def test_stop_releases_our_input_and_skips_new_actions(self):
        pad = Mock()
        direct = self.link.Direct(pad)
        direct.press("l2")
        direct.stick("right", .5, 0)
        with patch.object(self.link, "signal_check", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                direct.press("cross")
            direct.close()
        pad.press.assert_called_once_with("l2")
        pad.release.assert_called_once_with("l2")
        self.assertEqual(pad.stick.call_args.args, ("right", 0, 0))
        pad.stop.assert_not_called()

    def test_white_menu_reference_cannot_suggest_cross(self):
        import cv2
        import numpy as np
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            for rel in spil.references(NAME, path):
                file = path / rel
                file.parent.mkdir(parents=True, exist_ok=True)
                self.assertTrue(cv2.imwrite(str(file), np.full((720, 1280, 3), 255, np.uint8)))
            with patch.object(spil.local, "viewer", side_effect=AssertionError):
                with self.assertRaisesRegex(ValueError, "Blank reference"):
                    spil.main([NAME, "--data", temp, "--billede", str(path / "griffin/loop/restart.png")])
