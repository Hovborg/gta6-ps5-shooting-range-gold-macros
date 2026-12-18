"""Check the Maze Master adapter with simulated controls and no game connection."""
import importlib
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import baner
import spil
from motor import loop_player

COURSE = "Griffin-Maze-Master"


class Archive(unittest.TestCase):
    def test_only_skip_verified_master_mirrors(self):
        from motor.maze_master import RESULT_SHA256, SOURCE_SHA256

        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Makrooversigt.md").touch()
            for level, photo, log, duplicate in (
                ("Master", RESULT_SHA256, SOURCE_SHA256, True),
                ("Advanced", RESULT_SHA256, SOURCE_SHA256, False),
                ("Master", "0" * 64, SOURCE_SHA256, False),
                ("Master", RESULT_SHA256, "0" * 64, False),
            ):
                base = root / "Griffin-Maze" / level / "Guld"
                base.mkdir(parents=True, exist_ok=True)
                with TemporaryDirectory(dir=base) as attempt:
                    (Path(attempt) / "ud_maal.jpg").touch()
                    (Path(attempt) / "input.json").touch()
                    output = StringIO()
                    with patch.object(baner, "digest", side_effect=[photo, log]), redirect_stdout(output):
                        baner.new_rounds(root)
                    self.assertEqual(not output.getvalue(), duplicate)


class Master(unittest.TestCase):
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
        self.enterContext(patch.object(cv2, "VideoCapture", side_effect=AssertionError))
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        self.game = self.enterContext(loop_player.package((baner.ROOT / baner.INDEX[COURSE]["kode"]).parent))

    def test_master_rules_do_not_change_advanced(self):
        g = self.game
        self.assertIs(g.maze.MidtPost, g.Post)
        self.assertIs(g.duke.punkter, g.rifle_points)
        folder = (baner.ROOT / baner.INDEX["Griffin-Maze-Advanced"]["kode"]).parent
        with loop_player.package(folder) as earlier:
            self.assertIsNot(earlier.maze.MidtPost, g.Post)
            self.assertIsNot(earlier.duke.punkter, g.rifle_points)
            self.assertIs(earlier.maze.MidtPost, earlier.Post)

    def test_shorter_title_must_match_master_and_highlight(self):
        g, np = self.game, self.np
        refs = g.References.__new__(g.References)
        refs.title, refs.selection = Mock(return_value=1.), Mock(return_value=1.)
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[176:196, 972:1010] = 200
        for column, valid in ((17, False), (47, False), (69, True)):
            frame[111:141] = 0
            frame[118:126, 1065 + column:1254] = [135, 95, 220]
            self.assertEqual(refs.menu(frame), valid)
        frame[176:196, 972:1010] = 0
        self.assertFalse(refs.menu(frame))

    def test_recoil_wait_once_after_first_successful_shot_per_station(self):
        g = self.game
        for station, delay in (("01", .60), ("02", .60), ("03", .88)):
            s = Mock()
            post = g.Post(s, g.maze.PISTOL, station, g.maze.A, [0, 1, 2, 3])
            post.g.skudtid = 6.
            with patch.object(g.midtpost.MidtPost, "en", side_effect=[False, True, True]), \
                    patch.object(post, "billede") as read:
                self.assertFalse(post.en(post.m[0]))
                s.billede.assert_not_called()
                self.assertTrue(post.en(post.m[0]))
                self.assertTrue(post.en(post.m[1]))
                s.billede.assert_called_once_with(6. + delay)
                read.assert_called_once_with()

    def test_scoring_zones_use_each_targets_own_visible_offset(self):
        g = self.game
        for station, zones in (("01", "kkkk"), ("02", "hkkkh"), ("03", "kkkk")):
            targets = g.maze.B if station == "02" else g.maze.A
            post = g.Post(Mock(), g.maze.PISTOL, station, targets, list(range(len(targets))), p=(0, 0))
            for target, zone in zip(post.m, zones, strict=True):
                target.set = 1.
                target.mid = (1., 1.)
                target.pil = (15., 20.)
                target.off = {"h": (2., 23., .9), "k": (3., 57., .8)}
                target.valg = "h" if zone == "k" else "k"
            with patch.object(g.midtpost.MidtPost, "se", return_value=True):
                self.assertTrue(post.se(None, 1.))
            self.assertEqual("".join(target.valg for target in post.m), zones)
            for target in post.m:
                self.assertEqual(target.mid, target.off[target.valg][:2])
                self.assertEqual(target.midset, 1.)

    def test_overlapping_rifle_arrows_only_use_the_lower_zone(self):
        g = self.game
        arrows = [(480, 200, [(480, 236, 36.)]), (503, 204, [(503, 228, 24.)])]
        with patch.object(g, "read_arrows", return_value=arrows), \
                patch.object(g.duke, "centre", side_effect=[[(480, 236, 36.), (480, 282, 82.)], []]):
            self.assertEqual(g.rifle_points(None), [(480, 200, [(480, 282, 82.)]), arrows[1]])
            self.assertEqual(g.rifle_points(None)[0][2], [(480, 276, 76.)])

    def test_restart_once_and_only_after_a_positive_master_check(self):
        g, refs = self.game, Mock()
        self.assertEqual(len(spil.references(COURSE, baner.ROOT)), 6)
        with patch.object(g, "Round") as io, patch.object(g.FocusWait, "wait", return_value=True), \
                patch.object(g.advanced, "route") as route, redirect_stdout(StringIO()):
            s = io.return_value.__enter__.return_value
            s.vent.side_effect = [None, 1, 1, 1]
            with self.assertRaisesRegex(RuntimeError, "Maze Master"):
                g.run(Mock(), refs)
            s.tryk.assert_not_called()
            route.assert_not_called()
            self.assertTrue(g.run(Mock(), refs))
            s.tryk.assert_called_once_with("cross")
            route.assert_called_once_with(s)
            self.assertEqual([c.args[0] for c in s.vent.call_args_list],
                             [refs.menu, refs.menu, refs.entry, refs.ready])

    def test_missing_result_does_not_confirm_a_run(self):
        g = self.game
        with patch.object(g, "Round"), patch.object(g.FocusWait, "wait", return_value=True), \
                patch.object(g.advanced, "route", side_effect=RuntimeError("No new Maze Advanced COMPLETE screen")), \
                self.assertRaisesRegex(RuntimeError, "Maze Master COMPLETE"):
            g.run(Mock(), Mock())
