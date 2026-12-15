"""Agent contract. No PS5, saved sessions or network required."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import baner
import spil


class AgentCLI(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([sys.executable, "-B", str(baner.ROOT / "ai.py"), *args],
                              capture_output=True, text=True, cwd=baner.ROOT.parent,
                              encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def test_handoff_matches_every_playable_macro_and_its_logs(self):
        result = self.call("export")
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = json.loads(result.stdout)
        self.assertEqual(set(packet["challenges"]), set(baner.INDEX))
        saloon = packet["challenges"]["Saloon-Beginner"]
        self.assertEqual(saloon["target"], {"unit": "points", "value": 4000, "operator": ">="})
        self.assertIn("booth 4", saloon["caution"])
        self.assertEqual(len(saloon["runs"]), 1)
        self.assertEqual(len(saloon["runs"][0]), 58)
        self.assertTrue(all(len(event) == len(saloon["columns"]) for event in saloon["runs"][0]))
        self.assertEqual(saloon["runs"][0][-1][:5], ["12c", 4125, 5, 5946, 12])
        self.assertIn("Guldrunde-4125/051900_saloonLive/", saloon["logs"][0])
        self.assertNotIn(str(baner.ROOT), str(packet))
        self.assertEqual(len(packet["challenges"]["Hunting-Beginner"]["logs"]), 2)
        for key, entry in packet["challenges"].items():
            self.assertTrue((baner.ROOT / entry["source"]).is_file())
            self.assertEqual(entry["logs"], baner.INDEX[key]["log"])
            for path, run in zip(entry["logs"], entry["runs"], strict=True):
                self.assertEqual(run, json.loads((baner.ROOT / path).read_bytes())["events"])
        self.assertEqual(packet["challenges"]["Market-Advanced"]["target"],
                         {"unit": "elapsed_ms", "value": 12000, "operator": "<="})
        self.assertEqual(packet["challenges"]["Zombie-Beginner"]["target"],
                         {"unit": "points", "value": 6000, "operator": ">="})
        self.assertEqual(packet, json.loads((baner.ROOT / "AI.json").read_bytes()))

    def test_data_includes_observations_and_relative_missing_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", "Zombie-Beginner", "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertIn("timing_live/191439_zombiePlay/a3.png", row["missing"])
            self.assertIn(6175, [e[1] for e in row["runs"][0]])
            self.assertNotIn(tmp, str(row))

    def test_griffin_split_time_trial(self):
        name = "Griffin-3-Point-Beginner"
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", name, "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual((row["location"], row["range"], row["difficulty"]),
                             ("Griffin", "3-Point", "Beginner"))
            self.assertEqual(row["target"], {"unit": "elapsed_ms", "value": 30000, "operator": "<="})
            self.assertEqual(row["run_sources"], baner.INDEX[name]["koder"])
            self.assertEqual(row["source"], row["run_sources"][1])
            self.assertEqual([len(events) for events in row["runs"]], [81, 64])
            self.assertEqual(row["runs"][0][-1][0], "pause")
            self.assertEqual(row["runs"][1][-2][0], "final")
            self.assertEqual(row["files"], row["missing"])
            self.assertIn("timing_live/naarHunting/065534_GRestart.png", row["missing"])
            self.assertNotIn(tmp, str(row))

    def test_griffin_intermediate_has_its_own_menu_and_log(self):
        name = "Griffin-3-Point-Intermediate"
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", name, "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual(row["target"], {"unit": "elapsed_ms", "value": 30000, "operator": "<="})
            self.assertEqual(row["difficulty"], "Intermediate")
            self.assertIn("timing_live/naarHunting/072231_GISelect.png", row["missing"])
            self.assertNotIn("timing_live/naarHunting/065534_GRestart.png", row["missing"])
            self.assertEqual(len(row["runs"]), 1)
            self.assertEqual(row["observations"], 145)
            self.assertIn("focus", [event[0] for event in row["runs"][0]])
            self.assertIn("Focus", row["caution"])

    def test_griffin_advanced_preserves_mixed_events_and_input_times(self):
        name = "Griffin-3-Point-Advanced"
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", name, "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual(row["target"], {"unit": "elapsed_ms", "value": 40000, "operator": "<="})
            self.assertEqual(row["files"], row["missing"])
            self.assertIn("timing_live/naarHunting/073309_GARestart.png", row["missing"])
            self.assertNotIn(tmp, str(row))
            log = json.loads((baner.ROOT / row["logs"][0]).read_bytes())
            self.assertEqual(row["runs"], [log["events"]])
            self.assertEqual(row["inputs"], [log["inputs"]])
            self.assertEqual((row["observations"], len(row["inputs"][0])), (298, 216))
            self.assertEqual(row["inputs"][0][0][:3], [0.07, "stick", "left"])
            self.assertEqual(row["runs"][0][-2][0], "final")
            for event in row["runs"][0]:
                self.assertEqual(len(event), len(row["event_columns"].get(event[0], row["columns"])))
            for command in row["inputs"][0]:
                self.assertEqual(len(command), len(row["input_columns"][command[1]]))

    def test_hunting_master_preserves_both_clocks(self):
        name = "Hunting-Master"
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", name, "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual(row["target"], {"unit": "points", "operator": ">=", "value": 10000})
            self.assertIn("timing_live/huntMasterRetry.png", row["missing"])
            self.assertTrue(any(f.endswith(".jpg") for f in row["files"]))
            self.assertNotIn(tmp, str(row))
            log = json.loads((baner.ROOT / baner.INDEX[name]["log"][0]).read_bytes())
            self.assertEqual(row["runs"], [log["events"]])
            self.assertEqual(row["inputs"], [log["inputs"]])
            self.assertEqual(row["start_ms"], [log["start_ms"]])
            self.assertEqual(set(row["event_columns"]), {"before", "resumed"})
            self.assertLess(row["inputs"][0][3][0], row["start_ms"][0])
            self.assertGreater(row["inputs"][0][4][0], row["start_ms"][0])
            self.assertEqual(row["observations"], 280)
            self.assertEqual(row["runs"][0][-3], ["delay37", 10200, 5, 12389, 54521])
            self.assertEqual(len(row["inputs"][0]), 225)
            for event in row["runs"][0]:
                key = "tracking_columns" if event[0].startswith("h") else "columns"
                self.assertEqual(len(event), len(row[key]))
            for command in row["inputs"][0]:
                columns = row["input_columns"][command[1]]
                self.assertEqual(columns[0], "log_elapsed_ms")
                self.assertEqual(len(command), len(columns))

    def test_saloon_intermediate_preserves_tracking_and_score_checks(self):
        name = "Saloon-Intermediate"
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", name, "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual(row["target"], {"unit": "points", "operator": ">=", "value": 7500})
            self.assertIn("timing_live/182059_salStick/selected.png", row["missing"])
            self.assertIn("timing_live/175538_salStick/h91.jpg", row["missing"])
            self.assertNotIn("ranch/taoptR.png", row["files"])
            self.assertNotIn(tmp, str(row))
            log = json.loads((baner.ROOT / baner.INDEX[name]["log"][0]).read_bytes())
            self.assertEqual(row["runs"], [log["events"]])
            self.assertEqual(row["inputs"], [log["inputs"]])
            self.assertEqual(row["start_ms"], [log["start_ms"]])
            self.assertEqual(row["observations"], 293)
            self.assertEqual(len(row["inputs"][0]), 201)
            self.assertAlmostEqual(row["start_ms"][0] - row["inputs"][0][3][0], 2950, delta=2)
            for command in row["inputs"][0]:
                self.assertEqual(len(command), len(row["input_columns"][command[1]]))
            scores = []
            for event in row["runs"][0]:
                if event[0].startswith("pt"):
                    scores.append(event)
                    self.assertEqual(len(event), len(row["columns"]))
                else:
                    self.assertEqual(len(event), len(row["tracking_columns"]))
            self.assertEqual(len(scores), 38)
            self.assertIsNone(scores[16][3])
            self.assertIsNone(scores[36][2])
            self.assertEqual(scores[31][1], scores[30][1])
            self.assertEqual(scores[-1], ["pt38", 7675, 5, 16992, 15, 17])

    def test_saloon_master_reports_penalties_separately(self):
        name = "Saloon-Master"
        with tempfile.TemporaryDirectory() as tmp:
            result = self.call("data", name, "--data", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual(row["target"], {"unit": "points", "operator": ">=", "value": 8000})
            self.assertIn("timing_live/siCar288149581.png", row["missing"])
            self.assertIn("timing_live/184943_salStick/h32.jpg", row["missing"])
            self.assertNotIn("timing_live/182059_salStick/selected.png", row["files"])
            self.assertNotIn(tmp, str(row))
            log = json.loads((baner.ROOT / baner.INDEX[name]["log"][0]).read_bytes())
            self.assertEqual(row["runs"], [log["events"]])
            self.assertEqual(row["inputs"], [log["inputs"]])
            self.assertEqual(row["start_ms"], [log["start_ms"]])
            self.assertEqual(row["observations"], 312)
            self.assertEqual(len(row["inputs"][0]), 213)
            self.assertEqual(row["inputs"][0][4][1:], ["press", "l2"])
            self.assertAlmostEqual(row["inputs"][0][4][0], row["start_ms"][0], delta=1)
            for command in row["inputs"][0]:
                self.assertEqual(len(command), len(row["input_columns"][command[1]]))
            for event in row["runs"][0]:
                columns = row["columns"] if event[0].startswith("pt") else row["tracking_columns"]
                self.assertEqual((columns[4], columns[-1]), ("bullseyes", "penalties"))
                self.assertEqual(len(event), len(columns))
                self.assertEqual(event[-1], 0)
            self.assertEqual(row["runs"][0][-1], ["pt44", 8350, 5, 6456, 16, 21, 0])

    def test_plan_skips_missing_and_uses_supplied_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "refs with spaces"
            for rel in spil.references("Zombie-Beginner", root):
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            import ai
            with patch.object(ai, "HERE", Path(tmp) / "state"):
                plan = ai.execute(["plan", "--data", str(root)])
            self.assertEqual(plan["next"], "Zombie-Beginner")
            self.assertGreater(plan["challenges"]["Cops-Master"]["missing"], 0)

    def test_offline_probe_requires_retry(self):
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.skipTest("Install requirements.txt for the offline image check")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = np.zeros((720, 1280), dtype=np.uint8)
            image[112:132, 1100:1200] = 255
            image[164:199, 949:1240] = 255
            retry = cv2.imencode(".png", image)[1].tobytes()
            for name in ("Saloon-Beginner", "Saloon-Intermediate", "Saloon-Master",
                         "Griffin-3-Point-Beginner", "Griffin-3-Point-Intermediate",
                         "Griffin-3-Point-Advanced", "Hunting-Master"):
                with self.subTest(name=name):
                    for rel in spil.references(name, root):
                        path = root / rel
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(retry)
                    picture = root / "menu.png"
                    args = ("probe", name, str(picture), "--data", tmp)
                    picture.write_bytes(retry)
                    result = self.call(*args)
                    self.assertEqual(result.returncode, 0, result.stdout)
                    self.assertEqual(json.loads(result.stdout),
                                     {"id": name, "offline": True, "first_button": "cross"})
                    picture.write_bytes(cv2.imencode(".png", 255 - image)[1].tobytes())
                    wrong = self.call(*args)
                    self.assertNotEqual(wrong.returncode, 0)
                    self.assertIn("genstart", json.loads(wrong.stdout)["error"])
                    if name.startswith("Saloon-"):
                        wrong_title = image.copy()
                        wrong_title[112:132, 1100:1200] = 0
                        wrong_title[112:132, 1055:1090] = 255
                        picture.write_bytes(cv2.imencode(".png", wrong_title)[1].tobytes())
                        wrong = self.call(*args)
                        self.assertNotEqual(wrong.returncode, 0)
                        self.assertIn("genstart", json.loads(wrong.stdout)["error"])

    def test_live_requires_explicit_client(self):
        result = self.call("run", "Zombie-Beginner", "--seen", "stale")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--live", result.stderr)


class AgentTurns(unittest.TestCase):
    def setUp(self):
        import ai
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.work = self.root / "work"
        self.key = "Zombie-Beginner"
        self.home = self.root / "ai"
        self.main = ai.execute
        self.enterContext(patch.object(ai, "HERE", self.home))
        self.view = self.enterContext(patch.object(spil.local, "viewer"))
        self.configure = self.enterContext(patch.object(spil.local, "configure"))
        self.pad = self.view.return_value.__enter__.return_value
        self.pad.frame.return_value = (1280, 720, bytes(1280*720*3))

    def live(self, action, *args):
        return self.main([action, *args, "--live", "fake client.py", "--data", str(self.work)])

    def test_bad_frame_and_expired_or_changed_menu_never_send_input(self):
        token = self.live("screen")["token"]
        self.pad.frame.return_value = (1280, 720, b"\xff" * (1280*720*3))
        with self.assertRaises(ValueError):
            self.live("menu", "cross", "--seen", token)
        with patch("time.time", return_value=0):
            old = self.live("screen")["token"]
        with self.assertRaises(ValueError):
            self.live("menu", "cross", "--seen", old)
        self.pad.frame.return_value = (1920, 1080, b"")
        with self.assertRaises(ValueError):
            self.live("screen")
        self.pad.menu.assert_not_called()

    def test_one_menu_action_per_screen(self):
        token = self.live("screen")["token"]
        result = self.live("menu", "right", "--seen", token)
        self.assertNotEqual(token, result["token"])
        with self.assertRaises(ValueError):
            self.live("menu", "right", "--seen", token)
        self.pad.menu.assert_called_once_with("right")

    def test_no_live_attempt_without_refs_or_after_stop(self):
        token = self.live("screen")["token"]
        with self.assertRaisesRegex(ValueError, "missing"):
            self.live("run", self.key, "--seen", token)
        with patch.object(spil.local, "guard", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.live("menu", "cross", "--seen", token)
        self.pad.menu.assert_not_called()

    def test_lock_rejects_an_overlapping_turn(self):
        from motor.ai_session import exclusive
        with exclusive(self.home):
            with self.assertRaises(RuntimeError):
                self.live("screen")
        self.view.assert_not_called()

    def test_approved_probe_and_zero_exit_still_need_a_new_result(self):
        for file in spil.references(self.key, self.work):
            path = self.work / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        token = self.live("screen")["token"]
        with patch("subprocess.run") as start, patch.object(spil, "main", return_value=True) as play:
            start.return_value = subprocess.CompletedProcess([], 0, "Første foreslåede input ('cross', 0.08). Intet sendt.\n")
            post = self.live("run", self.key, "--seen", token)
            self.assertEqual(start.call_count, 1)
            self.assertIn("--billede", start.call_args.args[0])
            self.assertNotIn("--live", start.call_args.args[0])
            self.assertIn("--live", play.call_args.args[0])
        self.assertEqual(post["pending"], self.key)
        for key, value, seen in [(self.key, "6000", token), ("Zombie-Intermediate", "6100", post["token"]),
                                 (self.key, "5999", post["token"])]:
            with self.assertRaises(ValueError):
                self.main(["record", key, "gold", value, "--seen", seen])
        state = self.main(["plan", "--data", str(self.work)])
        self.assertIsNone(state["next"])
        self.assertFalse(state["challenges"][self.key]["gold_reported"])
        self.main(["record", self.key, "gold", "6000", "--seen", post["token"]])
        state = self.main(["plan", "--data", str(self.work)])
        self.assertTrue(state["challenges"][self.key]["gold_reported"])
        self.assertFalse(state["complete"])

    def test_result_direction_and_retry(self):
        from motor.ai_session import save
        save(self.home, {"pending": "Market-Advanced", "started": True})
        token = self.live("screen")["token"]
        with self.assertRaises(ValueError):
            self.main(["record", "Market-Advanced", "gold", "12001", "--seen", token])
        self.main(["record", "Market-Advanced", "silver", "12001", "--seen", token])
        plan = self.main(["plan", "--data", str(self.work)])
        self.assertIsNone(plan["pending"])
        self.assertFalse(plan["challenges"]["Market-Advanced"]["gold_reported"])
        self.assertEqual(plan["challenges"]["Market-Advanced"]["last_medal"], "silver")

    def test_untried_challenges_go_first(self):
        from motor.ai_catalog import plan
        with patch("motor.ai_catalog.missing", return_value=[]):
            progress = {"attempts": {"Cops-Beginner": {"count": 1, "medal": "bronze"}}}
            result = plan(self.work, progress)
        self.assertEqual(result["next"], "Cops-Intermediate")

    def test_cancelled_attempt_cannot_be_recorded_as_gold(self):
        token = self.live("screen")["token"]
        with patch("motor.ai_session.missing", return_value=[]), patch("motor.ai_session.probe"), \
                patch.object(spil, "main", side_effect=KeyboardInterrupt), \
                patch("subprocess.run", side_effect=AssertionError("Detached live process")):
            with self.assertRaises(KeyboardInterrupt):
                self.live("run", self.key, "--seen", token)
        token = self.live("screen")["token"]
        with self.assertRaisesRegex(ValueError, "start"):
            self.main(["record", self.key, "gold", "6000", "--seen", token])
        self.main(["record", self.key, "unknown", "0", "--seen", token])
        self.assertIsNone(self.main(["plan", "--data", str(self.work)])["pending"])

    def test_probe_rejects_unknown_screen_even_with_clean_exit(self):
        with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, "Unknown menu")):
            with self.assertRaises(ValueError):
                self.main(["probe", self.key, "photo.png", "--data", str(self.work)])

    def test_hunting_wait_can_stop_before_countdown_finishes(self):
        from unittest.mock import Mock
        check = Mock(side_effect=[None, KeyboardInterrupt])
        with patch.object(spil.local.time, "sleep") as pause, self.assertRaises(KeyboardInterrupt):
            spil.local.guarded_wait(12.389, check)
        pause.assert_called_once_with(.025)
        with patch.object(spil.local.time, "monotonic", side_effect=[0, .005, .029, .04]), \
                patch.object(spil.local.time, "sleep") as pause:
            spil.local.guarded_wait(.04, Mock())
        self.assertEqual(pause.call_count, 2)
        self.assertAlmostEqual(pause.call_args.args[0], .011)

    def test_explicit_menu_is_limited_and_obeys_stop(self):
        from unittest.mock import Mock
        target = Mock()
        pad = spil.local.Guarded(target)
        with self.assertRaises(ValueError):
            pad.menu("invalid")
        with patch.object(spil.local, "guard", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                pad.menu("options")
        target.tap.assert_not_called()
        pad.menu("options")
        target.tap.assert_called_once_with("options", .08)
        with self.assertRaises(ValueError):
            pad.tap("options", .08)

    def test_progress_retries_only_the_same_rename_on_a_short_windows_lock(self):
        from motor.ai_session import load, save
        error = PermissionError("locked")
        error.winerror = 5
        state = {"pending": "Saloon-Intermediate", "started": True}
        replace = Path.replace
        paths = []

        def delayed(source, target):
            paths.append((source, target))
            if len(paths) == 1:
                raise error
            return replace(source, target)

        with patch.object(Path, "replace", delayed), patch("motor.ai_session.time.sleep") as wait:
            save(self.home, state)
            wait.assert_called_once_with(.025)
        self.assertEqual(len(paths), 2)
        self.assertEqual(paths[0], paths[1])
        self.assertEqual(load(self.home), state)
        with patch.object(Path, "replace", side_effect=error) as locked, \
                patch("motor.ai_session.time.sleep"), self.assertRaises(PermissionError):
            save(self.home, {})
        self.assertEqual(locked.call_count, 4)
        self.assertEqual(load(self.home), state)
        with patch.object(Path, "replace", side_effect=PermissionError()) as other, \
                self.assertRaises(PermissionError):
            save(self.home, {})
        other.assert_called_once()

    def test_short_result_image_lock_does_not_repeat_the_observation(self):
        from motor.ai_session import observe
        transient = PermissionError("locked")
        transient.winerror = 5
        replace = Path.replace
        calls = []

        def delayed(source, target):
            if target.name == "screen.png":
                calls.append((source, target))
                if len(calls) == 1:
                    raise transient
            return replace(source, target)

        self.home.mkdir(exist_ok=True)
        with patch.object(Path, "replace", delayed), patch("motor.ai_session.time.sleep"):
            observe(self.home, {}, "images")
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], calls[1])
        self.pad.frame.assert_called_once()
        self.assertTrue((self.home / "screen.png").is_file())

    def test_plan_reaches_completion_only_after_every_active_challenge(self):
        from motor.ai_catalog import plan
        from motor.ai_session import save, load
        with patch("motor.ai_catalog.missing", return_value=[]):
            for expected, row in baner.INDEX.items():
                state = load(self.home)
                queue = plan(self.work, state)
                self.assertFalse(queue["complete"])
                self.assertEqual(queue["next"], expected)
                save(self.home, dict(state, pending=expected, started=True))
                token = self.live("screen")["token"]
                self.main(["record", expected, "gold", str(row["guld"]), "--seen", token])
            queue = plan(self.work, load(self.home))
        self.assertTrue(queue["complete"])
        self.assertIsNone(queue["next"])

    def test_menu_cannot_accidentally_switch_data_folders(self):
        token = self.live("screen")["token"]
        with self.assertRaisesRegex(ValueError, "folder"):
            self.main(["menu", "up", "--live", "fake client.py", "--seen", token,
                       "--data", str(self.root / "different")])
        self.pad.menu.assert_not_called()
