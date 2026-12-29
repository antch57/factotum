# Build brief: auto-sync-beta

When `beta` has diverged from `main`, the beta sync turns on auto-merge for its pull request, using a merge commit. It does this only with `RELEASE_TOKEN`. If the merge would conflict, the sync fails the run. The docs are updated to match. The build makes no pushes, merges, API calls or GitHub setting changes.

## Test

- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'` (the CI command).
- One file: `python3 -m unittest tests.test_package`. Filters: `-k sync_beta`, `-k release_docs`.
- Baseline on `origin/main` (cd04e72):
  - all 216 tests pass, 103 of them in `tests/test_package.py`
  - `python3 scripts/package.py --check` passes
  - `python3 scripts/lowercase_docs.py --check` is clean
- CI also runs `bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh scripts/new_release_tag.sh scripts/sync_beta.sh scripts/branch-protection.sh`.

## House style

- **Branch and commits.**
  - Branch: `ci/auto-sync-beta`, from current `origin/main`. Run `git fetch --prune` first.
  - Commit subjects come from tasks.md. Use only the types `ci` and `docs`, so merging releases nothing. The last commit is `docs(release): ...`.
  - End each commit with the harness `Co-Authored-By:` trailer, as on 080ceee. Never amend, and never stage `openspec/`.
- **Python.** Python 3, standard library only, four-space indent, `unittest`. Release tests are text assertions plus real-git temp repos.
- **Bash.** `#!/usr/bin/env bash` and `set -euo pipefail`. The script stays executable.
- **Workflow YAML.** Two-space indent.
- **Docs.** Prose in docs and the README is lowercase; acronyms and code keep their case. Run `python3 scripts/lowercase_docs.py`, then `--check`. `AGENTS.md` is not in that set.
- **Checks.** No linter or formatter is configured; CI runs the commands listed under Test.

## Key files

- `scripts/sync_beta.sh`: the diverged branch (`gh pr list` / `gh pr create`), where `git merge-tree` and `gh pr merge --auto --merge` are added. The other paths stay unchanged.
- `.github/workflows/sync-beta.yml`: the env of the `Sync beta to main` step (add `SYNC_AUTO_MERGE`) and the job comment.
- `tests/test_package.py` covers:
  - the `_sync_beta` helper (fake `gh`, `open_pr`, `pr_json`, and the `reject_beta` pre-receive hook)
  - the `test_sync_beta_*` tests
  - `test_sync_beta_workflow_runs_after_main_release_runs_only` and `test_sync_beta_script_never_forces_or_merges`
  - `BetaChannelDocsTest`
- Docs (task 3 only): the "keeping `beta` in sync" section of `docs/release.md`, and the Branches bullet in `AGENTS.md`.

## Gotchas

- `test_sync_beta_script_never_forces_or_merges` bans `gh pr merge` and `--auto` today. Task 2.1 rewrites it on purpose; keep the bans on force, `+` refspecs and `git merge`.
- Real `gh pr create` prints a URL, not a number, so the fake must print one too.
- `git merge-tree` exits 1 on a conflict, so call it inside an `if`, or `set -e` ends the script. It needs git 2.38 or later; the runner has 2.56.
- `docs/release.md` already says `conflicts_with` (Homebrew), which is why the docs needle is `conflicting`, not `conflict`.
- Keep the strings that `test_release_docs_make_branch_protection_optional` asserts: `optional`, `never run automatically`, `bypass actors`, `workflow_dispatch`, `does not trigger CI` and `newer than`.
- No `antch57` in workflows or scripts; a test asserts this. Tests make no network calls.
- Do not run `sync_beta.sh` against the real remote. Do not touch other `openspec/changes/*` folders or any settings file.
- macOS ships BSD sed, so `sed -i` fails; edit with Python or the edit tool.
