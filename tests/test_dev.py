import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAKE_CLAUDE = ROOT / "scripts" / "dev" / "fake-claude"
SANDBOX = ROOT / "scripts" / "dev" / "sandbox"
TAP = ROOT / "scripts" / "dev" / "tap"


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


class DevSandboxTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.real_home = self.tmp / "real-home"
        self.real_home.mkdir()
        self.sb = self.tmp / "sb"

    def run_sandbox(self, *args, directory=None):
        path = os.path.dirname(shutil.which("python3")) + ":/usr/bin:/bin"
        env = {"HOME": str(self.real_home), "PATH": path}
        return subprocess.run(["bash", str(SANDBOX), "--dir", str(directory or self.sb), *args],
                              capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)

    def test_sandbox_is_executable(self):
        self.assertTrue(os.access(SANDBOX, os.X_OK))

    def test_sandbox_leaves_the_real_home_alone(self):
        done = self.run_sandbox("true")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(list(self.real_home.iterdir()), [])
        self.assertTrue((self.sb / "home").is_dir())

    def test_sandbox_creates_demo_once(self):
        for _ in range(2):
            self.assertEqual(self.run_sandbox("true").returncode, 0)
        self.assertTrue((self.sb / "home" / ".factotum" / "clients" / "demo").is_dir())

    def test_sandbox_launch_reaches_the_fake_claude(self):
        done = self.run_sandbox("fct", "demo")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("fake claude:", done.stdout)
        found = re.search(r"settings (\S+):", done.stdout)
        self.assertTrue(found, done.stdout)
        inside = os.path.realpath(found.group(1)).startswith(os.path.realpath(self.sb) + os.sep)
        self.assertTrue(inside, found.group(1))

    def test_sandbox_refuses_the_real_home(self):
        (self.real_home / "keep.txt").write_text("x")
        done = self.run_sandbox("true", directory=self.real_home)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual([p.name for p in self.real_home.iterdir()], ["keep.txt"])

    def test_reset_refuses_a_foreign_folder(self):
        foreign = self.tmp / "foreign"
        foreign.mkdir()
        (foreign / "keep.txt").write_text("x")
        done = self.run_sandbox("--reset", "true", directory=foreign)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual([p.name for p in foreign.iterdir()], ["keep.txt"])

    def test_reset_rebuilds_a_sandbox(self):
        self.assertEqual(self.run_sandbox("true").returncode, 0)
        extra = self.sb / "home" / "extra.txt"
        extra.write_text("x")
        done = self.run_sandbox("--reset", "true")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(extra.exists())
        self.assertTrue((self.sb / "home" / ".factotum" / "clients" / "demo").is_dir())


class DevTapTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "home"
        self.stub = self.tmp / "stub"
        self.cellar = self.tmp / "cellar"
        self.sb = self.tmp / "sb"
        for folder in (self.home, self.stub, self.cellar):
            folder.mkdir()
        self.log = self.stub / "log"
        self.brew_stub()

    def brew_stub(self):
        script = self.stub / "brew"
        script.write_text(
            "#!/bin/sh\n"
            f'echo "$*" >> "{self.log}"\n'
            f'[ "$1" = --cellar ] && echo "{self.cellar}"\n'
            f'[ "$*" = tap ] && [ -f "{self.stub}/taps" ] && cat "{self.stub}/taps"\n'
            "exit 0\n")
        script.chmod(0o755)

    def keg(self, name, tap):
        folder = self.cellar / name / "1"
        folder.mkdir(parents=True)
        (folder / "INSTALL_RECEIPT.json").write_text(json.dumps({"source": {"tap": tap}}))

    def run_tap(self, *args, directory=None):
        path = f"{self.stub}:{os.path.dirname(sys.executable)}:/usr/bin:/bin"
        return subprocess.run([sys.executable, str(TAP), "--dir", str(directory or self.sb), *args],
                              capture_output=True, text=True, env={"HOME": str(self.home), "PATH": path},
                              stdin=subprocess.DEVNULL)

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_dev_tap_builds_the_tap_and_installs_it(self):
        done = self.run_tap()
        self.assertEqual(done.returncode, 0, done.stderr)
        repo = self.sb / "tap" / "repo"
        names = ("factotum.rb", "factotum-beta.rb", "factotum@0.0.1.rb", "factotum@0.0.2-beta.1.rb")
        for name in names:
            text = (repo / "Formula" / name).read_text()
            url = re.search(r'(?m)^\s*url "(.*)"$', text).group(1)
            sha = re.search(r'(?m)^\s*sha256 "(.*)"$', text).group(1)
            parsed = urllib.parse.urlparse(url)
            self.assertEqual(parsed.scheme, "file")
            archive = Path(urllib.parse.unquote(parsed.path))
            self.assertTrue(archive.is_relative_to(self.sb.resolve()) or archive.is_relative_to(self.sb))
            self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), sha)
            if "@" in name:
                self.assertIn("keg_only :versioned_formula", text)
                self.assertNotIn("conflicts_with", text)
        self.assertEqual(os.readlink(repo / "Aliases" / "fct"), "../Formula/factotum.rb")
        self.assertEqual(os.readlink(repo / "Aliases" / "fct-beta"), "../Formula/factotum-beta.rb")
        git = subprocess.run(["git", "-C", str(repo), "log", "--oneline"], capture_output=True, text=True)
        self.assertTrue(git.stdout.strip())
        calls = [c for c in self.calls() if c != "--cellar" and c != "tap"]
        self.assertEqual(calls, [
            f"tap factotum-dev/tap {repo}",
            "install factotum-dev/tap/factotum",
            "unlink factotum",
            "install factotum-dev/tap/factotum-beta",
            "install factotum-dev/tap/factotum@0.0.1 factotum-dev/tap/factotum@0.0.2-beta.1",
        ])
        self.assertFalse(any("antch57/tap" in c for c in self.calls()))

    def test_dev_tap_refuses_a_foreign_keg(self):
        self.keg("factotum-beta", "antch57/tap")
        done = self.run_tap()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("factotum-beta", done.stderr)
        self.assertIn("brew uninstall", done.stderr)
        self.assertFalse(any(c.startswith(("tap ", "install", "unlink")) for c in self.calls()))
        self.assertFalse((self.sb / "tap").exists())
        with self.subTest("home folder"):
            (self.home / "keep.txt").write_text("x")
            self.log.unlink()
            done = self.run_tap(directory=self.home)
            self.assertNotEqual(done.returncode, 0)
            self.assertEqual(self.calls(), [])
            self.assertEqual([p.name for p in self.home.iterdir()], ["keep.txt"])

    def test_dev_tap_fails_hard_when_brew_cellar_fails(self):
        script = self.stub / "brew"
        script.write_text(f'#!/bin/sh\necho "$*" >> "{self.log}"\nexit 1\n')
        done = self.run_tap()
        self.assertEqual(done.returncode, 1)
        self.assertIn("brew --cellar", done.stderr)
        self.assertEqual(self.calls(), ["--cellar"])
        self.assertFalse((self.sb / "tap").exists())

    def test_dev_tap_clean_removes_only_its_kegs(self):
        subprocess.run(["bash", str(SANDBOX), "--dir", str(self.sb), "true"], check=True, capture_output=True,
                       env={"HOME": str(self.home), "PATH": "/usr/bin:/bin:" + os.path.dirname(sys.executable)})
        (self.sb / "tap").mkdir()
        (self.sb / "tap" / "junk").write_text("x")
        self.keg("factotum@0.0.1", "factotum-dev/tap")
        self.keg("factotum", "antch57/tap")
        (self.stub / "taps").write_text("factotum-dev/tap\n")
        done = self.run_tap("--clean")
        self.assertEqual(done.returncode, 0, done.stderr)
        uninstalls = [c for c in self.calls() if c.startswith("uninstall")]
        self.assertEqual(uninstalls, ["uninstall --force factotum@0.0.1"])
        self.assertIn("untap factotum-dev/tap", self.calls())
        self.assertFalse((self.sb / "tap").exists())


class DevCiTest(unittest.TestCase):
    def test_ci_syntax_checks_the_sandbox_script(self):
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
        line = next(l for l in ci.splitlines() if "bash -n" in l)
        self.assertIn("scripts/dev/sandbox", line.split())


class MakefileTest(unittest.TestCase):
    def make(self, *args):
        done = subprocess.run(["make", *args], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_bare_make_lists_the_targets(self):
        out = self.make()
        for target in ("check", "test", "lowercase", "docs", "sandbox", "preview", "sandbox-reset",
                       "dev-tap", "dev-tap-clean"):
            self.assertIn(target, out)

    def test_make_check_runs_every_ci_check(self):
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
        commands = [m.group(1).strip() for m in re.finditer(r"^\s+run: (.+)$", ci, re.M) if m.group(1).strip() != "|"]
        self.assertGreaterEqual(len(commands), 3)
        plan = self.make("-n", "check")
        for command in commands:
            self.assertIn(command, plan)
        self.assertIn("json.loads", plan)
        self.assertIn("python3 scripts/lowercase_docs.py --check", plan)

    def test_make_test_runs_one_module(self):
        plan = self.make("-n", "test", "T=tests.test_dev")
        self.assertIn("python3 -m unittest tests.test_dev", plan)
        self.assertNotIn("discover", plan)

    def test_make_drives_the_sandbox(self):
        plan = self.make("-n", "sandbox", "SANDBOX=/tmp/sb", "CMD=fct config demo")
        for part in ("scripts/dev/sandbox", '--dir "/tmp/sb"', "fct config demo"):
            self.assertIn(part, plan)
        self.assertIn("fct demo", self.make("-n", "preview"))
        self.assertIn("--reset", self.make("-n", "sandbox-reset"))
        plan = self.make("-n", "dev-tap", "SANDBOX=/tmp/sb")
        self.assertIn("scripts/dev/tap", plan)
        self.assertIn('--dir "/tmp/sb"', plan)
        self.assertIn("--clean", self.make("-n", "dev-tap-clean"))


if __name__ == "__main__":
    unittest.main()
