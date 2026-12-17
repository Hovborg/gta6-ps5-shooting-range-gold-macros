"""Exercise the Master entry without a game connection."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import loop_player


class ZombieMaster(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import zombie_refs
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for Zombie image tests")
        self.builder, self.np = zombie_refs, np
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        script = baner.ROOT / baner.INDEX["Zombie-Master"]["kode"]
        self.game = self.enterContext(loop_player.package(script.parent))
        self.assertEqual(self.game.__file__, str(script))

    def test_isolated_master_target_types_and_shotgun_projection(self):
        g = self.game
        self.assertEqual(set(g.zfigur.NAER), set("ABCDFHI"))
        self.assertEqual(sum(map(len, g.zfigur.NAER.values())), 27)
        script = baner.ROOT / baner.INDEX["Zombie-Advanced"]["kode"]
        with loop_player.package(script.parent) as advanced:
            self.assertEqual(set(advanced.zfigur.NAER), set("ABCDEFG"))
            self.assertEqual(g.zfigur.YH["I"], (486, 512))
        m = g.HModel()
        v = self.builder.pose(m, (870., 395.), (801., 363.))
        self.np.testing.assert_allclose(m.hjem((801., 363.), v), (870., 395.), atol=1.)

    def test_title_width_rejects_an_advanced_reference(self):
        title = self.np.zeros((22, 164), self.np.uint8)
        title[3:17, 14:19] = title[3:17, 145:150] = 1

        def build(refs, root, packs):
            refs.labels = (title,)
            refs.view = Mock()

        g = self.game
        with patch.object(g.ZombieReferences, "__init__", build):
            self.assertIsInstance(g.References().model, g.HModel)
            title[3:17, 4:9] = title[3:17, 154:159] = 1
            with self.assertRaisesRegex(ValueError, "MASTER"):
                g.References()

    def test_wrong_screen_rejected_before_first_stick(self):
        s = Mock()
        s.vent.return_value = None
        with self.assertRaisesRegex(RuntimeError, "MASTER"):
            self.game.start(s, Mock(), Mock())
        s.stick.assert_not_called()
        s.tryk.assert_not_called()

    def test_vertical_reset_and_compass_after_settling(self):
        g = self.game
        for moving, settled, accept in [(None, 88, False), (76, 88, True),
                                        (76, 102, False), (76, None, False)]:
            s = Mock()
            s.refs.heading.side_effect = [-136, settled]
            with self.subTest(moving=moving, settled=settled), patch.object(g, "restart") as reset, \
                    patch.object(g, "drej_til", return_value=moving):
                if accept:
                    g.start(s, Mock(), Mock())
                    reset.assert_called_once()
                else:
                    with self.assertRaises(RuntimeError):
                        g.start(s, Mock(), Mock())
                    reset.assert_not_called()
                self.assertEqual(s.stick.call_args_list, [
                    call("right", 0, 1), call("right", 0, 0), call("right", 0, -1), call("right", 0, 0)])
                self.assertEqual(s.sov.call_args_list[:4], [call(1.6), call(.35), call(.6), call(.5)])

    def test_midpoint_covers_a_pair(self):
        g = self.game
        q = g.Mester(Mock(), Mock())
        self.assertEqual(q.mag, 12)
        targets = [SimpleNamespace(ved=lambda t, x=x: x, y=393., s=1.) for x in (600., 650.)]
        _, weight, x, y = q.bedste(targets, 1., 610., 399.)
        self.assertEqual((weight, x, y), (2., 625., 396.))
        q.mag = 5
        q.lad("pause")
        q.s.tryk.assert_called_once_with("square")
        self.assertEqual(q.mag, 12)

    def test_crawler_and_roof_match_regions(self):
        g = self.game
        for name, x, y, score, expected in [
            ("H", 831, 468, .58, True), ("H", 831, 468, .45, False),
            ("I", 1018, 499, .83, True), ("I", 930, 499, .83, False),
            ("B", 1478, 348, .50, True), ("B", 1478, 380, .50, False),
        ]:
            target = SimpleNamespace(n=name, x=x, y=y, r=score, s=1.)
            self.assertEqual(g.godt(target), expected)

    def test_freshness_and_clock_at_fire_time(self):
        g = self.game
        q = SimpleNamespace(t=10., last_clock=10., u=30.)
        current = [SimpleNamespace(O=[(10., 640.)])]
        self.assertTrue(g.shot_ready(q, current, 10.1))
        self.assertFalse(g.shot_ready(q, current, 10.7))
        self.assertFalse(g.shot_ready(q, [SimpleNamespace(O=[(9.8, 640.)])], 10.1))
        q.u = .2
        self.assertFalse(g.shot_ready(q, current, 10.1))
        q.last_clock = None
        self.assertFalse(g.shot_ready(q, current, 10.1))

    def test_camera_loss_waits_without_search_or_trigger(self):
        q, aim = Mock(), Mock()
        q.se.return_value = False
        with patch.object(self.game, "now", return_value=2.):
            self.game.mester(Mock(), aim, q, 1.)
        self.assertEqual(q.se.call_count, 5)
        q.til.assert_called_once()
        aim.drej.assert_not_called()
        aim.skyd.assert_not_called()

    def test_attempt_releases_buttons_and_requires_fresh_complete(self):
        g = self.game
        with patch.object(g, "Attempt") as session, patch.object(g, "start"), \
                patch.object(g, "Mester") as turn, patch.object(g, "mester", side_effect=g.Finished):
            s = session.return_value.__enter__.return_value
            turn.return_value.last_clock = 10.
            s.vent.return_value = None
            with self.assertRaisesRegex(RuntimeError, "confirmed"):
                g.run(Mock(), Mock())
            self.assertEqual(s.op.call_args_list, [call("r2"), call("l2")])
            s.vent.return_value = object()
            self.assertIs(g.run(Mock(), Mock()), True)
            turn.return_value.last_clock = None
            with self.assertRaisesRegex(RuntimeError, "confirmed"):
                g.run(Mock(), Mock())
