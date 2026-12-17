"""Offline checks for the Hook launcher. No console, viewer or gameplay files."""
from contextlib import nullcontext, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

import baner
import spil
from motor import ai_session, loop_player
from motor.hook_data import RESULT_SHA256, SOURCE_SHA256


HOOK = "Griffin-Hook-Beginner"
ADVANCED = "Griffin-Loop-Advanced"


def script(name):
    return baner.ROOT / baner.INDEX[name]["kode"]


class HookArchive(unittest.TestCase):
    def test_only_skip_matching_mirrors(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Makrooversigt.md").touch()
            folder = root / "Griffin-Hook/Guld/Beginner-copy"
            folder.mkdir(parents=True)
            (folder / "resultat.jpg").touch()
            (folder / "input.json").touch()
            for image, inputs, duplicate in [(RESULT_SHA256, SOURCE_SHA256, True),
                                              ("0" * 64, SOURCE_SHA256, False),
                                              (RESULT_SHA256, "0" * 64, False)]:
                out = StringIO()
                with patch.object(baner, "digest", side_effect=[image, inputs]), redirect_stdout(out):
                    baner.new_rounds(root)
                self.assertEqual(not out.getvalue(), duplicate)

    def test_normal_advanced_completion_and_explicit_failures(self):
        # The frozen Advanced entry returns None after COMPLETE and raises on failure.
        module = Mock()
        with patch.object(loop_player, "package", side_effect=lambda _: nullcontext(module)), \
                patch.object(ai_session, "exclusive", side_effect=lambda _: nullcontext()), \
                patch.object(spil.local, "viewer", side_effect=lambda: nullcontext(Mock())):
            for name, result, expected in [(ADVANCED, None, True), (ADVANCED, False, False),
                                           (HOOK, None, None), (HOOK, True, True)]:
                module.run.return_value = result
                self.assertIs(loop_player.play(script(name), None, Mock()), expected)
            module.run.side_effect = RuntimeError("unconfirmed")
            with self.assertRaisesRegex(RuntimeError, "unconfirmed"):
                loop_player.play(script(ADVANCED), None, Mock())


class HookPlayback(unittest.TestCase):
    def setUp(self):
        try:
            import cv2
            import numpy as np
            import scipy.optimize
        except ModuleNotFoundError:
            self.skipTest("Install requirements.txt for the Hook image checks")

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
        self.game = self.enterContext(loop_player.package(script(HOOK).parent))

    def test_agent_can_record_after_one_completed_attempt(self):
        self.assertEqual(len(spil.references(HOOK, script(HOOK).parent)), 7)
        steps = [step.__name__ for step in self.game.TRIN]
        self.assertEqual(steps, ["ben1", "post01", "post02", "ben3", "post03", "ben4", "post04", "maal"])
        with patch.object(self.game, "Spil") as io, patch.object(self.game, "TRIN", [Mock() for _ in steps]), \
                redirect_stdout(StringIO()):
            player = io.return_value.__enter__.return_value
            player.vent.side_effect = ["menu", "field"]
            started = self.game.run(Mock(), Mock())
            for step in self.game.TRIN:
                step.assert_called_once_with(player)
            player.tryk.assert_called_once_with("cross")
        self.assertIs(started, True)
        with TemporaryDirectory() as folder:
            state = {"pending": HOOK, "started": started, "view": {"hash": RESULT_SHA256}}
            args = SimpleNamespace(id=HOOK, medal="gold", value=20201)
            ai_session.record(args, Path(folder), state)
            self.assertEqual(ai_session.load(Path(folder))["gold"][HOOK]["value"], 20201)

    def test_no_movement_without_both_gates(self):
        for views, actions in [([None], []), (["menu", None], [call("cross")])]:
            with patch.object(self.game, "Spil") as io:
                player = io.return_value.__enter__.return_value
                player.vent.side_effect = views
                with self.assertRaises(RuntimeError):
                    self.game.run(Mock(), Mock())
                self.assertEqual(player.tryk.call_args_list, actions)
                player.stick.assert_not_called()

    def test_pickup_requires_both_white_icon_and_pink_dot(self):
        import numpy as np
        model = self.game.References.__new__(self.game.References)
        model.l1 = np.zeros((22, 27), np.uint8)
        model.l1[3:19, 3:24] = 250
        model.l1[8:11, 6:20] = 0
        frame = np.zeros((720, 1280, 3), np.uint8)
        icon = frame[450:472, 500:527]
        icon[:] = model.l1[:, :, None]
        self.assertFalse(model.pickup(frame))
        frame[455:465, 558:568] = (161, 67, 254)
        self.assertTrue(model.pickup(frame))
        icon //= 2
        self.assertFalse(model.pickup(frame))

    def test_wheel_and_departure_require_confirmation(self):
        player, scope = Mock(), Mock()
        scope.pos = (0, 0)
        with patch.object(self.game.kikpost, "aabn", return_value=scope), \
                patch.object(self.game.kikkert, "find", return_value=[]), \
                patch.object(self.game.kikpost, "skyd", return_value=(188, -154)) as card, \
                patch.object(self.game.hjulpost, "skyd", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "wheel"):
                self.game.post03(player)
            self.assertEqual(card.call_count, 1)
        player.vent.return_value = None
        with patch.object(self.game, "gaa") as move, self.assertRaises(RuntimeError):
            self.game.ben4(player)
        move.assert_not_called()

    def test_hud_loss_is_not_a_result_and_never_retries(self):
        player = Mock()
        player.p.p = (413, 33)
        player.vent.return_value = None
        with patch.object(self.game, "gaa") as move, patch.object(self.game, "active", return_value=True):
            with self.assertRaisesRegex(RuntimeError, "result screen"):
                self.game.maal(player)
            move.assert_called_once()
            player.stick.assert_called_once_with("left", 0, 0)
            player.vent.assert_called_once_with(player.refs.complete, 5.)
            player.tryk.assert_not_called()
