# Proposal

## Why

Working on Factotum today means remembering five separate check commands (CI runs them; nothing local bundles them), and there is no safe way to try `fct <client>` from a checkout: a launch writes into the real `~/.factotum`, runs the brew-installed copy if that comes first on `PATH`, and starts a real Claude Code session. The user wants "a local dev environment for easy deving", driven by `make`: one front door for every local task, including a throwaway place to run the launcher end to end without touching the real home or calling the real `claude`.

## What Changes

- **`Makefile` as the single front door** for local work. `make` alone prints the targets. Targets: `check` (every check CI runs, plus the docs lowercase check), `test` (unit tests; `T=<module>` for one), `lowercase` (fix docs prose), `docs` (local docs preview), `sandbox` (a shell in the sandbox, or `CMD="..."` to run one command there), `preview` (launch preview of a sandbox client, `CLIENT=demo` by default), `sandbox-reset` (wipe and rebuild the sandbox). `SANDBOX=<dir>` picks the sandbox folder. The scripts below are thin implementations the Makefile calls; the docs lead with the `make` targets.
- **`scripts/dev/fake-claude`**: a stand-in `claude` that answers `--version` with a version Factotum accepts, prints the arguments it was launched with and the content of the `--settings` file, optionally logs the full argument list as JSON, and exits 0. With it first on `PATH`, `fct <client>` becomes a full launch preview: every settings file is written and every flag is built, but no session starts.
- **`scripts/dev/sandbox`**: makes (or reuses) a throwaway folder with its own `HOME`, a `bin/` holding `factotum` and `fct` that run this checkout plus the fake `claude`, creates a `demo` client there once, then runs a given command, or a shell, with that `HOME` and `PATH`. It refuses the real home, and `--reset` only deletes a folder it made. The sandbox is fake-only: it never provides the real `claude`.
- **CI** syntax-checks `scripts/dev/sandbox` with the other shell scripts.
- **No product code changes.** `factotum.py` already keeps everything under `HOME` and finds `claude` on `PATH`, so the stub is the launch dry run; a `FACTOTUM_DRY_RUN` switch is not added.
- **Docs**: `docs/development.md` and `CONTRIBUTING.md` lead with the `make` targets.
- **Not in this change**: a scratch Homebrew tap (a later `make dev-tap`) waits for the `versioned-formulae` change, which moves the tap's formulae into `Formula/`; running the GitHub workflows locally with `act`.

## Capabilities

### New Capabilities

- `dev-environment`: the contributor tooling in the checkout: the `make` front door, the one-command check that mirrors CI, the fake `claude` launch preview, and the sandboxed home for trying the launcher.

### Modified Capabilities

None.

## Impact

- New tracked files: `Makefile`, `scripts/dev/sandbox`, `scripts/dev/fake-claude`, `tests/test_dev.py`. They also ship in the release archives, which pack every tracked file (`tracked_files()` in `scripts/package.py`); nothing installs or runs them.
- `.github/workflows/ci.yml`: the `bash -n` line gains `scripts/dev/sandbox`; `tests/test_package.py` `test_old_release_flow_is_gone` asserts that exact line and changes with it.
- `docs/development.md`, `CONTRIBUTING.md`.
- `factotum.py`, `bin/factotum`, the plugin manifests and the release workflow are untouched. No new dependencies: Python 3 stdlib, bash and the system GNU make 3.81.
