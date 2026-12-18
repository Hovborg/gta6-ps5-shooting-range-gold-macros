"""Offline checks for the Compound Master route, menu and target reader."""
import importlib
import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import loop_player
from motor.compound_master import COURSE, LOG, RESULT_SHA256, SOURCE, SOURCE_SHA256


class Archive(unittest.TestCase):
    def test_scanner_needs_the_correct_level_photo_and_input(self):
        for level, photo, log, known in (
            ("Master", RESULT_SHA256, SOURCE_SHA256, True),
            ("Intermediate", RESULT_SHA256, SOURCE_SHA256, False),
            ("Master", "other", SOURCE_SHA256, False),
            ("Master", RESULT_SHA256, "other", False),
        ):
            with self.subTest(level=level, photo=photo, log=log), TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "Makrooversigt.md").touch()
                folder = root / "Griffin-Compound" / level / "Guld" / "round"
                folder.mkdir(parents=True)
                (folder / "efter09.jpg").touch()
                (folder / "input.json").touch()
                output = StringIO()
                with patch.object(baner, "digest", side_effect=[photo, log]), redirect_stdout(output):
                    baner.new_rounds(root)
                self.assertEqual(not output.getvalue(), known)


class CompoundMaster(unittest.TestCase):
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
        self.game = self.enterContext(loop_player.package((baner.ROOT / SOURCE).parent))
        self.route = importlib.import_module(self.game.__package__ + ".route")
        self.refs = self.game.References.__new__(self.game.References)

    def test_requires_master_and_map_highlighted(self):
        f = self.np.zeros((720, 1280, 3), self.np.uint8)
        f[155:177, 165:225] = 160
        self.refs.selection = Mock(return_value=1.)
        self.refs.title = Mock(return_value=1.)
        for col, expected in [(1033, False), (1062, False), (1084, True)]:
            f[111:141] = 0
            f[118:126, col:1254] = [135, 95, 220]
            self.assertEqual(self.refs.menu(f), expected)
        f[176:196, 972:1010] = 160
        self.assertFalse(self.refs.menu(f))
        f[176:196, 972:1010] = 0
        self.refs.selection.return_value = .1
        self.assertFalse(self.refs.menu(f))

    def test_marker_and_active_hud_are_required_for_exit(self):
        with (patch.object(self.route.hud, "active", return_value=True) as active,
              patch.object(self.route.verden, "maerke", return_value=(42, 17)) as marker,
              patch.object(self.route.verden, "roede", return_value=[]) as dots):
            self.assertTrue(self.refs.finish(None))
            dots.return_value = [(5, 6)]
            self.assertFalse(self.refs.finish(None))
            dots.return_value = []
            marker.return_value = None
            self.assertFalse(self.refs.finish(None))
            marker.return_value = (42, 17)
            active.return_value = False
            self.assertFalse(self.refs.finish(None))

    def test_one_resume_even_when_focus_wait_spans_two_windows(self):
        g = self.game
        with (patch.object(g, "CompoundRound") as session, patch.object(g, "charge") as wait,
              patch.object(g.navigation, "drej_til") as turn, patch.object(g, "route") as route):
            s = session.return_value.__enter__.return_value
            wait.side_effect = [False, True]
            with redirect_stdout(StringIO()):
                self.assertTrue(g.run(Mock(), self.refs))
            self.assertEqual(s.tryk.call_args_list, [call("options", .083)])
            self.assertEqual(session.return_value.__exit__.call_count, 3)
            turn.assert_called_once_with(s, 116., tid=1.5, taet=2.)
            route.assert_called_once_with(s)

    def test_no_route_on_missing_menu_start_or_recheck(self):
        g = self.game
        for states, presses in (([None], 0), ([1, None], 1), ([1, 1, None], 1)):
            with (patch.object(g, "CompoundRound") as session, patch.object(g, "charge"),
                  patch.object(g.navigation, "drej_til"), patch.object(g, "route") as route):
                s = session.return_value.__enter__.return_value
                s.vent.side_effect = states
                with self.assertRaises(RuntimeError):
                    g.run(Mock(), self.refs)
                self.assertEqual(s.tryk.call_count, presses)
                route.assert_not_called()
                self.assertIs(session.return_value.__exit__.call_args.args[0], RuntimeError)

    def test_arrow_without_a_current_ring_cannot_trigger_a_shot(self):
        aim = self.game.aim
        p = aim.Post(Mock(t=2.), aim.rifle, "05", [(0, 180, "h")], [0], p=(0, 0))
        p.nu = p.m[0]
        with patch.object(aim.midtpost.Ladt, "skyd") as fire:
            for stamp, region, quality in [(1., "h", 1.), (2., "k", 1.), (2., "h", 0.)]:
                p.nu.midset, p.nu.valg, p.nu.kval = stamp, region, quality
                with self.assertRaisesRegex(RuntimeError, "ring"):
                    p.g.skyd()
            fire.assert_not_called()
            p.nu.kval = .35
            p.g.skyd()
            fire.assert_called_once_with(p.g)

    def test_all_waypoints_and_target_groups_match_recording(self):
        r = self.route
        s = Mock(haeld=0.)
        log = json.loads((baner.ROOT / LOG).read_bytes())
        markers = [e[2] for e in log["events"] if e[0] == "target_offsets"]
        # Frame 404 projects the first pair 82.93 px apart. Rounding the map
        # coordinates for the log moves the gap below the 80 px order switch.
        first = [(-161.66, 76.73), (-98.98, 67.46), (-144.83, 107.17),
                 (-129.99, 145.61), (-86.05, 100.93)]
        self.assertEqual([[round(x), round(y)] for x, y in first], markers[0])
        markers[0] = first
        legs, groups = [], []

        def walk(session, anchors, path, *args, **kwargs):
            legs.append([list(pt) for pt in path])

        def shoot(session, number, points, *args, **kwargs):
            groups.append((number, len(points), kwargs.get("order")))

        with (patch.object(r.maze, "loeb", side_effect=walk),
              patch.object(r.navigation, "gaa", side_effect=walk),
              patch.object(r.navigation, "drej_til"), patch.object(r, "collect") as collect,
              patch.object(r.maze, "status"), patch.object(r, "shoot", side_effect=shoot),
              patch.object(r.maze, "kort_skiver", side_effect=markers),
              patch.object(r.verden, "maerke", return_value=(10, 20)),
              patch.object(r.verden, "kompas", return_value=56.6),
              patch.object(r.maze, "fokus") as focus, patch.object(r, "level", return_value=.2),
              patch.object(r.hud, "active", return_value=True), patch.object(r.maze, "loeb_i_maal") as exit_field):
            r.route(s)
        self.assertEqual(legs, [e[3][1:] for e in log["events"] if e[0] == "route_plan"])
        self.assertEqual([(n, count) for n, count, _ in groups],
                         [(int(e[2]), e[3]) for e in log["events"] if e[0] == "station_result"])
        for number, count, order in groups:
            expected = [e[3] for e in log["events"] if e[0] == "shot" and int(e[2]) == number]
            self.assertEqual(order or list(range(count)), expected)
        self.assertEqual([c.args[1].navn for c in collect.call_args_list],
                         ["Duke 1922", "Kozlov KVGA-12", "Duke 556"])
        self.assertEqual(focus.call_args_list, [call(s, True), call(s, False)])
        exit_field.assert_called_once()
        s.vent.assert_called_with(s.refs.complete, 5.)

    def test_both_landings_require_the_next_marker(self):
        r = self.route
        for n in (4, 5):
            s = Mock()
            s.vent.side_effect = [1, None]
            with (patch.object(r.maze, "loeb"), patch.object(r.maze, "status"),
                  patch.object(r.navigation, "drej_til"), self.assertRaisesRegex(RuntimeError, "Landing")):
                r.landing(s, n)

    def test_charge_requires_45_consecutive_frames(self):
        g = self.game
        s = Mock()
        s.refs.ready.side_effect = [True]*44 + [False] + [True]*45
        with patch.object(g.hud, "active", return_value=False):
            self.assertTrue(g.charge(s, 1.))
        self.assertEqual(s.billede.call_count, 90)
        with patch.object(g.hud, "active", return_value=True), self.assertRaises(RuntimeError):
            g.charge(s, 1.)

    def test_crop_inventory_and_rejection_of_wrong_size(self):
        templates = importlib.import_module(self.game.__package__ + ".templates")
        expected = {"griffin/compound-master/" + key + ".png" for key, _, _ in templates.CROPS}
        paths = json.loads((baner.ROOT / "referencer.json").read_bytes())[COURSE]
        self.assertEqual(len(expected), 16)
        self.assertEqual(set(paths) - expected, {
            "griffin/compound-master/complete.jpg", "griffin/compound-master/map.png",
            "griffin/loop/advanced-arrow.png", "griffin/loop/north.jpg", "griffin/loop/hud.jpg",
            "griffin/loop/finish.jpg",
        })
        with self.assertRaisesRegex(ValueError, "baand"):
            templates.templates()

    def test_first_and_last_stations_wait_for_the_previous_target(self):
        aim = self.game.aim
        s = Mock(fok=1.)
        for name, order, delay in (("01", [0, 1, 2, 4, 3], .57), ("07", [0, 1, 2, 3], .95)):
            p = aim.Post(s, aim.pistol, name, [(i*20, 180, "h") for i in order], order, p=(0, 0))
            p.g.skudtid = 3.
            with (patch.object(aim.MasterPost, "en", return_value=True), patch.object(p, "billede")):
                self.assertTrue(p.en(p.m[order[3]]))
                s.til.assert_called_with(3. + delay)

    def test_finish_needs_a_new_complete_screen(self):
        r = self.route
        for states, steps in [([None], 0), ([1, None], 1)]:
            s = Mock()
            s.vent.side_effect = states
            with (patch.object(r.navigation, "drej_til"), patch.object(r.maze, "status"),
                  patch.object(r.navigation, "gaa") as route,
                  patch.object(r.hud, "active", return_value=False), self.assertRaises(RuntimeError)):
                r.finish(s)
            self.assertEqual(route.call_count, steps)

    def test_unconfirmed_shot_does_not_count_as_departure(self):
        r = self.route
        with patch.object(r.aim, "Post") as post, patch.object(r.maze, "status"):
            post.return_value.v = 1.
            post.return_value.koer.return_value = 1
            post.return_value.m = [Mock(skud=0)]
            with self.assertRaisesRegex(RuntimeError, "Unconfirmed"):
                r.shoot(Mock(haeld=0.), 1, [(50, 180)], .35)


if __name__ == "__main__":
    unittest.main()
