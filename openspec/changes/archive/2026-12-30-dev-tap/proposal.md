# Proposal

## Why

The Homebrew path (tap layout, channel and versioned formulae, and the `factotum use` switch from the
in-flight `version-switch` change) can only be tried today by publishing a release. `docs/development.md`
already promises a scratch tap (`make dev-tap`) that does not exist yet. A local tap built from the
working tree lets a contributor install, switch and remove factotum through real `brew` before anything
ships.

## What Changes

- New `scripts/dev/tap` (Python, stdlib) and two `make` targets:
  - `make dev-tap`: builds a throwaway tap from the working tree inside the dev sandbox folder
    (`SANDBOX`, default `${TMPDIR:-/tmp}/factotum-dev`), taps it as `factotum-dev/tap`, and installs
    its formulae with the real `brew`. It then prints the commands to try (`factotum use`, ...).
  - `make dev-tap-clean`: uninstalls only what the dev tap installed, untaps it, and deletes the
    tap folder.
- The tap has the same layout as the real one: `Formula/factotum.rb`, `Formula/factotum-beta.rb`, one
  keg-only `Formula/factotum@<version>.rb` per dev version, `Aliases/fct` and `Aliases/fct-beta`.
  The formula text comes from the repo's own `scripts/update_homebrew_formula.py` functions. Only the
  archive url is pointed at a local `file://` copy of the archive built by `scripts/package.py`.
- Two fixed dev versions, `0.0.1` (stable) and `0.0.2-beta.1` (beta), so every `factotum use` target
  is already installed from the dev tap and nothing reaches `antch57/tap` or the network.
- Safety: the sandbox's folder guard applies (never the home folder, `~/.factotum` or `~/.claude`).
  Nothing is pushed or published. `make dev-tap` refuses, changing nothing, while a factotum formula
  from another tap is installed.
- Two base formula templates committed under `scripts/dev/formula/`, mirroring the tap's channel
  formulae.
- Docs: `docs/development.md` replaces its "planned" sentence with the targets and a short section.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `dev-environment`: bare `make` lists the two new targets, and new requirements cover the local tap
  (layout, local archive, install, refusal, teardown, folder safety) and its docs.

## Impact

- New: `scripts/dev/tap`, `scripts/dev/formula/factotum.rb`, `scripts/dev/formula/factotum-beta.rb`.
- Changed: `Makefile`, `tests/test_dev.py` (three tests with a stub `brew`, plus one-line edits to
  `MakefileTest`), `docs/development.md`.
- Not touched: `factotum.py`, `tests/test_core.py`, `tests/test_package.py`, `docs/install.md`,
  `docs/reference/commands.md`, `README.md`, `.github/workflows/release.yml`,
  `scripts/update_homebrew_formula.py` (imported, not edited) and `.github/workflows/ci.yml` (the new
  script is Python, so the `bash -n` line and its drift test stay as they are).
- `make dev-tap` calls the user's real `brew`: it adds and removes the `factotum-dev/tap` tap and
  `factotum*` kegs in the Homebrew prefix. It may install the formula dependencies (`gh`, `git`,
  `python`) from homebrew-core if they are missing. `factotum use` needs `version-switch` merged first.
  Without it, the tap still covers install, link and teardown.
