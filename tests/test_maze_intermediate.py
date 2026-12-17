"""Offline checks for Maze Intermediate. No console or saved game images."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import loop_player
from motor.maze_intermediate import COURSE, RESULT_SHA256, SOURCE, SOURCE_SHA256


class MazeArchive(unittest.TestCase):
    def test_skip_only_an_identical_mirror(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Makrooversigt.md").touch()
            folder = root / "Griffin-Maze/Intermediate/Guld/copy"
            folder.mkdir(parents=True)
            (folder / "resultat.jpg").touch()
            (folder / "input.json").touch()
            for picture, log, duplicate in [(RESULT_SHA256, SOURCE_SHA256, True),
                                            ("0"*64, SOURCE_SHA256, False),
                                            (RESULT_SHA256, "0"*64, False)]:
                output = StringIO()
                with patch.object(baner, "digest", side_effect=[picture, log]), redirect_stdout(output):
                    baner.new_rounds(root)
                self.assertEqual(not output.getvalue(), duplicate)


class MazePlayback(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import scipy.optimize
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for the Maze image checks")
        self.np = np

        def image(path, *args):
            if Path(path).name == "advanced-arrow.png":
                arrow = np.zeros((21, 29, 3), np.uint8)
                arrow[6:16, 5:24, 2] = 220
                return arrow
            frame = np.zeros((720, 1280, 3), np.uint8)
            frame[:, ::2] = 255
            return frame

        self.enterContext(patch.object(cv2, "imread", side_effect=image))
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        self.game = self.enterContext(loop_player.package((baner.ROOT / SOURCE).parent))
        self.screen = self.game.FocusWait.wait.__globals__

    def test_one_restart_then_one_run_even_if_focus_needs_two_windows(self):
        g = self.game
        self.assertEqual(len(spil.references(COURSE, baner.ROOT)), 6)
        self.assertEqual([step.__name__ for step in g.TRIN], [
            "ben1", "post01", "ben2", "post02", "ben3", "post03", "ben4", "post04", "post05", "maal",
        ])
        refs = Mock()
        with patch.object(g, "Spil") as io, patch.object(g, "drej_til") as turn, \
                patch.object(g.FocusWait, "wait", side_effect=[False, True]), \
                patch.object(g, "TRIN", [Mock() for _ in g.TRIN]), redirect_stdout(StringIO()):
            s = io.return_value.__enter__.return_value
            self.assertTrue(g.run(Mock(), refs))
            s.tryk.assert_called_once_with("cross")
            self.assertEqual([c.args[0] for c in s.vent.call_args_list],
                             [refs.menu, refs.entry, refs.waiting, refs.ready])
            turn.assert_called_once_with(s, -13., tid=1.5, taet=2.)
            for step in g.TRIN:
                step.assert_called_once_with(s)

    def test_never_start_on_an_unconfirmed_screen_or_after_timeout(self):
        g = self.game
        for screens, focus, keys in [([None], [], []), ([1, None], [], [call("cross")]),
                                     ([1, 1, None], [True], [call("cross")]),
                                     ([1, 1, 1], [False, False], [call("cross")])]:
            with patch.object(g, "Spil") as io, patch.object(g, "drej_til"), \
                    patch.object(g.FocusWait, "wait", side_effect=focus), patch.object(g, "TRIN", [Mock()]):
                s = io.return_value.__enter__.return_value
                s.vent.side_effect = screens
                with self.assertRaises(RuntimeError):
                    g.run(Mock(), Mock())
                self.assertEqual(s.tryk.call_args_list, keys)
                g.TRIN[0].assert_not_called()

    def test_recharge_keeps_twelve_second_nudges_across_viewer_handover(self):
        t = 0.
        nudges = []

        def advance(seconds):
            nonlocal t
            t += seconds

        s = Mock()
        s.billede.side_effect = lambda: advance(1/40)
        s.sov.side_effect = advance
        s.stick.side_effect = lambda side, x, y: nudges.append(t) if x == 1 else None
        focus = self.game.FocusWait()
        with patch.dict(self.screen, now=lambda: t, active=lambda f: False, charged=lambda f: t >= 86.):
            self.assertFalse(focus.wait(s, 60.))
            advance(.15)
            self.assertTrue(focus.wait(s, 60.))
        self.assertGreaterEqual(t, 87.)
        self.assertEqual(len(nudges), 7)
        self.assertLess(max(b - a for a, b in zip([0., *nudges], nudges)), 12.3)

    def test_meter_and_start_position_are_separate_checks(self):
        frame = self.np.zeros((720, 1280, 3), self.np.uint8)
        frame[27:32, 44:205] = (122, 85, 96)
        frame[27:32, 44:120] = (235, 113, 148)
        refs = self.game.References.__new__(self.game.References)
        with patch.dict(self.screen, active=lambda f: False, maerke=lambda f,h: (-7, 52),
                        kompas=lambda f: -13):
            self.assertFalse(refs.ready(frame))
            frame[27:32, 44:205] = (235, 113, 148)
            self.assertTrue(refs.ready(frame))
            with patch.dict(self.screen, kompas=lambda f: -4):
                self.assertTrue(refs.waiting(frame))
                self.assertFalse(refs.ready(frame))
            with patch.dict(self.screen, maerke=lambda f,h: None):
                self.assertFalse(refs.ready(frame))

    def test_complete_uses_outlines_and_the_course_title(self):
        import cv2 as cv
        model = self.game.References.__new__(self.game.References)
        model.end_title = Mock(return_value=1.)
        frame = self.np.full((720, 1280, 3), 241, self.np.uint8)
        text = (548, 144)
        cv.putText(frame, "COMPLETE", text, cv.FONT_HERSHEY_SIMPLEX, 1., (0, 0, 0), 5)
        cv.putText(frame, "COMPLETE", text, cv.FONT_HERSHEY_SIMPLEX, 1., (255, 255, 255), 2)
        edges = self.screen["edges"]
        model.word = cv.GaussianBlur(edges(frame[109:151, 546:734]), (5, 5), 0)
        self.assertTrue(model.complete(frame))
        model.end_title.return_value = .17
        self.assertFalse(model.complete(frame))
        model.end_title.return_value = 1.
        frame[:] = 15
        cv.putText(frame, "FAILED", text, cv.FONT_HERSHEY_SIMPLEX, 1., (255, 255, 255), 2)
        self.assertFalse(model.complete(frame))

    def test_require_the_four_markers_and_an_open_scope(self):
        g, s = self.game, Mock()
        with patch.object(g, "kompas", return_value=0.), patch.object(g, "roede", return_value=[(0., 1.)]):
            with self.assertRaisesRegex(RuntimeError, "Unstable"):
                g.kort_skiver(s, 4, timeout=0)
        s.pl4 = g.P0
        with patch.object(g, "kompas", return_value=74.), patch.object(g.KikPost, "aabn", return_value=False):
            with self.assertRaisesRegex(RuntimeError, "Kikkerten"):
                g.post04(s)
            s.ned.assert_not_called()

    def test_finish_requires_active_hud_gap_crossing_and_new_result(self):
        g = self.game
        for hud, x, crossed, result in [(False, 95, True, 1), (True, 120, True, 1),
                                       (True, 95, False, 1), (True, 95, True, None), (True, 95, True, 1)]:
            s = Mock()
            s.vent.return_value = result
            with patch.object(g, "active", return_value=hud), patch.object(g, "gaa") as route, \
                    patch.object(g, "loeb_i_maal", return_value=crossed) as finish:
                route.return_value.p = [x, 150]
                if hud and x < 100 and crossed and result:
                    g.maal(s)
                    s.vent.assert_called_once_with(s.refs.complete, 5.)
                else:
                    with self.assertRaises(RuntimeError):
                        g.maal(s)
                if hud and x < 100:
                    s.stick.assert_called_once_with("left", 0, 0)
                else:
                    finish.assert_not_called()
                s.tryk.assert_not_called()
