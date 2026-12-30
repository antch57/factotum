# Design

## Context

See proposal.md for the why. What the code does today (origin/beta 9506f7e):

- Everything Factotum writes sits under `HOME`: `home_dir()` in `factotum.py` is `Path.home() / ".factotum"`, and the plugin paths read `Path.home() / ".claude"`. Setting `HOME` alone sandboxes a run; the tests already do this.
- `launch()` runs the harness check `check_claude_version()` (which runs `claude --version` and needs `MIN_CLAUDE = (2, 1, 295)` or more), builds the argv in `claude_launch()` (writing the launch settings file under the client's `state/`), finds `claude` with `shutil.which`, `chdir`s to the workspace and `os.execv`s. So a `claude` first on `PATH` that answers `--version` and prints its arguments is a full launch preview. Prototyped in a scratch clone: `HOME=<tmp>`, a stub `claude`, `factotum client --new demo </dev/null`, then `factotum demo` printed `--model=sonnet --autocompact 150k --agents ... --settings <tmp>/home/.factotum/clients/demo/... --plugin-dir .../look --append-system-prompt ...` and exited 0.
- `ask()` returns the default on EOF, so `client --new demo </dev/null` creates `demo` with every default (workspace `~/factotum/demo`, inside the sandbox home).
- `bin/factotum` follows symlinks with a `readlink` loop and `cd -P`, so a symlink to it anywhere runs this checkout.
- CI (`.github/workflows/ci.yml`) runs package check, unit tests, `bash -n` on a fixed list and a JSON walk. `test_old_release_flow_is_gone` asserts the exact `bash -n` line.
- macOS ships GNU make 3.81 at `/usr/bin/make`. No `act` or `shellcheck` is installed.

## Goals / Non-Goals

**Goals:**

- `make` is the single front door for local work (user's direction: "makefile driven"): every local task is a target, and the scripts are thin implementations it calls.
- One local command equals CI, and stays equal (a test fails when they drift).
- Try the launcher from the checkout with zero risk to the real `~/.factotum` and `~/.claude`, and without starting a real session.

**Non-Goals:**

- No change to `factotum.py` or `bin/factotum`.
- No scratch tap yet: the `versioned-formulae` change moves tap formulae into `Formula/`, so a tap recipe written now would be rewritten. Placeholder: a later change adds `make dev-tap` (backed by a script under `scripts/dev/`) after that one lands. No stub target is added now.
- No `act` or local release dry run: it needs Docker and a new tool, and the release jobs push to GitHub and the tap.
- No linter or formatter is introduced.

## Decisions

**Approaches considered for the launch preview.**

1. *Fake `claude` on `PATH`* (picked): zero product code, exercises the real `launch()` path including the version check and the settings files.
2. *`FACTOTUM_DRY_RUN` in `factotum.py`*: prints argv instead of `execv`. Adds a product branch that ships to users and needs its own tests, and it still needs a fake `claude` for `check_claude_version()` and `shutil.which`. Rejected as redundant (lead's pick); can be added later if a non-sandbox preview is wanted.
3. *`factotum config <client>` only*: already exists and has no side effects, but shows settings, not the launch argv. Kept as is; reachable as `make sandbox CMD="fct config demo"` and mentioned in the docs.

**Make is the front door.** `make` is preinstalled on macOS and ubuntu runners, and `make check` is the usual muscle memory. Targets and variables:

| target | runs |
| --- | --- |
| `help` (default, first in the file) | prints the targets, one line each |
| `check` | the CI commands one by one, then `python3 scripts/lowercase_docs.py --check` |
| `test` | `python3 -m unittest discover -s tests -p 'test_*.py'`, or `python3 -m unittest $(T)` when `T` is set |
| `lowercase` | `python3 scripts/lowercase_docs.py` |
| `docs` | `~/.venvs/zensical/bin/zensical serve -o`, or the venv install hint and exit 1 when it is missing |
| `sandbox` | `scripts/dev/sandbox --dir "$(SANDBOX)" $(CMD)` (a shell when `CMD` is empty) |
| `preview` | `scripts/dev/sandbox --dir "$(SANDBOX)" fct $(CLIENT)`, `CLIENT ?= demo` |
| `sandbox-reset` | `scripts/dev/sandbox --dir "$(SANDBOX)" --reset true` |

`SANDBOX ?= $${TMPDIR:-/tmp}/factotum-dev`, expanded by the recipe's shell, so make's default and the script's default agree. A separate `make fake-claude` target is not added: `make preview` is how a contributor sees the stub, and only the sandbox and the tests call the stub directly.

Recipes are written for GNU make 3.81: no `.ONESHELL`, one-line `python3 -c` for the JSON check, `$$` for shell variables, `.PHONY` for every target. `check` lists each command itself and never calls `$(MAKE)` (a `$(MAKE)` line runs even under `make -n`, and `make test` would recurse into the suite that runs `make -n`).

**CI stays the source of truth; a test guards the drift.** CI keeps its own steps (changing CI to call `make check` would touch the workflow shape and the existing asserts). `tests/test_dev.py` reads every single-line `run:` command from `ci.yml` and asserts each appears in `make -n check`; the multi-line JSON step is matched by `json.loads`. Drift then fails the suite in the PR that causes it.

**Script layout.** Both scripts live under `scripts/dev/`, apart from the release scripts in `scripts/` (lead's pick). `scripts/dev/fake-claude` is Python 3 stdlib (JSON logging, safe argv printing; the repo is stdlib Python), executable, no extension, `#!/usr/bin/env python3`. `scripts/dev/sandbox` is bash (`set -euo pipefail`, like `bin/factotum`), so it joins the CI `bash -n` line. Each also runs on its own, but the docs present them through `make`.

**Sandbox layout.** `scripts/dev/sandbox [--dir DIR] [--reset] [command ...]`, default `DIR=${TMPDIR:-/tmp}/factotum-dev` (outside the checkout, so nothing lands in `git status` or the release archive, and it survives between runs until the OS clears it).

- `DIR/.factotum-sandbox` marker; `DIR/home` is `HOME`; `DIR/home/.zshrc` is a one-line prompt file so zsh does not start its new-user wizard.
- `DIR/bin/factotum` and `DIR/bin/fct`: absolute symlinks to the checkout's `bin/factotum`; `DIR/bin/claude` → `scripts/dev/fake-claude`, always.
- Demo client created once via `factotum client --new demo </dev/null`.
- With a command: `exec env HOME=DIR/home PATH=DIR/bin:$PATH FACTOTUM_DEV_SANDBOX=DIR "$@"`. With none: the same with `${SHELL:-/bin/bash}`.
- Safety: compare physical paths (`cd -P`/`pwd -P`; macOS `/var` is a symlink to `/private/var`). Refuse when DIR is the caller's `HOME`, contains it, or is inside the caller's `~/.factotum` or `~/.claude`; refuse a non-empty DIR without the marker. `--reset` deletes only a marked DIR. No `readlink -f`/`realpath` (not portable to older macOS).

**The sandbox is fake-only (lead's pick).** No `--real-claude`: a real session with the sandbox `HOME` would hit an empty `~/.claude` and a login prompt, and keeping the fake always on means a sandbox command can never start a real session. Trying a real session stays a plain `fct` outside the sandbox.

**Commit types.** Dev tooling is not a user feature, so the code commits use `build(dev)` / `ci(dev)` and release nothing (AGENTS.md: `build` and `ci` release nothing). Branch `build/local-dev-env`; PR title `build(dev): add a make-driven local dev environment`.

**Tests.** New `tests/test_dev.py`, unittest + `subprocess`, temp dirs, one test per behavior, in the style of `run_core` in `tests/test_core.py`. Run `fake-claude` as `[sys.executable, path]`; run `scripts/dev/sandbox` as `["bash", path, "--dir", tmp, ...]` and always pass a command so no test opens a shell. The test `PATH` is the folder of `shutil.which("python3")` plus `/usr/bin:/bin` (setup-python on CI lives outside `/usr/bin`). Never run `make check`, `make test` or a sandbox target for real from a test; Makefile wiring is checked with `make -n <target>` and bare `make` only.

## Risks / Trade-offs

- [The sandbox deletes a folder on `--reset`] → only a folder holding the marker, never `HOME` or a parent of it; covered by two scenarios.
- [`make -n check` recursion or slow tests] → `check` has no `$(MAKE)`; tests only dry-run targets.
- [Fake version hides a real version-gate bug] → `FAKE_CLAUDE_VERSION` lets a dev force an old version and see the refusal (`make sandbox CMD="env FAKE_CLAUDE_VERSION=1.0.0 fct demo"`).
- [`CMD` is passed to the shell unquoted] → intended (it is the contributor's own command line, like any make variable); documented with quoting examples.
- [Dev scripts ship in the release archive (`tracked_files()` packs every tracked file)] → harmless: nothing installs or runs them. Accepted rather than adding an exclude list.
- [CI and Makefile drift] → the drift test.
- [Docs commit must come last but the template wants docs per group] → the house rule (docs last, AGENTS.md) wins; the docs task carries its own checks.

## Migration Plan

Additive. Rollback is reverting the squash commit; nothing persists outside the sandbox folder, which `make sandbox-reset` rebuilds and a user can delete.

## Open Questions

- Whether `make docs` should also build the two-channel preview (the long recipe in `docs/development.md`). Deferred: the single-channel `zensical serve` is enough for this change, and a `docs-channels` target can be added without changing these specs.
