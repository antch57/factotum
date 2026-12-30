# Brief: upgrade-command

**Test**
- Full suite: `make check` (package check, `python3 -m unittest discover -s tests -p 'test_*.py'`, `bash -n` on the shell scripts, JSON parse, `python3 scripts/lowercase_docs.py --check`).
- One file or class: `python3 -m unittest tests.test_core.UseTests` (or `make test T=tests.test_core`).
- Baseline at origin/beta `91ba51d`, in a git checkout: 321 tests, OK. On an exported tree (no `.git`) `test_build_contains_installable_source_files` errors and `test_dev_tap_builds_the_tap_and_installs_it` fails; take counts from a git checkout.
- Targets: 325 after task 1, 326 after tasks 2 and 3.

**House style**
- Branch `feat/upgrade-command` from `beta`, PR into `beta`, squash merge. Conventional Commits `type(scope): description`, imperative; keep the harness's `Co-Authored-By` trailer; never amend.
- No formatter or linter beyond `make check`. Python: 4-space indent, stdlib only, short docstrings on every function, lines kept near 120. Brew always as an argv list via `brew_run` / `brew_read`, never a shell.
- Docs prose lowercase (acronyms and code keep case): run `python3 scripts/lowercase_docs.py`, check with `--check`.
- Tests: one per behavior, subTests for variants, run through `bin/factotum` with `HOME` and `PATH` set, as in `UseTests`.

**Key files**
- `factotum.py` `use_command`: source of the installed-formula read to share; `brew_read`, `brew_run`: the brew helpers.
- `factotum.py` `main`: dispatch next to `use`, final usage message; module docstring: usage block.
- `factotum.py` `RESERVED`, `OUTWARD_VERBS` (and `KNOWN_PROGRAMS`, built from its keys), `call_reason`.
- `tests/test_core.py` `UseTests` (`brew_stub`, `run_use`, `calls`), `OutwardGuardTests` (`decide`).
- `tests/test_package.py` `VersionedFormulaDocsTest.test_docs_describe_versioned_formulae`: doc needles.
- Docs: `README.md`, `docs/install.md`, `docs/reference/commands.md`, `docs/concepts/outward-guard.md`, `docs/development.md`.

**Gotchas**
- `brew_stub` always lists `antch57/tap/factotum-beta`, so `factotum-beta` reads as installed unless the stub gets a way to drop that line (task 1.1).
- The stub fails only the exact call string in `fail` and exits 0 otherwise; it cannot show "already up to date", so tests check calls only.
- `upgrade` must be dispatched in `main` before the client-launch branch (`args[0] not in RESERVED`).
- `upgrade` never touches the other channel, `factotum@<version>`, or links; switching stays with `factotum use`.
- Use bare formula names in `brew upgrade` so the dev tap (`factotum-dev/tap`) works; install hints still say `antch57/tap/...`.
- Never run real `brew upgrade`/`install` in tests or by hand: the outward guard blocks it for agents, and the stub is the only brew tests may touch.
- macOS BSD sed: `sed -i` fails; edit with the edit tool or Python.
- Never name the user's Factotum settings file in tool text.
- Do not stage or commit `openspec/`.
