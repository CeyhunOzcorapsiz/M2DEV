"""Exercise the actual launcher with controlled child processes; no real cores/DB."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "m2dev-server"))
spec = importlib.util.spec_from_file_location("actual_server_start", ROOT / "m2dev-server/start.py")
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class Process:
    def __init__(self, pid, dead=False):
        self.pid, self.dead = pid, dead

    def poll(self):
        return 1 if self.dead else None


class StartupTests(unittest.TestCase):
    def run_launcher(self, fail_at=None, dead_at=None, pid_failure=False):
        original = os.getcwd()
        calls = []
        test_root = ROOT / "m2dev-server-src/build/startup-tests"
        test_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=test_root) as folder:
            root = Path(folder)
            for name in ["db", "auth", "channel1/core1", "channel99/core1"]:
                (root / "channels" / name).mkdir(parents=True)

            def spawn(executable, **kwargs):
                index = len(calls)
                calls.append((executable, kwargs))
                if index == fail_at:
                    raise OSError("controlled executable failure")
                return Process(100 + index, index == dead_at)

            try:
                with patch.object(launcher, "GAMEDIR", folder), patch.object(launcher, "PIDS_FILE", str(root / "pids.json")), \
                        patch.object(sys, "argv", ["start.py", "1", "--headless"]), \
                        patch.object(launcher.subprocess, "Popen", side_effect=spawn), patch.object(launcher.time, "sleep"), \
                        contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()):
                    if pid_failure:
                        with patch("builtins.open", side_effect=OSError("controlled PID write failure")):
                            status = launcher.main()
                    else:
                        status = launcher.main()
                manifest = json.loads((root / "pids.json").read_text()) if not pid_failure else {}
                return status, output.getvalue(), manifest, calls
            finally:
                os.chdir(original)

    def test_healthy_children_are_not_claimed_game_ready(self):
        status, output, manifest, calls = self.run_launcher()
        self.assertEqual(status, 0)
        self.assertEqual(len(calls), 4)
        self.assertIn("Login/ports and syserr still require verification", output)
        self.assertEqual(len(manifest["channel"]), 2)
        if os.name == "nt":
            self.assertTrue(all(kwargs["creationflags"] == launcher.subprocess.CREATE_NO_WINDOW for _, kwargs in calls))

    def test_spawn_failure_returns_failure(self):
        status, output, manifest, _ = self.run_launcher(fail_at=0)
        self.assertEqual(status, 1)
        self.assertIn("Startup failed", output)
        self.assertNotIn("Core processes started", output)
        self.assertNotIn("db", manifest)

    def test_core_dies_before_last_core_started(self):
        status, output, manifest, _ = self.run_launcher(dead_at=2)
        self.assertEqual(status, 1)
        self.assertNotIn("Core processes started", output)
        self.assertEqual(len(manifest["channel"]), 1)

    def test_pid_failure_returns_failure(self):
        self.assertEqual(self.run_launcher(pid_failure=True)[0], 1)


if __name__ == "__main__":
    unittest.main()
