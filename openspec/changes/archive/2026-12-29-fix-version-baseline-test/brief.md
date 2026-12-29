# Brief: fix-version-baseline-test

**Test**
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `main` 0444f68: **96 tests, 95 pass, 1 failure**, the target test `test_package.PackageTest.test_the_baseline_is_zero_zero_zero` (`'0.0.1\n' != '0.0.0\n'`). After the fix: 96 tests, OK.
- One file: `python3 -m unittest tests.test_package` (41 tests, 1 failure today). One test: `python3 -m unittest tests.test_package.PackageTest.test_the_baseline_is_zero_zero_zero`.
- CI also runs `python3 scripts/package.py --check` (passes today).

**House style**
- Branch `fix/baseline-version-test` from current `main`. One commit: `test(package): stop hardcoding the baseline version`, ending with the harness's `Co-Authored-By:` trailer. Never amend. No `!`.
- `unittest`, 4-space indent, `test_<plain words>` names, `ROOT / ...` paths. No formatter or linter config exists; match the surrounding code.

**Key files**
- `tests/test_package.py` `PackageTest.test_the_baseline_is_zero_zero_zero`: the test to rewrite.
- `tests/test_package.py` `test_package_version_matches_plugin_manifest`, `test_release_metadata_is_consistent`, `test_release_tag_matches_package_version`: the existing version guards. Leave them as they are.
- `docs/release.md` "The baseline": the `v0.0.0` text the kept assert reads. Do not edit it.

**Gotchas**
- Do not touch `VERSION`, `.claude-plugin/*.json` or `CHANGELOG.md`; semantic-release owns them.
- `_fixture("0.1.0")`, `"9.9.9"` and similar are temp fixtures, not pins. Leave them.
- Never stage `openspec/`. Do not touch `openspec/changes/show-current-client/` or `openspec/changes/beta-release-channel/`.
