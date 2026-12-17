"""Loop Advanced regression checks with in-memory references and no viewer."""
from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, call, patch

import baner
import spil
from motor.ai_catalog import challenge
from motor.loop_player import package


NAME = "Griffin-Loop-Advanced"
CODE = (baner.ROOT / baner.INDEX[NAME]["kode"]).parent


class LoopDiscovery(unittest.TestCase):
    def test_only_skip_matching_result_and_input_together(self):
        from motor.loop_advanced import RESULT_SHA256, SOURCE_SHA256
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Makrooversigt.md").touch()
            folder = root / "Griffin-Loop/Advanced/Guld/copy"
            folder.mkdir(parents=True)
            (folder / "resultat-36161.jpg").touch()
            (folder / "input-36161.json").touch()
            for source, expected in [(SOURCE_SHA256, ""), ("0" * 64, "Kontrollér Griffin-Loop/Advanced/Guld/copy\n")]:
                out = StringIO()
                with patch.object(baner, "digest", side_effect=[RESULT_SHA256, source]), redirect_stdout(out):
                    baner.new_rounds(root)
                self.assertEqual(out.getvalue(), expected)


class LoopPlayback(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import scipy.optimize
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for the Advanced image checks")

        def fixture(path, *args):
            if Path(path).name == "advanced-arrow.png":
                arrow = np.zeros((21, 29, 3), np.uint8)
                arrow[6:16, 5:24, 2] = 220
                return arrow
            frame = np.zeros((720, 1280, 3), np.uint8)
            frame[:, ::2] = 255
            return frame

        self.enterContext(patch.object(cv2, "imread", side_effect=fixture))
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        self.game = self.enterContext(package(CODE))
        self.gl = import_module(self.game.__package__ + ".gl")
        self.io = self.gl.Spil(Mock(), Mock())

    def test_second_leg_matches_dispatch_and_timing(self):
        data = challenge(NAME)
        recording = self.game.second_leg()
        start, size, duration = next(e[1:] for e in data["runs"][0] if e[0] == "movement_recording")
        sent = [r for r in data["inputs"][0] if r[0] >= start][:size]
        self.assertEqual(len(recording), size)
        self.assertEqual(duration, 1000 * recording[-1]["t"])
        for event, row in zip(recording, sent, strict=True):
            self.assertLess(abs(row[0] - start - 1000 * event["t"]), 10)
            state = (["stick", event["s"], event["x"], event["y"]] if "s" in event
                     else [event["a"], event["b"]])
            self.assertEqual(row[1:], state)
        self.assertEqual(len(spil.references(NAME, CODE)), 8)

    def test_wait_needs_two_consecutive_matches(self):
        with patch.object(self.io, "billede", side_effect=[1, 0, 1, 1]) as picture:
            self.assertEqual(self.io.vent(bool, 1), 1)
            self.assertEqual(picture.call_count, 4)

    def test_start_requires_menu_then_start_view(self):
        for views, actions in [([None], []), (["menu", None], [call("cross")])]:
            with self.subTest(views=views), patch.object(self.game, "Spil") as game_io:
                player = game_io.return_value.__enter__.return_value
                player.vent.side_effect = views
                with self.assertRaises(RuntimeError):
                    self.game.run(Mock(), Mock())
                self.assertEqual(player.tryk.call_args_list, actions)
                player.stick.assert_not_called()

    def test_full_route_order_and_single_restart(self):
        steps = [step.__name__ for step in self.game.TRIN]
        expected = [v for i in range(2, 8) for v in (f"ben{i}", f"post{i:02}")] + ["ben8"]
        self.assertEqual(steps, expected)
        with patch.object(self.game, "Spil") as game_io, patch.object(self.game.c01, "spil") as first:
            player = game_io.return_value.__enter__.return_value
            player.vent.side_effect = ["menu", "field"]
            reached = []
            route = [lambda s, name=name: reached.append(name) for name in steps]
            with patch.object(self.game, "TRIN", route), redirect_stdout(StringIO()):
                self.game.run(Mock(), Mock())
            first.assert_called_once_with(player, "field")
            player.tryk.assert_called_once_with("cross")
            self.assertEqual(reached, expected)

    def test_no_departure_on_unreadable_compass_or_skipped_targets(self):
        station = self.game.KortPost(Mock(), self.game.PISTOL, "03", self.game.T6, [0])
        with self.assertRaisesRegex(RuntimeError, "compass"):
            station.koer()
        station.h = 0.
        station.m[0].tur = 4
        with self.assertRaisesRegex(RuntimeError, "Unconfirmed targets"):
            station.koer()
        station.m[0].skud = 1
        with patch(self.game.__package__ + ".kortpost.kompas", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "confirm departure"):
                station.koer()

    def test_stop_before_leaving_second_station_without_heading(self):
        player = Mock()
        player.p.kurs = None
        player.p.g.skudtid = 0.
        with self.assertRaisesRegex(RuntimeError, "compass"):
            self.game.ben3(player)
        player.stick.assert_not_called()

    def test_result_on_first_frame_cancels_pending_sprint(self):
        player = Mock()
        player.p.p = None
        player.refs.complete.return_value = True
        self.game.ben8(player)
        player.ned.assert_not_called()
        player.vent.assert_not_called()
        self.assertEqual(player.billede.call_count, 1)
        self.assertIn(call("left", 0, 0), player.stick.call_args_list)
        self.assertTrue(all(c.args[1:] == (0, 0) for c in player.stick.call_args_list))

    def test_frozen_frame_and_stop_release_only_tracked_controls(self):
        client = self.io.pad.pad
        self.io.ned("l2")
        self.io.stick("right", .5, 0)
        self.io.kam.sidst = (self.gl.now() - 1., 1, b"")
        self.io._tjek = 0.
        with self.assertRaisesRegex(RuntimeError, "Video stopped"):
            self.io.ned("r2")
        with patch.object(self.io.kam.traad, "join"):
            self.io.__exit__(None, None, None)
        client.press.assert_called_once_with("l2")
        client.release.assert_called_once_with("l2")
        client.stick.assert_called_with("right", 0, 0)
        client.stop.assert_not_called()
        client.release_all.assert_not_called()
