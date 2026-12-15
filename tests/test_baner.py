import ast
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, patch

import baner
import spil
from spil import local


class Catalogue(unittest.TestCase):
    def test_rounds_have_code_and_linked_data(self):
        for name, row in baner.INDEX.items():
            with self.subTest(name=name):
                self.assertGreater(baner.check_row(name, row), 0)
                self.assertTrue(spil.references(name, Path("does-not-exist")))

    def test_invalid_gold_and_wrong_log(self):
        row = baner.INDEX["Hunting-Intermediate"]
        for updates in (dict(resultat=4999), dict(resultat=9999),
                        dict(log=baner.INDEX["Cops-Master"]["log"])):
            with self.assertRaises(ValueError):
                baner.check_row("Hunting-Intermediate", dict(row, **updates))
        timed = baner.INDEX["Market-Master"]
        with self.assertRaises(ValueError):
            baner.check_row("Market-Master", dict(timed, resultat=15001))

    def test_separate_recordings(self):
        steps = list(baner.saloon_steps())
        self.assertGreater(len({step["session"] for step, _ in steps}), 1)

    def test_split_run_keeps_the_matching_revision(self):
        name = "Griffin-3-Point-Beginner"
        row = baner.INDEX[name]
        with self.assertRaises(ValueError):
            baner.check_row(name, dict(row, koder=row["koder"][::-1]))
        with self.assertRaises(ValueError):
            baner.check_row(name, dict(row, koder=row["koder"][:1]))

    def test_griffin_advanced_needs_no_other_archive_on_the_import_path(self):
        # Importing Saloon would pull in Market's advanced.py under the same module name.
        folder = (baner.ROOT / baner.INDEX["Griffin-3-Point-Advanced"]["kode"]).parent
        allowed = {"json", "sys", "zlib", "functools", "cv2", "numpy",
                   "frames", "lokale_filer", "session", "ui", "griffin_points", "focus_meter"}
        for filename in ("advanced.py", "griffin_points.py", "focus_meter.py"):
            tree = ast.parse((folder / filename).read_bytes())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertIn(alias.name, allowed)
                elif isinstance(node, ast.ImportFrom):
                    self.assertIn(node.module, allowed)

    def test_shared_source_folder_only_skips_the_published_round(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Makrooversigt.md").touch()
            for result in ("29-715", "27-708", "30-488", "01-234"):
                (root / "Griffin-3-Point" / ("Guldrunde-" + result)).mkdir(parents=True)
            out = StringIO()
            with redirect_stdout(out):
                baner.new_rounds(root)
            self.assertEqual(out.getvalue().strip(), "Kontrollér Griffin-3-Point/Guldrunde-01-234")

    def test_new_folder_detection_does_not_publish(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Makrooversigt.md").touch()
            for item in ["Cops-Master/Guldrunde-5000", "Eksempel-Master/Soelvrunde-2",
                         "Eksempel-Master/Guldrunde-8"]:
                (root / item).mkdir(parents=True)
            out = StringIO()
            with redirect_stdout(out):
                baner.new_rounds(root)
            self.assertEqual(out.getvalue().strip(), "Kontrollér Eksempel-Master/Guldrunde-8")

    def test_numbered_alien_folders_skip_only_the_archived_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Makrooversigt.md").touch()
            for name in ("01-18-guld-8025", "01-18-soelv-7475", "01-18-guld-8050"):
                (root / "Alien/Beginner" / name).mkdir(parents=True)
            out = StringIO()
            with redirect_stdout(out):
                baner.new_rounds(root)
            self.assertEqual(out.getvalue().strip(), "Kontrollér Alien/Beginner/01-18-guld-8050")


class NoConsole(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.refs = Path(self.temp.name)
        local.configure(self.refs)

    def test_offline_never_connects(self):
        with patch("socket.create_connection") as connect:
            with self.assertRaises(local.OfflineStop):
                with local.viewer():
                    self.fail("Forbindelse")
            connect.assert_not_called()

    def test_unknown_menu_never_pauses(self):
        ps = Mock()
        pad = local.Guarded(ps)
        with self.assertRaises(ValueError):
            pad.tap("options", .1)
        ps.tap.assert_not_called()
        pad.release_all()
        ps.release_all.assert_not_called()

    def test_stop_persists_but_releases(self):
        ps = Mock()
        pad = local.Guarded(ps)
        pad.tap("cross", .08)
        pad.press("l2")
        local.BASE.mkdir()
        stop = local.BASE / "STOP"
        stop.touch()
        with self.assertRaises(KeyboardInterrupt):
            pad.tap("right")
        stop.unlink()
        with self.assertRaises(KeyboardInterrupt):
            pad.tap("options")
        pad.release_all()
        ps.tap.assert_called_once_with("cross", .08)
        ps.release_all.assert_called_once()

    def test_exception_cleanup(self):
        ps = Mock()
        pad = local.Guarded(ps)
        pad.tap("cross", .08)
        with self.assertRaises(KeyboardInterrupt):
            try:
                raise KeyboardInterrupt
            finally:
                pad.release_all()
                pad.tap("options", .1)
        ps.tap.assert_called_once_with("cross", .08)
        ps.release_all.assert_called_once()

    def test_busy_and_failed_round(self):
        factory = MagicMock()
        ps = factory.return_value.__enter__.return_value
        with patch.object(local, "_client", factory):
            ps.playing.return_value = True
            with self.assertRaises(RuntimeError):
                with local.viewer():
                    self.fail("Optaget controller")
            ps.release_all.assert_not_called()
            ps.playing.return_value = False
            with self.assertRaises(ValueError):
                with local.viewer() as pad:
                    pad.press("l2")
                    raise ValueError("Afbrudt")
            ps.release_all.assert_called_once()

    def test_missing_data_and_unknown_client(self):
        with patch("sys.argv", ["spil.py", "Cops-Master", "--data", str(self.refs)]):
            with self.assertRaisesRegex(ValueError, "referencer"):
                spil.main()
        client = self.refs / "psconnector.py"
        client.write_text("raise AssertionError()")
        with self.assertRaises(ValueError):
            local.configure(self.refs, client)


if __name__ == "__main__":
    unittest.main()
