# Tasks

One branch, `fix/baseline-version-test`, from current `main`. One task, one commit. Read `brief.md` first. Do not touch `VERSION`, `.claude-plugin/` or `CHANGELOG.md`.

## 1. Stop pinning the version

- [x] 1.1 Rewrite `test_the_baseline_is_zero_zero_zero` in `PackageTest` in `tests/test_package.py` (design D1):
  - Tests-first reasoning: the failing test is the red step. Confirm it fails for the right reason first: `python3 -m unittest tests.test_package.PackageTest.test_the_baseline_is_zero_zero_zero` fails with `'0.0.1\n' != '0.0.0\n'`.
  - Rename the test to `test_release_docs_describe_the_zero_baseline`. Delete the `VERSION` assert and keep only `self.assertIn("v0.0.0", (ROOT / "docs" / "release.md").read_text())`.
  - Confirm the existing guards still cover the version: `test_package_version_matches_plugin_manifest`, `test_release_metadata_is_consistent` and `test_release_tag_matches_package_version` pass unchanged.
  - Verify:
    - `python3 -m unittest tests.test_package` shows 41 tests, OK.
    - The full suite `python3 -m unittest discover -s tests -p 'test_*.py'` shows 96 tests, OK.
    - `grep -n '"0\.0\.[0-9]\\n"' tests/test_package.py` prints nothing. Today it prints line 136, the pinned assert.
  - Commit: `test(package): stop hardcoding the baseline version`.

## Workflow follow-up

- This is CI-only, so there is no release. A `test` commit does not trigger semantic-release.
- Before the PR: run the `superpowers:requesting-code-review` skill. Push, PR and merge wait for the user's go, and the user wants nothing merged to `main` until the release-channels work lands.
