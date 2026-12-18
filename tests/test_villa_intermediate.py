"""Exercise the Villa launcher and image checks without a controller or a camera."""
from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import baner
import spil
from motor import loop_player
from motor.villa_intermediate import RESULT_SHA256, SOURCE, SOURCE_SHA256


class Archive(unittest.TestCase):
    def test_scanner_checks_level_input_and_result_among_all_captures(self):
        for level, photo, log, known in (
            ("Intermediate", RESULT_SHA256, SOURCE_SHA256, True),
            ("Advanced", RESULT_SHA256, SOURCE_SHA256, False),
            ("Intermediate", "other", SOURCE_SHA256, False),
            ("Intermediate", RESULT_SHA256, "other", False),
        ):
            with self.subTest(level=level, photo=photo, log=log), TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "Makrooversigt.md").touch()
                folder = root / "Griffin-Villa" / level / "Guld" / "round"
                folder.mkdir(parents=True)
                files = {"input.json": log, "resultat0.jpg": "other", "resultat8.jpg": photo}
                for name in files:
                    (folder / name).touch()
                output = StringIO()
                with patch.object(baner, "digest", side_effect=lambda p: files[p.name]), redirect_stdout(output):
                    baner.new_rounds(root)
                self.assertEqual(not output.getvalue(), known)


class Villa(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import_module("scipy.optimize")
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for the image checks")
        self.np = np

        def reference(path, *args):
            name = Path(path).stem
            if name == "arrow":
                arrow = np.zeros((21, 29, 3), np.uint8)
                arrow[6:16, 5:24, 2] = 220
                return arrow
            crops = {"north-alt": (15, 15), "t10": (57, 65), "t11": (65, 47),
                     "t11-alt": (77, 63), "t12": (52, 49)}
            if args and args[0] == cv2.IMREAD_GRAYSCALE:
                shape = crops.get(name, (43, 41) if name in ("t1", "t2", "t3", "t4") else (37, 37))
            else:
                shape = (720, 1280, 3)
            frame = np.zeros(shape, np.uint8)
            frame[:, ::2] = 255
            return frame

        self.enterContext(patch.object(cv2, "imread", side_effect=reference))
        self.enterContext(patch.object(cv2, "VideoCapture", side_effect=AssertionError))
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        self.game = self.enterContext(loop_player.package((baner.ROOT / SOURCE).parent))
        self.route = import_module(self.game.__package__ + ".route")
        self.vision = import_module(self.game.__package__ + ".vision")
        self.refs = self.game.References.__new__(self.game.References)

    def test_restart_requires_title_and_selection_and_rejects_map(self):
        f = self.np.zeros((720, 1280, 3), self.np.uint8)
        f[176:196, 972:1010] = 102
        self.refs.title = Mock(return_value=1.)
        self.refs.selection = Mock(return_value=1.)
        for col, expected in [(1062, False), (1081, True), (1100, False)]:
            f[111:141] = 0
            f[118:126, col:1254] = [135, 95, 220]
            self.assertEqual(self.refs.menu(f), expected)
        f[118:126, 1081:1254] = [135, 95, 220]
        f[155:177, 165:225] = 138
        self.assertFalse(self.refs.menu(f))
        f[155:177, 165:225] = 20
        self.refs.selection.return_value = .1
        self.assertFalse(self.refs.menu(f))

    def test_missing_start_marker_or_heading_blocks_route(self):
        f = self.np.zeros((720, 1280, 3), self.np.uint8)
        self.refs.start_line = Mock(return_value=1.)
        with patch.object(self.game.verden, "clusters", return_value=[]) as clusters:
            self.assertFalse(self.refs.ready(f))
            clusters.return_value = [(-2, 31)]
            self.assertTrue(self.refs.ready(f))
        s = Mock(f=f)
        with patch.object(self.game.verden, "kompas", return_value=None):
            self.assertFalse(self.route.banen(s))
        s.stick.assert_not_called()

    def test_release_aim_and_require_complete_after_the_last_shot(self):
        for menu, start, route, complete, expected in (
            (None, True, True, True, False),
            (True, None, True, True, False),
            (True, True, False, True, False),
            (True, True, True, None, False),
            (True, True, True, True, True),
        ):
            with self.subTest(menu=menu, start=start, route=route, complete=complete):
                s = Mock()
                s.vent.side_effect = [menu, start, complete]
                with patch.object(self.game, "banen", return_value=route) as run:
                    if expected:
                        self.assertTrue(self.game.attempt(s))
                    else:
                        with self.assertRaises(RuntimeError):
                            self.game.attempt(s)
                if menu:
                    s.tryk.assert_called_once_with("cross")
                else:
                    s.tryk.assert_not_called()
                self.assertEqual(run.called, bool(menu and start))
                if menu and start and route:
                    s.op.assert_called_once_with("l2")
                    self.assertIs(s.vent.call_args.args[0], s.refs.complete)

    def test_groups_and_staircase_require_current_markers(self):
        f = self.np.zeros((720, 1280, 3), self.np.uint8)
        f[589:601, 160:172] = [35, 40, 200]
        self.assertEqual(self.vision.kort(f), [(6, 70)])
        s = Mock(f=f)
        self.assertFalse(self.route.fem(s))
        self.assertFalse(self.route.trappe(s))
        s.tryk.assert_not_called()
        s.spil.assert_not_called()
        self.assertIsNone(self.route.bue(f))
        self.assertIsNone(self.route.fodsted(f))
