# Proposal

## Why

Every release opens a pull request in `antch57/homebrew-tap`, and nothing reaches `brew upgrade` until the maintainer checks its checksum against the release tarball and merges it by hand. Older pull requests that a newer release made stale pile up and get closed by hand (#39-#41). The tap has no checks and no protection, so the workflow can do the same check and merge itself.

## What Changes

- The `homebrew` job of `.github/workflows/release.yml` fails at once, with an error naming `HOMEBREW_TAP_TOKEN`, when that secret is empty (today `actions/checkout` fails with a generic message).
- The download step compares the SHA-256 it computes with the `digest` GitHub records for the release asset. A digest that differs fails the job before the tap is touched. A missing digest only warns, because Homebrew installs check the formula's SHA-256, which the job computes from the tarball itself.
- Tap updates are serialized and ordered: the `homebrew` job joins one `homebrew-tap` concurrency group (no cancelling in progress), and a release never moves a tap formula back to an older version. A target whose tap formula is already newer is dropped with a warning; when no target is left, the job warns and stops before touching the tap.
- A rerun for a version the tap already holds (nothing to commit and no open pull request) passes with a note instead of failing on `gh pr create`.
- A new step verifies the tap pull request and merges it: it waits while GitHub still computes mergeability, checks that the pull request head is the commit the job pushed, that only the target formulas and `Aliases/fct` change, and that each target formula at that commit names exactly the release URL and the computed SHA-256. Then it squash-merges with `--match-head-commit`. Any failed check fails the job and leaves the pull request open.
- A new step closes older open `factotum/v*` tap pull requests that the merged release supersedes, with a `Superseded by #N` comment, and deletes their tap branches (pull requests from forks are skipped). It never fails the job; a failed close is a warning.
- `scripts/update_homebrew_formula.py` gains three tested modes used by those steps (`--verify`, `--check-files` and `--superseded`), and `--targets` gains `--stable-formula` so it can drop a target whose tap formula is newer.
- The job keeps using `HOMEBREW_TAP_TOKEN` (contents and pull requests read/write on the tap); no permission or token is added or widened.
- `docs/release.md` describes the automatic merge, the checks, the cleanup and what to do when a check fails.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-channels`: the tap update now runs one at a time and never downgrades a formula, verifies and merges its own pull request, checks the release asset digest, tolerates a rerun after merge, closes superseded tap pull requests and deletes their branches, and fails clearly without the tap token; the release docs describe this.

## Impact

- `.github/workflows/release.yml` (the `homebrew` job only, including its new job-level `concurrency`).
- `scripts/update_homebrew_formula.py` (new functions and CLI modes; existing modes unchanged).
- `tests/test_package.py` (`PackageTest`: new unit and workflow-shape tests).
- `docs/release.md`.
- External: merges into `antch57/homebrew-tap` `main` happen without a person; `brew upgrade` sees a release minutes after it is published. Tap settings are not changed by this change.
