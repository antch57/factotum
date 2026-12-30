## 1. The `use` subcommand (`feat(cli): add factotum use to switch installed versions`)

This is a `feat` commit, so it cuts a release (a beta prerelease from `beta`). Branch: `feat/version-switch` from `beta`.

- [x] 1.1 Write failing tests in `tests/test_core.py`, as a new `class UseTests(CoreTestCase)` placed after `LaunchTests`. Verify they fail for the right reason: `use` falls through to a client launch or to the usage error.
  - Give the class its own `brew_stub()`, modelled on `LaunchTests.stub`. It writes a `/bin/sh` script named `brew` into `self.home / "stubbin"`, which goes first on `PATH`:
    - it logs `"$@"`, one call per line
    - it answers `--prefix` with `<home>/prefix`
    - it answers `list --formula` by printing a `list.txt` written by the test. The list includes noise such as `openspec` and a tap-qualified name.
    - it exits 1 for `install`, `link` or `unlink` when a matching flag file exists; otherwise it exits 0
  - The test makes `<home>/prefix/bin/factotum` a symlink into `<home>/prefix/Cellar/<formula>/<v>/bin/factotum`, or no symlink when nothing is linked.
  - Run through `bin/factotum` with `env={"HOME": str(self.home), "PATH": "<stubbin>:/usr/bin:/bin"}`, like `LaunchTests.run_launcher`.
  - The tests:
    - `test_use_lists_installed_and_marks_linked`: `use` exits 0, prints `* factotum-beta` and `  factotum@0.2.0-beta.7`, leaves out `openspec`, and logs only `--prefix` and `list --formula`
    - `test_use_refuses_bad_targets_before_brew`, with a subTest per case:
      - `0.2.0;rm -rf ~`, `v1.0.0`, `1.0.0-rc.1`, `01.0.0` and two arguments each exit 2 with an empty log
      - with no `brew` on `PATH` (`PATH=/usr/bin:/bin`), `use beta` exits 1 and stderr names Homebrew
    - `test_use_installs_a_missing_version_then_links`:
      - the log is `install antch57/tap/factotum@0.2.0-beta.7`, `unlink factotum-beta`, `link --force factotum@0.2.0-beta.7`, in that order (after the read-only calls)
      - stdout has the go-back line `brew unlink factotum@0.2.0-beta.7 && brew link factotum-beta`
      - subTest: with the install failing, the exit is 1 and there is no `unlink` or `link` line
    - `test_use_beta_goes_back_from_a_pinned_version`: with `factotum@0.2.0-beta.7` linked and `factotum-beta` installed, the log is `unlink factotum@0.2.0-beta.7`, then `link factotum-beta`, and the exit is 0
    - `test_use_link_failure_relinks_previous`: with the link failing, the last line logged is `link factotum-beta` and the exit is 1
    - `test_use_already_linked_is_a_noop`: the exit is 0 and no `install`, `unlink` or `link` line is logged
    - `test_use_is_a_reserved_client_name`: `client --new use` exits non-zero and `~/.factotum/clients/use` does not exist
- [x] 1.2 In `factotum.py`, add a `SEMVER` constant copied from `scripts/release_version.py`, a `TAP = "antch57/tap"` constant, and `use_command(args)` after `setup_command`. Small helpers are allowed, for example the installed list, the linked formula and one brew call. Follow design.md "Decisions":
  - `shutil.which("brew")`
  - argv lists only
  - print each command before it runs
  - print the go-back line before unlinking
  - rollback with `--force` for a versioned previous formula
  - exit codes 0, 1 and 2
  - Verify: `python3 -m unittest tests.test_core.UseTests` passes.
- [x] 1.3 Add `"use"` to `RESERVED`, route `args[0] == "use"` with at most one more argument in `main` next to the `setup` branch, add a `use` line to the module docstring's usage block, and name `use` in `main`'s final usage message. Verify: `UseTests` and `python3 -m unittest tests.test_core` pass.
- [x] 1.4 Run `make check`, then commit as `feat(cli): add factotum use to switch installed versions`. Verify: `make check` passes, and the test count is the baseline 310 plus 7.

## 2. Docs (`docs(install): explain keg-only versions and factotum use`)

This is a `docs` commit, so it releases nothing. It is the last commit of the change.

- [x] 2.1 Extend `VersionedFormulaDocsTest.test_docs_describe_versioned_formulae` in `tests/test_package.py`:
  - add `factotum use` and `factotum use beta` to the `docs/install.md` needles
  - add `factotum use` to the `README.md` needles
  - add a `("docs", "reference", "commands.md")` entry with `factotum use`
  - keep the existing `factotum@beta` ban, so no doc may contain that string
  - Verify: `python3 -m unittest tests.test_package.VersionedFormulaDocsTest` fails on the missing needles.
- [x] 2.2 Update the docs:
  - `docs/install.md`, "a specific version":
    - what keg-only means: installed but never linked, so `factotum` and `fct` stay on the channel formula, and homebrew will not link it automatically now or later
    - `factotum use <version>`, `factotum use`, and `factotum use stable` / `factotum use beta` as the way back
    - versions released before `use` existed have no `use`, so switch back from them with the printed `brew unlink` and `brew link` commands
    - a source-clone `~/bin/factotum` earlier on `PATH` still wins
    - keep the manual commands as the fallback
    - also mention `factotum use` in the mode table row and in "beta channel"
  - `docs/reference/commands.md`:
    - a row in "at a glance"
    - a `use` section: targets, what each runs, exit codes, and a note that a client folder named `use` can no longer be launched as `factotum use`
  - `README.md`: the tap paragraph names `factotum use <version>`
  - Verify: `VersionedFormulaDocsTest` passes.
- [x] 2.3 Run `python3 scripts/lowercase_docs.py`, then `python3 scripts/lowercase_docs.py --check` and `make check`, then commit as `docs(install): explain keg-only versions and factotum use`. Verify: all three pass.

## 3. Verify

- [x] 3.1 Check the branch:
  - `python3 -m unittest discover -s tests` passes in a git checkout (310 plus 7)
  - `python3 scripts/package.py --check` passes
  - `openspec validate version-switch --strict` passes
  - `git log beta..HEAD --format=%s` shows exactly the two commit titles above

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens, and fix the Critical and Important findings.
- The user disabled the release workflow while git history is fixed. Merging the `feat` commit into `beta` cuts a prerelease only once that workflow is back on. Confirm its state with the user before merging.
- Push `feat/version-switch` and open the pull request into `beta`, titled `feat(cli): add factotum use to switch installed versions`, only after the user's yes.
- After the first release that has `use`, try one real switch and the way back: `factotum use 0.2.0-beta.7`, then `brew unlink factotum@0.2.0-beta.7 && brew link factotum-beta`. Version 0.2.0-beta.7 has no `use`, so it goes back with the printed brew commands.
- After merge, with every task ticked, archive on `chore/archive-version-switch` as one `chore(openspec): archive version-switch` commit.
