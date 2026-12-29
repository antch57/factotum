# Proposal

## Why

Every push to `main` runs semantic-release, so each merged `feat` publishes its own minor release. The maintainer wants several changes to collect as prereleases (`0.2.0-beta.1`, `-beta.2`, ...) that testers can install through Homebrew, then one promotion to `main` that publishes a single stable release with clean versioning and history.

## What Changes

- Add a long-lived `beta` branch to semantic-release as a prerelease branch (`{"name": "beta", "prerelease": true}`). Pushes to `beta` publish a `vX.Y.Z-beta.N` tag and a GitHub prerelease only: no release commit back to `beta` and no `CHANGELOG.md` entry. Release notes live in the GitHub Release. `main` keeps publishing stable releases as today.
- Run `.github/workflows/release.yml` on pushes to `beta` as well as `main`; on `beta` it first derives a beta config without the changelog and git plugins.
- Widen the version checks in the release tooling to accept `X.Y.Z-beta.N` alongside `X.Y.Z`, and nothing else.
- Add a Homebrew formula seed `factotum@beta.rb` that installs the latest beta and, like `factotum.rb`, installs both `factotum` and `fct`. The two formulas declare `conflicts_with` each other, so only one is installed and both commands always come from the same keg. Both formula tests check that `fct --version` matches `factotum --version`. The tap alias `Aliases/fct` (for `brew install fct`) keeps pointing at the stable formula.
- Route the tap job by channel: a beta tag updates only `factotum@beta.rb`; a stable tag updates `factotum.rb` and also moves `factotum@beta.rb` to the stable version.
- Add `.github/workflows/sync-beta.yml`, which runs automatically after each successful `Release` run on `main` and fast-forwards `beta` to `main`. If `beta` has diverged it never forces: it opens (or reuses) a `main` -> `beta` pull request for a merge commit.
- Design branch rulesets for `main` and `beta` (PRs required, the `validate` CI check required, no force-push or deletion, merge commits only into `main`), with the repository admin role as the bypass actor used by `RELEASE_TOKEN`, so release and sync pushes still work. The `gh api` script is in this change folder (`branch-protection.sh`); applying it needs the maintainer's go.
- Document the flow: feature PRs target `beta` (squash); `main` takes only `beta` promotions and hotfixes (merge commit); `beta` is resynced by the workflow.

No breaking change, and merging this change publishes no release (commit types `build`, `ci`, `docs` only).

## Dependency

The separate fix for `PackageTest.test_the_baseline_is_zero_zero_zero` (failing on `main` since v0.0.1) lands first: until then the `test` job in `release.yml` fails and no release of either channel can run.

## Capabilities

### New Capabilities

- `release-channels`: which branches publish which kind of release, the version formats the release tooling accepts, how each channel reaches Homebrew users, and how `beta` is kept in step with `main`.

### Modified Capabilities

None. The existing `release-automation` spec describes an older release-branch flow this repository no longer uses; this change does not edit it.

## Impact

- Code: `.releaserc.json`, `.github/workflows/release.yml`, new `.github/workflows/sync-beta.yml`, `scripts/release_version.py`, `scripts/package.py`, `scripts/update_homebrew_formula.py`, `scripts/new_release_tag.sh`, new `scripts/release_config.py`, new `scripts/sync_beta.sh`, `factotum.rb`, new `factotum@beta.rb`, `tests/test_package.py`.
- Docs, in one final `docs(release)` commit: `docs/release.md` (including the stale `--check --tag v0.0.0` example), `docs/install.md`, `README.md`, `CONTRIBUTING.md`.
- External, each needing the maintainer's go and outside the build: create the remote `beta` branch; set the `RELEASE_TOKEN` secret if it is not set; apply the rulesets with `branch-protection.sh`; a one-time edit to the live tap `factotum.rb` (conflict line and `fct` test); merge the first tap PR that seeds `factotum@beta.rb`.
- Users: stable users see no change. Beta testers run `brew uninstall factotum` then `brew install <owner>/tap/factotum@beta`.
