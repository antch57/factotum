import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAKE_CLAUDE = ROOT / "scripts" / "dev" / "fake-claude"


def min_claude():
    spec = importlib.util.spec_from_file_location("factotum_core", ROOT / "factotum.py")
    core = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core)
    return core.MIN_CLAUDE


class FakeClaudeTest(unittest.TestCase):
    def run_fake(self, *args, **env):
        return subprocess.run([sys.executable, str(FAKE_CLAUDE), *args], capture_output=True, text=True,
                              env={**os.environ, **env})

    def test_fake_claude_is_executable(self):
        self.assertTrue(os.access(FAKE_CLAUDE, os.X_OK))

    def test_fake_claude_passes_the_version_check(self):
        done = self.run_fake("--version")
        found = re.search(r"(\d+)\.(\d+)\.(\d+)", done.stdout)
        self.assertEqual(done.returncode, 0)
        self.assertGreaterEqual(tuple(map(int, found.groups())), min_claude())
        self.assertIn("1.0.0", self.run_fake("--version", FAKE_CLAUDE_VERSION="1.0.0").stdout)

    def test_fake_claude_prints_argv_and_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / "settings.json"
            settings.write_text('{"k": 1}')
            done = self.run_fake("--model=sonnet", "--settings", str(settings))
        self.assertEqual(done.returncode, 0)
        self.assertIn("fake claude:", done.stdout)
        self.assertIn("--model=sonnet", done.stdout)
        self.assertIn('{"k": 1}', done.stdout)

    def test_fake_claude_logs_argv_as_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "argv.json"
            self.run_fake("a", "b c", FAKE_CLAUDE_LOG=str(log))
            self.assertEqual(json.loads(log.read_text()), ["a", "b c"])


if __name__ == "__main__":
    unittest.main()
