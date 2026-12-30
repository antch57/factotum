# Brief: move-beta-formula-to-tap

Base: branch from `beta` (origin/beta b7eb1ef). PR into `beta`, squash merged. Branch name, for example: `build/move-beta-formula-to-tap`.

## Test

- Full suite: `python3 -m unittest discover -s tests`. Also run `python3 scripts/package.py --check`.
- One file: `python3 -m unittest tests.test_package`. One test: `python3 -m unittest tests.test_package.PackageTest.<name>`.
- Baseline on origin/beta, from a git checkout: 237 tests OK (124 in `tests/test_package.py`). `package.py --check` prints "Factotum version 0.1.0: metadata is consistent".

## House style

- Conventional Commits, `type(scope): subject` in the imperative. Precedent scopes: `build(homebrew)`, `ci(homebrew)`, `docs(release)`. No `!`. A co-author trailer is optional; the user said not to bother.
- One commit per task group. Docs go last, in their own `docs(...)` commit. Never amend.
- Python: 4-space indent, stdlib `unittest`. Tests read files from `ROOT` and assert on needles, one behavior per test.
- Workflow YAML: 2-space indent. Shell inside `run: |` blocks.
- Docs prose is lowercase (acronyms and code keep their case). Run `python3 scripts/lowercase_docs.py`, then check with `--check`. There is no other linter or formatter in this repo.

## Key files

- `factotum-beta.rb`: the beta seed, to delete.
- `factotum.rb`: the stable seed. It stays, gets the caveats line, and becomes the fixture for the formula tests.
- `.github/workflows/release.yml`: job `homebrew`, step "Seed missing formulas".
- `scripts/package.py`: `ARCHIVE_EXCLUDED_FILES`.
- `scripts/update_homebrew_formula.py`: `formula_targets`, `formula_version`, `update_formula_text`. Do not change it.
- `tests/test_package.py`, class `PackageTest`. The formula tests start at `test_homebrew_formula_is_a_valid_release_scaffold`. The workflow tests are `test_release_workflow_taps_homebrew_with_bounded_backoff` and `test_homebrew_job_routes_formulas_by_channel`.
- `docs/release.md` ("homebrew formulas" section) and `docs/development.md` (the "how it is organized" table).

## Gotchas

- Leave `tests/test_core.py::test_cellar_path_maps_to_opt` alone. It checks the `factotum-beta` Cellar path, which is still a real formula name.
- `BetaChannelDocsTest` and the docs-site tests need `factotum-beta` and `brew install antch57/tap/factotum-beta` to stay in `docs/release.md`, `docs/install.md`, `docs/index.md` and `README.md`.
- `test_release_workflow_taps_homebrew_with_bounded_backoff` asserts that `workflow.count("    permissions:\n") == 3`. Do not add a `permissions:` block.
- `test_a_real_owner_name_is_not_hard_coded`: never write `antch57` into `factotum.rb`, `release.yml` or `scripts/update_homebrew_formula.py`.
- An exported tree (not a git checkout) errors in 2 tests. Use a real checkout.
- macOS sed has no `sed -i`. Edit files with the Edit tool or Python.
- Do not touch the tap repo `antch57/homebrew-tap`. The tap PRs in tasks.md, Workflow follow-up, are for the lead and need the user's yes.
- `openspec new change` leaves a stray `openspec/config.yaml`. Delete it.
