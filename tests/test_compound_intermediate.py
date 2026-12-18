"""Exercise Compound Intermediate without a viewer or a capture device."""

import importlib
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import ai_session, loop_player
from motor.compound_intermediate import COURSE, RESULT_SHA256, SOURCE_HASHES


class Archive(unittest.TestCase):
    def test_scanner_needs_the_correct_level_photo_and_both_logs(self):
        for level, photo, logs, known in (
            ("Intermediate", RESULT_SHA256, SOURCE_HASHES, True),
            ("Intermediate", RESULT_SHA256, SOURCE_HASHES[:1], False),
            ("Advanced", RESULT_SHA256, SOURCE_HASHES, False),
            ("Intermediate", "other", SOURCE_HASHES, False),
            ("Intermediate", RESULT_SHA256, ("wrong", SOURCE_HASHES[1]), False),
        ):
            with self.subTest(level=level, photo=photo, logs=logs), TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "Makrooversigt.md").touch()
                folder = root / "Griffin-Compound" / level / "Guld" / "round"
                folder.mkdir(parents=True)
                (folder / "tid1.jpg").touch()
                for i in range(len(logs)):
                    (folder / f"input-{i}.json").touch()
                output = StringIO()
                with patch.object(baner, "digest", side_effect=[photo, *logs]), redirect_stdout(output):
                    baner.new_rounds(root)
                self.assertEqual(not output.getvalue(), known)

    def test_only_compound_resumes_with_options(self):
        command = Mock(returncode=0, stdout="Første foreslåede input ('options', 0.083). Intet sendt.")
        with patch.object(ai_session.subprocess, "run", return_value=command):
            self.assertEqual(ai_session.probe(COURSE, Path(), Path())["first_button"], "options")
            with self.assertRaises((ValueError, RuntimeError)):
                ai_session.probe("Griffin-Maze-Master", Path(), Path())
            command.stdout = "Første foreslåede input ('cross', 0.083). Intet sendt."
            with self.assertRaises((ValueError, RuntimeError)):
                ai_session.probe(COURSE, Path(), Path())


class Compound(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np

            importlib.import_module("scipy.optimize")
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for the Compound image checks")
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
        self.aim = importlib.import_module(self.game.__package__ + ".aim")
        self.route = importlib.import_module(self.game.__package__ + ".route")
        self.refs = self.game.References.__new__(self.game.References)

    def test_map_requires_level_title_and_highlight(self):
        self.refs.title, self.refs.selection = Mock(return_value=1.0), Mock(return_value=1.0)
        f = self.np.zeros((720, 1280, 3), self.np.uint8)
        f[150:185, 90:290] = 144
        for col, expected in [(1033, True), (1080, False), (1110, False)]:
            f[111:141] = 0
            f[118:126, col:1254] = [135, 95, 220]
            self.assertEqual(self.refs.menu(f), expected)
        f[118:126, 1033:1254] = [135, 95, 220]
        f[176:196, 972:1010] = 160
        self.assertFalse(self.refs.menu(f))
        f[176:196, 972:1010] = 0
        self.refs.selection.return_value = 0.1
        self.assertFalse(self.refs.menu(f))

    def test_finish_needs_exit_prompt_marker_and_clear_map(self):
        self.refs.prompt = Mock(return_value=0.98)
        self.refs.active = Mock(return_value=True)
        v = self.route.verden
        with (
            patch.object(v, "maerke", return_value=(40, 100)) as marker,
            patch.object(v, "roede", return_value=[]) as dots,
        ):
            self.assertTrue(self.refs.finish(None))
            dots.return_value = [(30, 50)]
            self.assertFalse(self.refs.finish(None))
            dots.return_value = []
            marker.return_value = None
            self.assertFalse(self.refs.finish(None))
            marker.return_value = (40, 100)
            self.refs.prompt.return_value = 0.1
            self.assertFalse(self.refs.finish(None))

    def test_last_pair_does_not_repeat_shots_on_a_stale_marker(self):
        p = Mock()
        p.m = [Mock(skud=0), Mock(skud=0)]
        p.naeste.side_effect = [*p.m, None]

        def fire(target):
            target.skud += 1
            return True

        p.en.side_effect = fire
        self.assertEqual(self.aim.final_pair(p, 1.0), 2)
        self.assertEqual(p.en.call_count, 2)
        p.m[0].skud = 0
        p.naeste.side_effect = [None]
        with self.assertRaisesRegex(RuntimeError, "last pair"):
            self.aim.final_pair(p, 1.0)

    def test_silhouette_read_preserves_frame_timestamp(self):
        f = self.np.full((720, 1280, 3), 205, self.np.uint8)
        f[178:360, 610:670] = 32
        p = self.aim.CompoundPost(Mock(), self.game.maze.HAGL, "09", [(0, 100, "h")], [0], p=(0, 0))
        with (
            patch.object(self.game.maze, "kompas", return_value=158),
            patch.object(p, "prikker"),
            patch.object(self.game.kortpost, "skaerm", return_value=(0, 100)),
            patch.object(self.aim, "syn", return_value=[]),
            patch.object(self.aim, "find", return_value=[]),
        ):
            self.assertTrue(p.se(f, 5.2))
            self.assertEqual(p.m[0].midset, 5.2)

    def test_turn_and_pickup_can_end_a_leg_but_timeout_is_not_success(self):
        s = Mock(haeld=0.0)

        def run(*args, **kw):
            kw["naar"]("frame", 5)

        with patch.object(self.game.maze, "loeb", side_effect=run):
            self.route.banevej(s, "b3", [(0, 0)], [(999, 25.0, -6.0)], tagger=lambda f, d: d < 55)
        self.assertEqual(s.stick.call_args_list, [call("right", 0, 0), call("left", 0, 0)])
        self.assertEqual(s.haeld, -6.0)
        with (
            patch.object(self.game.maze, "loeb", side_effect=RuntimeError("timeout")),
            self.assertRaisesRegex(RuntimeError, "timeout"),
        ):
            self.route.banevej(s, "b3", [(0, 0)], [(999, 25.0, -6.0)])

    def test_attempt_has_one_resume_and_requires_a_new_result(self):
        for states, presses, routes, ok in [
            ([None], 0, 0, False),
            ([1, None], 1, 0, False),
            ([1, 1, None], 1, 1, False),
            ([1, 1, 1], 1, 1, True),
        ]:
            s = Mock()
            s.vent.side_effect = states
            with patch.object(self.game, "route") as route:
                if ok:
                    self.game.attempt(s)
                else:
                    with self.assertRaises(RuntimeError):
                        self.game.attempt(s)
                self.assertEqual(s.tryk.call_args_list, [call("options", 0.083)] * presses)
                self.assertEqual(route.call_count, routes)

    def test_abort_exits_the_controller_context_on_route_error(self):
        g = self.game
        with (
            patch.object(g, "CompoundRound") as session,
            patch.object(g, "route", side_effect=KeyboardInterrupt),
        ):
            with self.assertRaises(KeyboardInterrupt):
                g.run(Mock(), self.refs)
            session.return_value.__exit__.assert_called_once()
            self.assertIs(session.return_value.__exit__.call_args.args[0], KeyboardInterrupt)

    def test_route_requires_exit_prompt_before_going_to_the_door(self):
        r = self.route
        for clear in (False, True):
            s = Mock(haeld=0.0)
            # Waypoints after 03 and 07, then the objective after 10.
            s.vent.side_effect = [1, 1, 1 if clear else None]
            with (
                patch.object(r, "banevej") as leg,
                patch.object(r, "ret"),
                patch.object(r, "tag") as pickup,
                patch.object(r, "hurtig") as aim,
                patch.object(r, "syn", return_value=[]),
                patch.object(r.verden, "path_point", return_value=(12, 14)),
                patch.object(r.m, "roede", return_value=[]),
                patch.object(r.m, "maerke", return_value=(22, 16)),
                patch.object(r.m, "active", return_value=True),
                patch.object(r.m, "kompas", return_value=116),
            ):
                if clear:
                    r.route(s)
                    s.sov.assert_called_with(0.85)
                    self.assertEqual(s.stick.call_args_list[-2:], [call("left", 0, 0), call("right", 0, 0)])
                else:
                    with self.assertRaisesRegex(RuntimeError, "finish prompt"):
                        r.route(s)
                self.assertEqual(
                    [x.args[1] for x in pickup.call_args_list], ["Kalinga .50", "Duke", "Moreland"]
                )
                self.assertEqual(
                    [x.args[1] for x in aim.call_args_list],
                    ["01", "02", "03", "04", "05", "06", "07", "07b", "08", "09", "10"],
                )
                self.assertEqual(
                    [x.args[1] for x in aim.call_args_list if x.kwargs.get("fokus")], ["02", "06", "10"]
                )
                self.assertEqual(
                    [x.args[1] for x in leg.call_args_list],
                    ["b1", "b2", "b3", "b4", "b5", "b6", "b8"] + (["b11"] if clear else []),
                )
                s.tryk.assert_called_once_with("square")
                s.vent.assert_called_with(s.refs.finish, 2.)


if __name__ == "__main__":
    unittest.main()
