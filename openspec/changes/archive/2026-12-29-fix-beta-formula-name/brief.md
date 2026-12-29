# Brief: fix-beta-formula-name

**Test**
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'` (as in `.github/workflows/ci.yml`). Baseline on `origin/beta` 70896fa (`v0.1.0-beta.1`): **164 tests, OK** (~11 s).
- One file: `python3 -m unittest tests.test_package` (91 tests, OK). One class: `python3 -m unittest tests.test_package.BetaChannelDocsTest`.
- CI also runs `python3 scripts/package.py --check` (passes today: "Factotum version 0.0.1: metadata is consistent") and `bash -n` on the shell scripts (none touched here).

**House style**
- Branch `fix/beta-formula-name` from `origin/beta` (not `main`: `CONTRIBUTING.md` says feature work branches from and PRs into `beta`, squash-merged).
- Commit 1: `fix(homebrew): rename the beta formula to factotum-beta`. Commit 2: `docs(release): install the beta as factotum-beta`. Each ends with the harness's `Co-Authored-By:` trailer. No `!`, never amend, tests first in each.
- `unittest`, 4-space indent, `test_<plain words>` names, `ROOT / ...` paths, `assertIn`/`assertRegex` on file text. No formatter or linter config exists; match the surrounding code.
- Ruby seeds: 2-space indent; change only the named line.

**Key files**
- `factotum@beta.rb` -> `factotum-beta.rb`: the beta seed; class `FactotumATBeta` -> `FactotumBeta`.
- `factotum.rb`: the stable seed; its `conflicts_with "factotum@beta"` line.
- `scripts/update_homebrew_formula.py` `formula_targets`: three `"factotum@beta.rb"` literals.
- `scripts/package.py` `ARCHIVE_EXCLUDED_FILES`: the seeds kept out of the archives.
- `.github/workflows/release.yml` job `homebrew`, step "Select formulas to update": the `--beta-formula homebrew-tap/...` path. The seed, update and PR steps loop over `$TARGETS`; leave them alone.
- `tests/test_package.py`: the formula and workflow tests listed in task 1.1; `BetaChannelDocsTest` for task 2.1.
- `README.md`, `docs/install.md`, `docs/release.md` ("Homebrew formulas"): the docs naming the formula.

**Gotchas**
- Use `git mv`: `scripts/package.py` `tracked_files` reads `git ls-files`, so an unstaged new seed is invisible to the package tests.
- Homebrew's class rule (`Formulary.class_s`): capitalize; drop `-`/`_`/`.`/space and upper-case the next char; `+` -> `x`; `@` -> `AT` only before a digit. Copy it exactly in the test helper.
- Tests must not touch your real `~/.factotum` or `~/.claude` (point `HOME` at a temp folder, as existing tests do).
- Do not touch `VERSION` (0.0.1 on `beta` despite the `v0.1.0-beta.1` tag), `.claude-plugin/*.json` or `CHANGELOG.md`; semantic-release owns them.
- Do not run `brew` or anything against GitHub or `antch57/homebrew-tap`; the tap fix is the lead's (tasks.md, Workflow follow-up).
- Build order: this rename builds and merges into `beta` first; the parallel `release-environments` change (also edits `release.yml`) rebases onto it afterwards. `origin/fix/tap-job-new-release-only` also touches `release.yml` and `tests/test_package.py`: rebase on `origin/beta` before the PR.
- Never stage `openspec/`. Do not touch other folders under `openspec/changes/`.
