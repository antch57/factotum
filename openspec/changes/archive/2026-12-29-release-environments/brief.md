# Build brief: release-environments

Record each published release as a deployment to a `beta` or `stable` GitHub Environment, linked to its Release. Workflow job, tests and docs only; no GitHub settings, pushes or API calls from the build.

## Test

- Full suite (CI command): `python3 -m unittest discover -s tests -p 'test_*.py'`. One file: `python3 -m unittest tests.test_package`. One test: `python3 -m unittest tests.test_package -k environment`.
- Baseline on `origin/beta` 70896fa: 164 tests, all OK (verified). Expect 166 after task 1, 167 after task 2.
- Also from CI: `python3 scripts/package.py --check`.

## House style

- Branch `ci/release-environments` from `origin/beta`. One commit per task group with the subjects in tasks.md, types `ci` and `docs` only, so merging releases nothing; the last commit is `docs(release): ...`. End each commit with the harness's `Co-Authored-By:` trailer (as on e7c57d2). Never amend. Never stage `openspec/`. PR targets `beta`, squash merge.
- Python 3 standard library only (no `yaml`), four-space indent, `unittest`. Workflow checks are text assertions on the YAML read with `(ROOT / ".github" / "workflows" / "release.yml").read_text()`, as in `PackageTest`.
- YAML: two-space indent; jobs are separated by one blank line and carry a short `#` comment on why they run.
- No linter or formatter is configured; CI (`ci.yml` job `validate`) runs the commands above.

## Key files

- `.github/workflows/release.yml`: jobs `test`, `release` (`outputs.tag` from `scripts/new_release_tag.sh`), `homebrew`; append the new `deployment` job at the end.
- `.github/workflows/sync-beta.yml`: read only; must stay without `environment:`.
- `tests/test_package.py`: `PackageTest` (workflow tests near `test_release_workflow_uses_new_release_tag_script_and_serializes_runs`), `BetaChannelDocsTest.doc` (docs tests).
- `docs/release.md`: new `## Environments` section between "Keeping `beta` in sync" and "Branch protection (optional)".

## Gotchas

- Keep green: three `    permissions:\n` blocks in `release.yml` (`test_release_workflow_taps_homebrew_with_bounded_backoff`), so the new job has no `permissions:`; no `antch57` in `release.yml` or the docs (`test_a_real_owner_name_is_not_hard_coded`, `test_docs_do_not_name_the_real_owner`); the `release` job slice in `test_release_workflow_derives_beta_config_before_semantic_release` (append the new job after `homebrew`, not between).
- Run tests from a git checkout: outside one, two tests error on the first run.
- `test_build_contains_installable_source_files` writes `dist/test-package`; never commit `dist/`.
- Do not create environments, call `gh api`, or touch `openspec/changes/` of other changes; the lead creates the environments after the build (tasks.md, Workflow follow-up).
- Another change, `fix-beta-formula-name`, is being designed in parallel and may touch `release.yml` or `docs/release.md`; rebase on `origin/beta` before the PR.
