"""Offline checks for the Maze Advanced route, HDMI feed and stop conditions."""
import importlib
import os
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import loop_player
from motor.maze_advanced import COURSE, RESULT_SHA256, SOURCE, SOURCE_SHA256


class Archive(unittest.TestCase):
    def test_skip_only_matching_level_result_and_input(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Makrooversigt.md").touch()
            for level, photo, log, duplicate in (
                ("Advanced", RESULT_SHA256, SOURCE_SHA256, True),
                ("Guld", RESULT_SHA256, SOURCE_SHA256, True),
                ("Intermediate", RESULT_SHA256, SOURCE_SHA256, False),
                ("Advanced", RESULT_SHA256, "0" * 64, False),
                ("Advanced", "0" * 64, SOURCE_SHA256, False),
            ):
                folder = root / "Griffin-Maze" / level
                if level != "Guld":
                    folder /= "Guld"
                folder.mkdir(parents=True, exist_ok=True)
                with TemporaryDirectory(dir=folder) as attempt:
                    (Path(attempt) / "ud_maal.jpg").touch()
                    (Path(attempt) / "input.json").touch()
                    output = StringIO()
                    with patch.object(baner, "digest", side_effect=[photo, log]), redirect_stdout(output):
                        baner.new_rounds(root)
                    self.assertEqual(not output.getvalue(), duplicate)


class MazeAdvanced(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            importlib.import_module("scipy.optimize")
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for Maze image checks")
        self.np = np

        def reference(path, *args):
            if Path(path).name == "advanced-arrow.png":
                arrow = np.zeros((21, 29, 3), np.uint8)
                arrow[6:16, 5:24, 2] = 220
                return arrow
            frame = np.zeros((720, 1280, 3), np.uint8)
            frame[:, ::2] = 255
            return frame

        self.enterContext(patch.object(cv2, "imread", side_effect=reference))
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        self.device = self.enterContext(patch.object(cv2, "VideoCapture"))
        self.game = self.enterContext(loop_player.package((baner.ROOT / SOURCE).parent))
        self.capture = importlib.import_module(self.game.__package__ + ".capture")

    def test_capture_requires_explicit_index_and_1080p60(self):
        for index in ("", "-1", "video.mp4", "1.5"):
            with patch.dict(os.environ, GTA6_CAPTURE_INDEX=index), self.assertRaises(ValueError):
                self.game.Round(Mock(), Mock())
        self.device.assert_not_called()
        device = self.device.return_value
        device.get.return_value = 30
        camera = self.capture.HDMI(2)
        camera._laes()
        self.assertIsInstance(camera.fejl, self.capture.NoView)
        device.read.assert_not_called()
        device.release.assert_called_once()

    def test_external_frame_resize_and_failure_never_use_the_viewer(self):
        device = self.device.return_value
        device.get.return_value = 59.94
        source = self.np.full((1080, 1920, 3), [10, 20, 30], self.np.uint8)
        device.read.side_effect = [(True, source), (True, source), (False, None)]
        client = Mock()
        with patch.dict(os.environ, GTA6_CAPTURE_INDEX="2"):
            s = self.game.Round(client, Mock())
        s.kam._laes()
        self.assertEqual(s.kam.n, 1)
        self.assertEqual(len(s.kam.sidst[2]), 1280 * 720 * 3)
        self.assertEqual(s.kam.sidst[2][:3], bytes([30, 20, 10]))
        with self.assertRaises(self.capture.NoView):
            s.check()
        client.frame.assert_not_called()
        client.size.assert_not_called()
        device.release.assert_called_once()

    def test_start_requires_confirmed_menu_focus_and_line(self):
        g = self.game
        self.assertEqual(len(spil.references(COURSE, baner.ROOT)), 6)
        self.assertEqual([step.__name__ for step in g.STEPS], [
            "ben1", "post01", "ben2", "post02", "ben3", "shotgun", "ben4", "rifle", "fem", "finish",
        ])
        for screens, focus, keys in [([None], [], []), ([1, None], [], [call("cross")]),
                                     ([1, 1, None], [True], [call("cross")]),
                                     ([1, 1, 1], [False, False], [call("cross")])]:
            with patch.object(g, "Round") as io, patch.object(g.FocusWait, "wait", side_effect=focus), \
                    patch.object(g, "route") as route:
                s = io.return_value.__enter__.return_value
                s.vent.side_effect = screens
                with self.assertRaises(RuntimeError):
                    g.run(Mock(), Mock())
                self.assertEqual(s.tryk.call_args_list, keys)
                route.assert_not_called()

    def test_one_restart_one_route_across_focus_windows(self):
        g, refs = self.game, Mock()
        with patch.object(g, "Round") as io, patch.object(g.FocusWait, "wait", side_effect=[False, True]), \
                patch.object(g, "route") as route, redirect_stdout(StringIO()):
            s = io.return_value.__enter__.return_value
            self.assertTrue(g.run(Mock(), refs))
            s.tryk.assert_called_once_with("cross")
            self.assertEqual([c.args[0] for c in s.vent.call_args_list],
                             [refs.menu, refs.entry, refs.entry, refs.ready])
            route.assert_called_once_with(s)

    def test_rifle_uses_focus_only_at_four_and_steps_forward_left(self):
        g, s = self.game, Mock()
        with patch.object(g.duke, "sigt") as aim, patch.object(g.duke, "drej_til") as turn:
            g.rifle(s)
            g.duke.fem(s)
        self.assertEqual(aim.call_args_list, [call(s, "04", fokus=True), call(s, "05")])
        turn.assert_called_once_with(s, 171., tid=1.35, taet=2.)
        self.assertEqual(s.method_calls, [call.stick("left", -.24, -1), call.sov(.68),
                                         call.ned("l2"), call.stick("left", 0, 0)])

    def test_finish_marker_on_rim_gives_direction_only(self):
        g, s = self.game, Mock()
        with patch.object(g.maze, "active", return_value=True), patch.object(g.maze, "roede", return_value=[]), \
                patch.object(g.maze, "maerke", return_value=None), patch.object(g.maze, "kompas", return_value=168), \
                patch.object(g, "path_point", side_effect=[(139, 66), None, (-139, 66)]), \
                patch.object(g, "now", side_effect=[0, .51] * 3):
            self.assertEqual(g.finish_start(s), (200, 285))
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    g.finish_start(s)

    def test_loss_of_hud_alone_cannot_confirm_finish(self):
        g, s = self.game, Mock()
        with patch.object(g, "finish_start", return_value=(200, 285)), patch.object(g.maze, "gaa") as go, \
                patch.object(g.maze, "loeb_i_maal", return_value=True):
            go.return_value.p = [99, 132]
            s.vent.return_value = None
            with self.assertRaisesRegex(RuntimeError, "COMPLETE"):
                g.finish(s)
            self.assertEqual(go.call_args.kwargs["start"], (200, 285))
            s.stick.assert_called_with("left", 0, 0)
            s.vent.assert_called_with(s.refs.complete, 5.)
