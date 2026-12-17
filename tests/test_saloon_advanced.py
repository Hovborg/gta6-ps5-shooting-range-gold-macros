"""Exercise the Saloon reader, controller gates and calibration without a game client."""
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

COURSE = "Saloon-Advanced"


class SaloonPlayback(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import saloon_refs
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for the Saloon image checks")
        self.np = np
        self.builder = saloon_refs
        self.enterContext(patch.object(spil.local, "viewer", side_effect=AssertionError))
        script = baner.ROOT / baner.INDEX[COURSE]["kode"]
        self.game = self.enterContext(loop_player.package(script.parent))
        self.vision = import_module(self.game.__package__ + ".screens")

    def test_title_completion_and_restart_all_required(self):
        image = self.np.zeros((720, 1280, 3), dtype=self.np.uint8)
        image[:, ::3] = 255
        model = self.game.References.__new__(self.game.References)
        model.labels = self.vision.text_masks(image)
        self.assertTrue(model.menu(image))
        for y, x in [(75, 555), (108, 548), (644, 1168)]:
            wrong = image.copy()
            wrong[y:y+44, x:x+190] = 0
            self.assertFalse(model.menu(wrong))

    def test_no_input_on_wrong_view_and_no_retry_if_restart_fails(self):
        s = Mock()
        s.vent.return_value = None
        with self.assertRaises(RuntimeError):
            self.game.start(s)
        s.stick.assert_not_called()
        s.tryk.assert_not_called()
        s.vent.return_value = object()
        s.refs.heading.return_value = self.game.FACADE
        s.refs.menu.return_value = True
        with self.assertRaisesRegex(RuntimeError, "did not leave"):
            self.game.start(s)
        s.tryk.assert_called_once_with("cross")
        s.ned.assert_not_called()

    def test_wait_for_clock_before_targets_reload_or_focus(self):
        q = Mock(ok=True, t0=0., startet=None, skud=6, klar=0., fokus_fra=None)
        q.emner, q.gjort = {}, {}
        q.e.return_value = 1.
        q.afstand.return_value = (0., 0.)
        with patch.object(self.game, "now", side_effect=[1., 2., 2., 11., 11.]):
            with self.assertRaisesRegex(RuntimeError, "running clock"):
                self.game.runde(q, 30.)
        for method in (q.tag, q.lad, q.fokus, q.levende):
            method.assert_not_called()

    def test_require_new_result_even_if_the_facade_disappears(self):
        game = self.game
        with patch.object(game, "Attempt") as session, patch.object(game, "start") as start, \
                patch.object(game, "husk_tomme"), patch.object(game, "runde") as play:
            s = session.return_value.__enter__.return_value
            q = start.return_value
            q.t0, q.startet, q.fokus_fra = 1., 7., None
            play.side_effect = game.LostView()
            s.vent.return_value = None
            with self.assertRaisesRegex(RuntimeError, "confirmed"):
                game.run(Mock(), Mock())
            s.op.assert_called_once_with("l2")
            s.vent.return_value = object()
            self.assertIs(game.run(Mock(), Mock()), True)
            q.startet = None
            with self.assertRaisesRegex(RuntimeError, "confirmed"):
                game.run(Mock(), Mock())

    def test_projection_and_rejection_of_incomplete_calibration(self):
        model = self.vision.Model()
        v = self.builder.pose(model, (708., 308.), (651., 334.))
        x, y = model.skaerm((708., 308.), v)
        self.assertLess(abs(x - 651.) + abs(y - 334.), 1.)
        with self.assertRaisesRegex(ValueError, "empty slot"):
            dict(self.vision.targets({}))
        with TemporaryDirectory() as folder:
            out = StringIO()
            with redirect_stdout(out):
                spil.main([COURSE, "--data", folder, "--filer"])
            self.assertEqual(out.getvalue().count("mangler saloon_advanced/"), 7)
            with self.assertRaisesRegex(ValueError, "7 lokale referencer"):
                spil.main([COURSE, "--data", folder, "--billede", str(Path(folder) / "missing.png")])
