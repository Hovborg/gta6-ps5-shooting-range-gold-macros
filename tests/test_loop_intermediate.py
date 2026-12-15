"""Offline release checks. No client, session files or game captures required."""
from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, call, patch

import baner
import spil
from motor.ai_catalog import challenge
from motor.loop_intermediate import verify
from motor.loop_player import package

NAME = "Griffin-Loop-Intermediate"
ROW = baner.INDEX[NAME]
PACKAGE = (baner.ROOT / ROW["kode"]).parent
FOLDER = PACKAGE.parent


class IntermediateData(unittest.TestCase):
    def test_export_matches_course(self):
        item = challenge(NAME)
        self.assertEqual(item["target"], {"unit": "elapsed_ms", "operator": "<=", "value": 40000})
        self.assertEqual(item["runs"][0][-1][2:], [37527, "gold", 27, 0])
        self.assertEqual(item["clock_origin"], "first_leg")
        self.assertEqual([x["to"] for x in item["legs"]], [1, 2, 3, 4, 5, 7, 8])
        self.assertEqual([x["start_ms"] for x in item["legs"]],
                         [0, 13457.23, 22232.43, 26082.41, 36985, 45867.54, 56709.14])
        self.assertEqual([x["inputs"][-1][0] for x in item["legs"]],
                         [2190, 2798, 1530, 3051, 1155, 2993, 2480])
        self.assertEqual(len(item["inputs"][0]), 212)
        self.assertEqual(sum(len(x["inputs"]) for x in item["legs"]), 75)
        self.assertEqual(len(item["runs"][0]), 164)
        for event in item["runs"][0]:
            self.assertEqual(len(event), len(item["event_columns"][event[0]]))

    def test_no_duplicate_when_level_has_its_own_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            (src / "Makrooversigt.md").touch()
            (src / ROW["kildemappe"] / ROW["kilderunde"]).mkdir(parents=True)
            out = StringIO()
            with redirect_stdout(out):
                baner.new_rounds(src)
            self.assertEqual(out.getvalue(), "")
            files = spil.references(NAME, src)
            self.assertEqual(len(files), 23)
            self.assertEqual(len(set(files) & set(spil.references("Griffin-Loop-Beginner", src))), 9)

    def test_rejects_mismatched_course_and_missing_release(self):
        for tag, idx, value in [("leg", 3, "til-ny1.json"), ("board", 2, 40011),
                                ("frame_pose", 3, {"h": 0}), ("tap", 1, 0),
                                ("gate", -1, ["wait"]), ("elapsed", 4, False),
                                ("to7", 3, {"h": 0}), ("release", 2, "l1")]:
            with self.subTest(tag=tag):
                log = json.loads((FOLDER / "log.json").read_bytes())
                if tag == "release":
                    event = next(x for x in log["inputs"] if x[1:] == ["release", "r2"])
                else:
                    event = next(x for x in reversed(log["events"]) if x[0] == tag and
                                 (tag != "frame_pose" or x[2] == 3))
                event[idx] = value
                with self.assertRaises(ValueError):
                    verify(log, FOLDER, ROW)


class IntermediatePlayback(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for offline visual checks")
        # Only the shared HUD and zero template are loaded at import time.
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        frame[:, ::2] = 255
        self.enterContext(patch.object(cv2, "imread", return_value=frame))
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        self.game = self.enterContext(package(PACKAGE))
        self.io = Mock(last=0.)
        self.io.now.side_effect = lambda: self.io.last
        self.io.legs = self.game.prepare()
        self.refs = Mock()
        self.round = self.game.Intermediate(self.io, self.refs)

    def test_one_restart_and_distinct_start_views(self):
        game = self.game

        def frame(after):
            self.io.last = after
            return "start" if after > 1 else "menu"

        self.io.frame.side_effect = frame
        self.refs.menu.side_effect = lambda f: f == "menu"
        self.refs.entry.side_effect = lambda f: f == "start"
        for x, name in ((-99, "til-1.json"), (-125, "til-ny1.json")):
            with self.subTest(x=x), patch.object(game, "play") as play, \
                    patch.object(game, "gauge", return_value=100), \
                    patch.object(game, "north", return_value=(x, 117, .95)):
                self.io.last = 0.
                self.io.pulse.reset_mock()
                self.io.legs = game.prepare()
                self.assertTrue(self.round.execute())
                self.io.pulse.assert_called_once_with("cross", .083)
                self.assertEqual(self.io.legs[1].path.name, name)
                play.assert_called_once_with(self.round)

    def test_unstable_menu_stops_before_cross(self):
        def frame(after):
            self.io.last = after
            return after

        self.io.frame.side_effect = frame
        self.refs.menu.side_effect = lambda t: t < .1
        with self.assertRaises(self.game.NoView):
            self.round.execute()
        self.io.pulse.assert_not_called()
        self.io.leg.assert_not_called()

    def test_focus_requires_a_fresh_hud_and_releases_on_stop(self):
        posts = import_module(self.game.__package__ + ".poster")
        self.round.site = 7
        with patch.object(posts, "safe_hud", return_value=False), \
                patch.object(posts, "clusters", return_value=[]), \
                patch.object(posts, "inspect"), patch.object(posts, "gauge", return_value=99), \
                patch.object(posts, "switch") as switch, self.assertRaises(self.game.Lost):
            posts.station(self.round)
        switch.assert_not_called()
        self.assertEqual(self.io.button.call_args_list, [call("l2", True), call("l2", False)])
        self.io.pulse.assert_not_called()
