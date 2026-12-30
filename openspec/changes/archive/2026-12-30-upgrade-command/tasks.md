# Tasks

Branch: `feat/upgrade-command` from current `beta`; the pull request targets `beta` (squash merge). Three
commits, in this order. Read `brief.md` first.

## 1. `upgrade` (`feat(cli): add factotum upgrade for the channel formulae`)

- [x] 1.1 Write failing tests in `tests/test_core.py` `UseTests`. Generalise `run_use(*args, path=None)` into `run_cmd(verb, *args, path=None)` (keep `run_use` as a thin wrapper so the existing tests are untouched). `brew_stub` always appends the line `antch57/tap/factotum-beta` to `list.txt`, which reads as `factotum-beta` installed; give it a keyword (for example `tapped="antch57/tap/factotum-beta"`, empty string for none) and pass none in every test where `factotum-beta` must be missing. Existing tests keep the default. Tests, one per behavior:
  - `test_upgrade_upgrades_only_stable`: installed `factotum`, `factotum-beta`, `factotum@0.2.0`; `upgrade` exits 0; the only non-read call is `upgrade factotum`; no call contains `factotum-beta` or `factotum@0.2.0`.
  - `test_upgrade_beta_flag_upgrades_only_beta`: same stub, `upgrade --beta`; the only non-read call is `upgrade factotum-beta`.
  - `test_upgrade_failures`, subTests: plain `upgrade` with only `factotum-beta` installed exits 1, stderr has `brew install antch57/tap/factotum`, no non-read call; `--beta` with only `factotum` installed (no tapped line) exits 1, stderr has `brew install antch57/tap/factotum-beta`, no non-read call; `--beta` with `fail="upgrade factotum-beta"` exits 1 and stderr names `factotum-beta`; `--stable`, `foo`, `--beta --beta` each exit 2 with an empty log; no `brew` on `PATH` (`path="/usr/bin:/bin"`) exits 1 naming Homebrew.
  - `test_upgrade_is_a_reserved_client_name`: `client --new upgrade` exits non-zero and creates no folder (copy `test_use_is_a_reserved_client_name`).
  - Verify: `python3 -m unittest tests.test_core.UseTests` fails on the new tests because `upgrade` falls through to the usage error or a launch.
- [x] 1.2 In `factotum.py`: extract the installed-formula read from `use_command` into a helper (`installed_formulae()` or similar, returning the installed channel and versioned names, or None when the read fails) and call it from `use_command`; add `upgrade_command(args)` after `use_command` (argument check first, then the `brew` check, argv lists only, bare name `factotum` or `factotum-beta`, no link changes); add `"upgrade"` to `RESERVED`; dispatch `args[0] == "upgrade"` in `main` next to `use`; add an `upgrade [--beta]` line to the module docstring usage block and `upgrade` to `main`'s final usage message. Verify: `python3 -m unittest tests.test_core.UseTests` passes, including the 7 existing `use` tests.
- [x] 1.3 Run `make check`, then commit as `feat(cli): add factotum upgrade for the channel formulae`. Verify: `make check` passes, 321 + 4 = 325 tests.

## 2. Guard (`feat(guard): ask before factotum upgrade`)

- [x] 2.1 Write a failing test in `tests/test_core.py` `OutwardGuardTests`, `test_factotum_upgrade_needs_a_yes`: with `self.decide("Bash", {"command": ...})`, `fct upgrade --beta` is `deny` for a sub-agent, `factotum upgrade` is `ask` for the lead (`sub=False`), `sudo fct upgrade` is `deny`; `fct --version` gives `None`. Verify: it fails because the calls pass today.
- [x] 2.2 Add `"factotum"` and `"fct"` entries with `{"upgrade"}` to `OUTWARD_VERBS` in `factotum.py`. Verify: `python3 -m unittest tests.test_core.OutwardGuardTests` passes.
- [x] 2.3 Run `make check`, then commit as `feat(guard): ask before factotum upgrade`. Verify: `make check` passes, 326 tests.

## 3. Docs (`docs(install): document factotum upgrade`)

The last commit of the change. Every doc found by `git grep -n -i "factotum use\|brew upgrade\|factotum-beta\|fct-beta" -- '*.md'` was checked; the ones below change. `docs/index.md`, `docs/release.md`, `AGENTS.md` and `CHANGELOG.md` mention the beta formula but no upgrade steps, so they stay as they are. No page is added, so `zensical.toml` nav and its nav test in `tests/test_package.py` do not change. The launcher's usage text in `factotum.py` changed in task 1.2.

- [x] 3.1 Extend `VersionedFormulaDocsTest.test_docs_describe_versioned_formulae` in `tests/test_package.py`: add `factotum upgrade` and `factotum upgrade --beta` to the `docs/install.md`, `README.md` and `docs/reference/commands.md` needles, and add a `("docs", "concepts", "outward-guard.md")` entry with `fct upgrade`. Keep the existing needles (install.md keeps `brew upgrade antch57/tap/factotum-beta`) and the `factotum@beta` ban. Verify: `python3 -m unittest tests.test_package.VersionedFormulaDocsTest` fails on the new needles.
- [x] 3.2 Update the docs:
  - `docs/install.md`: the mode table (homebrew and homebrew beta rows mention `factotum upgrade` / `factotum upgrade --beta`); the "homebrew" and "beta channel" code blocks show `factotum upgrade` / `factotum upgrade --beta`, with the `brew upgrade antch57/tap/...` lines kept as the fallback for older versions; "a specific version" says pinned `factotum@<version>` formulae are never upgraded; the "update" table gets the new commands, keeps the brew lines, and notes `brew update` first when `HOMEBREW_NO_AUTO_UPDATE` is set.
  - `docs/reference/commands.md`: an "at a glance" row for `factotum upgrade [--beta]`; a new `## upgrade` section after `## use` with what it runs, how the channel is picked (stable by default, `--beta` for beta, never the other channel, pinned versions or links), failure handling, exit codes (0, 1, 2), the reserved-name note, that switching stays with `factotum use`, and that agents need the user's yes.
  - `README.md`: the tap paragraph names `factotum upgrade` and `factotum upgrade --beta`.
  - `docs/concepts/outward-guard.md`: the "installs and migrations" row adds `fct upgrade`.
  - `docs/development.md`, "local tap": `factotum upgrade` and `factotum upgrade --beta` work against the dev tap (bare formula names).
  - Verify: `python3 -m unittest tests.test_package.VersionedFormulaDocsTest` passes.
- [x] 3.3 Run `python3 scripts/lowercase_docs.py`, then `python3 scripts/lowercase_docs.py --check` and `make check`, then commit as `docs(install): document factotum upgrade`. Verify: all pass, 326 tests.

## 4. Verify

- [x] 4.1 Check the branch: `make check` passes in a git checkout; `openspec validate upgrade-command --strict` passes; `git log beta..HEAD --format=%s` shows exactly the three commit titles above, each ending with the harness's co-author trailer. (Verified before PR #82: make check green at 326 tests, openspec validate clean, both reviews clear; the branch-log check cannot be reproduced after the squash merge.)

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens, and fix the Critical and Important findings.
- Push `feat/upgrade-command` and open the pull request into `beta`, titled `feat(cli): add factotum upgrade`, only after the user's yes.
- After the beta prerelease ships, try it for real (the user, in a terminal): `fct upgrade --beta`, then `fct upgrade`; and with `make dev-tap`, `factotum upgrade --beta` against `factotum-dev/tap`.
- After merge, with every task ticked, archive on `chore/archive-upgrade-command` as one `chore(openspec): archive upgrade-command` commit.
