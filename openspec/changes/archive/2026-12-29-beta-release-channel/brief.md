# Build brief: beta-release-channel

`beta` prerelease channel (tags and GitHub prereleases only), `factotum@beta` formula, automatic beta resync, docs. No pushes, tap writes or GitHub settings from the build.

## Test

- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'` (the CI command). One file: `python3 -m unittest tests.test_package`.
- Baseline on `main` 0444f68: 96 tests, 95 pass. `PackageTest.test_the_baseline_is_zero_zero_zero` fails because VERSION is `0.0.1`. A separate change fixes it and must merge first. Start this branch after that fix; expect 96/96 then, and record the real count.
- Also from CI: `python3 scripts/package.py --check`, `bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh`, the JSON-parse step in `release.yml`.

## House style

- Branch `ci/beta-release-channel` from current `main`. One commit per task, using only the commit types `build`, `ci` and `docs`, so merging releases nothing. tasks.md gives each subject. The last commit is `docs(release): ...`. End each commit with the harness's `Co-Authored-By:` trailer (as on `e98cee2`). Never amend. Never stage `openspec/`.
- Python 3, standard library only (no `yaml`), four-space indent, `unittest`. Release tests live in `tests/test_package.py` `PackageTest`, with modules loaded through `importlib` at the top. Load new scripts the same way.
- Bash: `set -euo pipefail`. Workflow `run:` blocks use two-space indent. JSON: two-space indent.
- No linter or formatter is configured; CI runs the commands above.

## Key files

- `.releaserc.json` (`branches`, plugins); new `scripts/release_config.py` derives the beta config.
- `.github/workflows/release.yml`: `on.push.branches`, the `release` job, and the `homebrew` job (`RELEASE_TAG` check, seed, alias, update and PR steps).
- New `.github/workflows/sync-beta.yml` and `scripts/sync_beta.sh`.
- `scripts/release_version.py` `SEMVER`/`update_metadata`/`main`; `scripts/package.py` `SEMVER`/`version`/`validate_tag`/`ARCHIVE_EXCLUDED_FILES`.
- `scripts/update_homebrew_formula.py` `SEMVER`/`update_formula_text`/`main`; `scripts/new_release_tag.sh` tag filter.
- `factotum.rb` and new `factotum@beta.rb` (formula seeds).
- Docs (task 6 only): `docs/release.md`, `docs/install.md`, `README.md`, `CONTRIBUTING.md`.

## Gotchas

- Keep these assertions passing:
  - the text `"release_tag must match vMAJOR.MINOR.PATCH"`;
  - three `    permissions:\n` blocks in `release.yml`;
  - `"push:\n    branches:\n      - main"` (add `- beta` after it);
  - `"../factotum.rb"`;
  - no `antch57` in seeds, workflows or scripts;
  - the `ci.yml` `bash -n` line in `test_old_release_flow_is_gone` (update it with the script list).
- `test_the_baseline_is_zero_zero_zero` (or its replacement from the fix) may still look for `v0.0.0` in `docs/release.md`. The baseline section keeps it; only the `--check --tag` example changes.
- Git tests: reuse the `_new_release_tag` env (`GIT_CONFIG_GLOBAL=os.devnull`, author and committer vars). For `sync_beta.sh`, use a temp bare repo as `origin` and a fake `gh` script first on `PATH`.
- `test_build_contains_installable_source_files` builds into `dist/test-package`. Build anywhere else into a scratch dir, and never commit `dist/`.
- No `brew`, Ruby or GitHub API calls in tests; formula and workflow checks are text assertions.
- Do not run `branch-protection.sh`. Do not touch `openspec/changes/show-current-client/`, the remote, or `<owner>/homebrew-tap`.
