# Proposal

## Why

The tap `antch57/homebrew-tap` holds one version per formula at its root: `factotum.rb` (latest stable), `factotum-beta.rb` (latest beta) and the `fct` alias. Every release overwrites the previous one, so a user cannot install a specific version (`brew install antch57/tap/factotum@0.1.0`), cannot go back to a known-good release, and any version whose tap update failed, was cancelled in the concurrency queue or was closed as superseded is never installable at all. The user wants every stable and beta release installable with brew, with no version skipped, the formulae kept together in one folder of the tap, and `fct` on beta too.

## What Changes

- **Formula folder.** All tap formulae move into `Formula/` (`Formula/factotum.rb`, `Formula/factotum-beta.rb`, `Formula/factotum@<version>.rb`). Homebrew reads `Formula/` and, once it exists, ignores root `.rb` files, so both channel formulae move in the same tap pull request that adds the first versioned files. The `homebrew` job does the move itself on its first run (`git mv`, aliases repointed); formula names do not change, so `brew upgrade factotum` and `brew upgrade factotum-beta` keep working after `brew update`.
- **Versioned formulae.** Every published release (stable and beta) gets `Formula/factotum@<version>.rb` (for example `factotum@0.2.0.rb`, `factotum@0.2.0-beta.6.rb`), class `FactotumAT020`, `FactotumAT020Beta6`. It is generated from the channel formula (`factotum.rb` for stable, `factotum-beta.rb` for beta) with its own `url`, `sha256` and class, and `keg_only :versioned_formula` in place of `conflicts_with`, so it installs beside `factotum` or `factotum-beta` without linking over them.
- **Written once.** A versioned formula is never rewritten: a run only adds versioned files the tap's `main` lacks.
- **Backfill.** Each tap run also adds the versioned formula of every other published release missing from the tap, using the SHA-256 digest GitHub records for that release's archive. The first run adds all 23 existing releases; later runs repair any gap left by a failed, cancelled or superseded run. A release with no recorded digest is skipped with a warning.
- **`fct` on beta.** Both channel formulae already install the `fct` command, so a beta install already puts `fct` on the `PATH`. The tap adds a second alias, `Aliases/fct-beta` → `Formula/factotum-beta.rb`, so `brew install antch57/tap/fct-beta` installs the beta. `Aliases/fct` stays on stable: one alias name can point at one formula only. Versioned formulae carry `fct` inside their keg, unlinked like `factotum`.
- **Checks stay whole.** The tap pull request checks from tap-auto-merge cover the move and the new files: the file allow-list includes them, each versioned file must equal byte for byte what the script generates from `main`'s channel formula, it must not already exist on `main`, and a formula that is only moved must equal `main`'s copy byte for byte.
- An older release still adds its versioned formula even when the downgrade guard leaves the channel formulae alone. Closing superseded `factotum/v*` pull requests is unchanged: backfill already re-adds a closed pull request's version.
- **The `@` concern.** The earlier failure was `factotum@beta` (repo #4, tap #20 and #23): Homebrew turns `@` into `AT` only before a digit, so `factotum@beta` asked for the invalid class `Factotum@beta` and never loaded. Versioned names always have a digit after `@` (`factotum@0.2.0` → `FactotumAT020`), the form Homebrew documents for versioned formulae. The research group is confirming with a real install; design.md names the fallback.
- Docs: `docs/install.md`, `docs/release.md`, `README.md` and the `CLAUDE.md` releases bullet.

This change **depends on `tap-auto-merge` being merged into `beta` first**. That has happened (`b684cd7`, #66, archived in `48298c2`, #67), so the dependency is met. Its branch starts from `origin/beta` at `48298c2` or later.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-channels`: tap formulae live in `Formula/` and the job moves them there once; the tap holds a versioned formula per published release, added (own release plus backfill), verified and never rewritten; a `fct-beta` alias joins `fct`; the routing, file-check, empty-selection, tap-owns-every-formula and class-name rules change accordingly; docs describe installing a specific version.

## Impact

- `.github/workflows/release.yml`: `homebrew` job gains "Move the formulas into Formula/" and "Select versioned formulas to add" (`id: versioned`), drops "Add the fct alias when missing" (the move step sets both aliases), reads and writes `Formula/` paths, writes, stages and verifies versioned files, and widens later step conditions. The pull request step stages `Formula` and `Aliases` on top of `origin/main` and, on a rerun, moves onto the existing tap branch with `git reset --soft` instead of `git switch --track`, so moved and new files never collide with a reused branch.
- `scripts/update_homebrew_formula.py`: versioned name, class and text generation, missing-version selection, `--versioned` write and verify modes.
- `tests/test_package.py`: unit and workflow-shape tests; some tap-auto-merge asserts change on purpose (`../factotum.rb`, `homebrew-tap/factotum.rb`, the alias step, the merge `if:`, the `git add` line).
- `docs/install.md`, `docs/release.md`, `README.md`, `CLAUDE.md`. The tap `README.md` needs a one-line edit for `fct-beta` and specific versions, outside this repo; the user does it, or a later change.
- The tap's first run after merge moves 2 files, adds 1 alias and about 23 versioned files, then one versioned file per release. No tap settings, tokens or permissions change.
