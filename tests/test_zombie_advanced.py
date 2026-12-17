"""Exercise Zombie Advanced offline. No console or user assets are required."""
from importlib import import_module
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import loop_player


class ZombiePlayback(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import zombie_refs
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for Zombie image tests")
        self.builder, self.np = zombie_refs, np
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        script = baner.ROOT / baner.INDEX["Zombie-Advanced"]["kode"]
        self.game = self.enterContext(loop_player.package(script.parent))
        self.vision = import_module(self.game.__package__ + ".readers")

    def test_require_title_complete_and_restart(self):
        frame = self.np.zeros((720, 1280, 3), self.np.uint8)
        frame[:, ::3] = 255
        model = self.game.References.__new__(self.game.References)
        model.labels = self.vision.labels(frame)
        self.assertTrue(model.menu(frame))
        for y, x in [(75, 558), (108, 548), (644, 1168)]:
            other = frame.copy()
            other[y:y+44, x:x+190] = 0
            self.assertFalse(model.menu(other))

    def test_no_retry_or_aim_after_failed_restart(self):
        s = Mock()
        s.vent.return_value = None
        with self.assertRaises(RuntimeError):
            self.game.start(s, Mock(), Mock())
        s.stick.assert_not_called()
        s.vent.return_value = object()
        s.refs.menu.return_value = True
        with self.assertRaisesRegex(RuntimeError, "did not leave"):
            self.game.start(s, Mock(), Mock())
        s.tryk.assert_called_once_with("cross")
        s.ned.assert_not_called()

    def test_aligned_countdown_must_advance(self):
        s = Mock()
        q = self.game.Jagt(s, Mock(slut=0))
        q.KV.vinkel.side_effect = [(None, 0), ((0, 0), 75), ((0, 0), 78), ((0, 0), 70)]
        with patch.object(self.game, "ur", side_effect=[71., 71., 70.7]) as clock:
            for t in (1., 1.1, 1.2):
                s.t = t
                q.se(figurer=False)
                self.assertIsNone(q.last_clock)
            s.t = 1.4
            q.se(figurer=False)
            self.assertEqual(clock.call_count, 3)
        for t, value in [(1.5, None), (1.6, 70.7), (1.7, 74.), (1.8, 2.)]:
            q.t = t
            q.clock(value)
            self.assertEqual(q.last_clock, 1.4)
        q.t = 5.
        q.clock(67.1)
        self.assertEqual(q.last_clock, 5.)

    def test_no_shot_or_reload_on_frozen_clock_or_lost_view(self):
        for aligned in (False, True):
            q = Mock(t=30., last_clock=25., u=45.)
            q.se.return_value = aligned
            with patch.object(self.game, "now", return_value=30.):
                self.game.jagt(Mock(), Mock(), q, 1.)
            self.assertEqual(q.se.call_count, 1 if aligned else 4)
            q.skyd.assert_not_called()
            q.lad.assert_not_called()
            q.hen.assert_not_called()

    def test_prediction_requires_a_current_clear_target(self):
        q = self.game.Jagt(Mock(), Mock())
        q.t = 2.
        z = SimpleNamespace(O=[(1.05, 640.)], n="B", sr=.75)
        self.assertFalse(q.clear_shot(z, 640., 400.))
        z.O.append((q.t, 640.))
        q.E = [SimpleNamespace(x=675., y=400., s=1.)]
        self.assertTrue(q.clear_shot(z, 640., 400.))
        self.assertFalse(q.clear_shot(z, 651., 400.))

    def test_trigger_release_is_serviced_before_the_next_frame(self):
        for hold in (2, 4):
            s = Mock()
            g = self.game.Sigte(s, self.game.RIFFEL)
            q = self.game.Jagt(s, g)
            q.skyd(Mock(), hold // 2, hold)
            s.ned.assert_called_once_with("r2")
            deadline = g.skudtid + hold * self.game.P
            s.op_senere.assert_called_once_with("r2", deadline)
            self.assertEqual(s.method_calls[-1], call.til(deadline + .0005))
            s.billede.assert_not_called()

    def test_result_requires_running_clock_and_fresh_confirmation(self):
        game = self.game
        with patch.object(game, "Attempt") as session, patch.object(game, "start"), \
                patch.object(game, "Jagt") as turn, patch.object(game, "jagt", side_effect=game.Finished):
            s = session.return_value.__enter__.return_value
            turn.return_value.last_clock = 10.
            s.vent.return_value = None
            with self.assertRaisesRegex(RuntimeError, "confirmed"):
                game.run(Mock(), Mock())
            self.assertEqual(s.op.call_args_list, [call("r2"), call("l2")])
            s.vent.return_value = object()
            self.assertIs(game.run(Mock(), Mock()), True)
            turn.return_value.last_clock = None
            with self.assertRaisesRegex(RuntimeError, "confirmed"):
                game.run(Mock(), Mock())

    def test_landmark_projection_and_invalid_calibration(self):
        model = self.vision.ZModel()
        for landmark, pixel in [((870, 395), (819, 342)), ((1203, 372), (651, 334))]:
            pose = self.builder.pose(model, landmark, pixel)
            self.np.testing.assert_allclose(model.skaerm(landmark, pose), pixel, atol=1.)
        with self.assertRaisesRegex(ValueError, "image for A"):
            self.vision.targets({})
        data = {"A_image": self.np.zeros((160, 140, 3)), "A_mask": self.np.ones((160, 140))}
        with self.assertRaisesRegex(ValueError, "mask"):
            self.vision.targets(data)
