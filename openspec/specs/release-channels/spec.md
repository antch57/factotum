# release-channels Specification

## Purpose

Defines the release channels: `main` publishes stable releases and `beta` publishes prereleases, the version formats the release tooling accepts, how each channel reaches Homebrew users without disturbing the other, and how `beta` stays in step with `main`.

## Requirements

### Requirement: The beta branch publishes prereleases

The semantic-release configuration MUST list `main` as the stable branch and `beta` as a prerelease branch, so a release from `beta` is versioned `X.Y.Z-beta.N` and a release from `main` is versioned `X.Y.Z`. The release workflow MUST run on pushes to both branches and no others.

#### Scenario: Release configuration lists both channels

- **GIVEN** `.releaserc.json`
- **WHEN** its `branches` value is read
- **THEN** it equals `["main", {"name": "beta", "prerelease": true}]`.

#### Scenario: The release workflow runs on main and beta pushes

- **GIVEN** `.github/workflows/release.yml`
- **WHEN** its `on.push.branches` list is read
- **THEN** it contains exactly `main` and `beta`.

### Requirement: Beta releases publish only a tag and a GitHub prerelease

A release from `beta` MUST NOT commit to any branch and MUST NOT write `CHANGELOG.md`: its configuration MUST drop the changelog and git plugins and keep the commit analyzer, release notes, version-and-package step and GitHub publishing. The stable configuration MUST be unchanged.

#### Scenario: The beta configuration drops the changelog and git plugins

- **GIVEN** the committed `.releaserc.json`
- **WHEN** the release configuration is derived for branch `beta`
- **THEN** its plugins are the commit analyzer, release notes generator, exec (with the same `prepareCmd`) and github, in that order
- **AND** neither `@semantic-release/changelog` nor `@semantic-release/git` is present.

#### Scenario: The stable configuration is the committed one

- **WHEN** the release configuration is derived for branch `main`
- **THEN** it equals the committed `.releaserc.json`.

#### Scenario: An unknown branch is refused

- **WHEN** the release configuration is derived for branch `next`
- **THEN** it exits non-zero naming the branch and writes nothing.

#### Scenario: The workflow derives the beta configuration only on beta

- **GIVEN** the `release` job in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** a step before semantic-release derives the configuration for the pushed branch, guarded so it runs only for `refs/heads/beta`.

### Requirement: Release tooling accepts stable and beta versions only

The version written into `VERSION` and both plugin manifests, the package check, and the release tag check MUST accept `MAJOR.MINOR.PATCH` and `MAJOR.MINOR.PATCH-beta.N`, with no leading zeroes in any number, and MUST reject every other form.

#### Scenario: A beta version is written into all three version files

- **GIVEN** a fixture with `VERSION` and both plugin manifests at `0.1.0`
- **WHEN** the release version script sets `0.2.0-beta.1`
- **THEN** all three files hold `0.2.0-beta.1` and the package version reads back as `0.2.0-beta.1`.

#### Scenario: A beta tag validates against matching metadata

- **GIVEN** package metadata at `0.2.0-beta.1`
- **WHEN** the package check validates tag `v0.2.0-beta.1`
- **THEN** it returns `0.2.0-beta.1`.

#### Scenario: Other prerelease forms are rejected

- **WHEN** the release version script is asked to set `0.2.0-rc.1`, `0.2.0-beta`, `0.2.0-beta.01` or `0.2.0-alpha.1`
- **THEN** it exits non-zero with an invalid-version error and no version file changes.

#### Scenario: Stable versions are still accepted

- **WHEN** the release version script sets `1.2.3` on a fixture
- **THEN** all three files hold `1.2.3`.

### Requirement: New release tag detection includes beta tags

The new-release-tag check MUST report a `vX.Y.Z-beta.N` tag created by the current run on `HEAD` the same way it reports a stable tag, and MUST pick the highest version by semantic order when several new tags point at `HEAD`.

#### Scenario: A new beta tag on HEAD is reported

- **GIVEN** a repository whose tag list was recorded, then a new commit tagged `v0.2.0-beta.1`
- **WHEN** the new-release-tag script runs with the recorded list
- **THEN** it prints `v0.2.0-beta.1`.

#### Scenario: The highest beta number wins

- **GIVEN** new tags `v0.2.0-beta.9` and `v0.2.0-beta.10` both on `HEAD`
- **WHEN** the new-release-tag script runs
- **THEN** it prints `v0.2.0-beta.10`.

#### Scenario: Other prerelease tags are ignored

- **GIVEN** a new tag `v0.2.0-rc.1` on `HEAD`
- **WHEN** the new-release-tag script runs
- **THEN** it prints nothing.

### Requirement: Formula updates point at the tagged release archive

Updating a formula to a version MUST rewrite its `url` to `https://github.com/<repo>/releases/download/v<version>/factotum-<version>.tar.gz`, its `sha256` and its `homepage`, for stable and beta versions alike.

#### Scenario: A beta version rewrites the beta seed

- **WHEN** a formula with placeholder url, sha256 and homepage is updated to `0.2.0-beta.1` with a valid checksum for `acme/factotum`
- **THEN** its url is `https://github.com/acme/factotum/releases/download/v0.2.0-beta.1/factotum-0.2.0-beta.1.tar.gz`
- **AND** its sha256 is the given checksum and no `OWNER` placeholder remains.

### Requirement: The tap update is routed by channel

For a beta version the tap update MUST target only `factotum-beta.rb`. For a stable version it MUST target `factotum.rb` and `factotum-beta.rb`, so the beta formula never trails stable. The tap alias `Aliases/fct` MUST keep pointing at `factotum.rb`.

#### Scenario: A beta version targets only the beta formula

- **WHEN** the formula targets are asked for version `0.2.0-beta.1`
- **THEN** the answer is exactly `factotum-beta.rb`.

#### Scenario: A stable version targets both formulas

- **WHEN** the formula targets are asked for version `0.2.0`
- **THEN** the answer is exactly `factotum.rb` and `factotum-beta.rb`, in that order.

#### Scenario: The tap job accepts beta tags and keeps the alias on stable

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its tag check and alias step are read
- **THEN** the tag check accepts `vX.Y.Z-beta.N` as well as `vX.Y.Z`
- **AND** the alias step links `Aliases/fct` to `../factotum.rb` only.

#### Scenario: The tap job reads the renamed beta formula

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its target selection step is read
- **THEN** it passes `--beta-formula homebrew-tap/factotum-beta.rb`
- **AND** the workflow does not contain `factotum@beta`.

### Requirement: Beta is resynced to main after each release run

After each `Release` workflow run triggered by a push to `main` that was not cancelled, a sync workflow MUST bring `beta` up to `main`: fast-forward when `beta` is behind, nothing when equal, ahead or missing. It MUST never force-push. When `beta` has diverged it MUST leave `beta` unchanged and open one `main` -> `beta` pull request, reusing an open one; what happens to that pull request next is set by the auto-merge and conflict requirements.

#### Scenario: Beta behind main is fast-forwarded

- **GIVEN** a remote where `beta` is an ancestor of `main` and differs from it
- **WHEN** the sync script runs
- **THEN** the remote `beta` points at the `main` commit and the script exits 0.

#### Scenario: Beta equal to main is left alone

- **GIVEN** a remote where `beta` and `main` point at the same commit
- **WHEN** the sync script runs
- **THEN** nothing is pushed, no pull request is created, and it exits 0 saying they are in sync.

#### Scenario: Beta ahead of main is left alone

- **GIVEN** a remote where `main` is an ancestor of `beta`
- **WHEN** the sync script runs
- **THEN** `beta` is unchanged, no pull request is created, and it exits 0.

#### Scenario: A missing beta branch is not an error

- **GIVEN** a remote with `main` and no `beta`
- **WHEN** the sync script runs
- **THEN** nothing is pushed and it exits 0 saying `beta` does not exist.

#### Scenario: Diverged beta gets a pull request, not a force-push

- **GIVEN** a remote where `beta` and `main` each have commits the other lacks, the merge has no conflicts, no open pull request from `main` to `beta`, and `SYNC_AUTO_MERGE` unset
- **WHEN** the sync script runs
- **THEN** the remote `beta` is unchanged
- **AND** `gh pr create` is called once with base `beta` and head `main`
- **AND** the script exits 0 with a warning that a merge commit is needed.

#### Scenario: An open sync pull request is reused

- **GIVEN** diverged branches without conflicts, an open pull request from `main` to `beta`, and `SYNC_AUTO_MERGE` unset
- **WHEN** the sync script runs
- **THEN** `gh pr create` is not called and the script exits 0.

#### Scenario: A rejected push fails the run

- **GIVEN** `beta` is behind `main` but the push to `beta` is rejected
- **WHEN** the sync script runs
- **THEN** it exits non-zero naming `beta`, and it does not retry with force.

#### Scenario: The sync workflow runs after main release runs only

- **GIVEN** `.github/workflows/sync-beta.yml`
- **WHEN** it is read
- **THEN** it triggers on `workflow_run` of `Release` with type `completed` and branch `main`, plus `workflow_dispatch`
- **AND** its job runs only for a dispatch or a non-cancelled run whose event was `push`.

### Requirement: The channel flow and beta install are documented

The release docs MUST describe the flow feature branch -> `beta` -> `main`, the merge-commit promotion, the automatic resync of `beta`, and the branch rulesets with their `RELEASE_TOKEN` bypass, and MUST NOT show a hard-coded `--tag v0.0.0` check. The install docs and README MUST give the beta install and the unlink/link switch between formulas.

#### Scenario: Release docs describe promotion, resync and rulesets

- **WHEN** `docs/release.md` is read
- **THEN** it names the `beta` branch, the `X.Y.Z-beta.N` version form, the merge-commit promotion to `main`, `sync-beta.yml`, and that `RELEASE_TOKEN` is only needed once the rulesets are on
- **AND** it names the beta formula `factotum-beta` and does not contain `factotum@beta`.

#### Scenario: The tag check example follows VERSION

- **WHEN** `docs/release.md` is read
- **THEN** it does not contain `--check --tag v0.0.0`
- **AND** it contains `--check --tag "v$(cat VERSION)"`.

#### Scenario: Install docs give the beta install and the switch

- **WHEN** `docs/install.md` is read
- **THEN** it contains `brew install <owner>/tap/factotum-beta`
- **AND** it contains `brew unlink factotum && brew link factotum-beta` and `brew unlink factotum-beta && brew link factotum`
- **AND** it does not contain `factotum@beta`.

#### Scenario: README names the beta formula

- **WHEN** the README install section is read
- **THEN** it contains `factotum-beta` and links to the install docs for switching
- **AND** it does not contain `factotum@beta`.

### Requirement: A clean divergence is merged automatically by merge commit

When `beta` has diverged from `main` without conflicts and auto-merge is enabled for the run, the sync script MUST turn on auto-merge for the `main` -> `beta` pull request it opened or reused, using a merge commit, so the pull request merges once its required checks pass.

#### Scenario: Auto-merge is armed on a new sync pull request

- **GIVEN** diverged branches without conflicts, no open sync pull request, `SYNC_AUTO_MERGE=true`, and a `gh pr create` that prints the URL of pull request 7
- **WHEN** the sync script runs
- **THEN** `gh pr merge 7 --auto --merge` is called once
- **AND** the remote `beta` is unchanged and the script exits 0.

#### Scenario: Auto-merge is re-armed on a reused pull request

- **GIVEN** diverged branches without conflicts, an open sync pull request 42, and `SYNC_AUTO_MERGE=true`
- **WHEN** the sync script runs
- **THEN** `gh pr create` is not called, `gh pr merge 42 --auto --merge` is called once, and the script exits 0.

#### Scenario: Without auto-merge the pull request waits for a person

- **GIVEN** diverged branches without conflicts and `SYNC_AUTO_MERGE` unset
- **WHEN** the sync script runs
- **THEN** `gh pr merge` is not called
- **AND** the script exits 0 with a `::warning::` saying to merge the pull request with a merge commit.

#### Scenario: A refused auto-merge fails the run

- **GIVEN** diverged branches without conflicts, `SYNC_AUTO_MERGE=true`, a `gh pr create` that prints the URL of pull request 7, and a `gh pr merge` that exits non-zero
- **WHEN** the sync script runs
- **THEN** the script exits non-zero with an `::error::` naming `#7`.

### Requirement: A conflicting divergence fails the run and leaves the pull request open

When `beta` and `main` have diverged and merging `main` into `beta` would conflict, the sync script MUST open or reuse the sync pull request, MUST NOT arm auto-merge, MUST leave `beta` unchanged, and MUST exit non-zero so the run is reported as failed.

#### Scenario: Conflicting branches fail without auto-merge

- **GIVEN** `beta` and `main` each changed the same line of the same file differently since they split, no open sync pull request, and `SYNC_AUTO_MERGE=true`
- **WHEN** the sync script runs
- **THEN** `gh pr create` is called once with base `beta` and head `main`
- **AND** `gh pr merge` is not called
- **AND** the remote `beta` is unchanged
- **AND** the script exits non-zero with an `::error::` that contains `conflict`.

### Requirement: The sync workflow enables auto-merge only with the release token

`.github/workflows/sync-beta.yml` MUST set `SYNC_AUTO_MERGE` on the sync step to true exactly when the `RELEASE_TOKEN` secret is set. A pull request opened with `GITHUB_TOKEN` triggers no checks, so its required checks would never report.

#### Scenario: The sync step derives SYNC_AUTO_MERGE from RELEASE_TOKEN

- **GIVEN** `.github/workflows/sync-beta.yml`
- **WHEN** it is read
- **THEN** it contains `SYNC_AUTO_MERGE: ${{ secrets.RELEASE_TOKEN != '' }}`.

### Requirement: The sync script never forces, squashes or bypasses checks

`scripts/sync_beta.sh` MUST NOT force-push, push a `+` refspec, squash or rebase a merge, merge with `--admin`, or run `git merge`. Its only merge command MUST be `gh pr merge` with `--auto --merge`.

#### Scenario: The script text has no forcing or bypassing commands

- **GIVEN** `scripts/sync_beta.sh`
- **WHEN** it is read
- **THEN** it contains none of `--force`, `--force-with-lease`, a `+` push refspec, `--squash`, `--rebase`, `--admin` or a `git merge` command (`git merge-tree` is allowed)
- **AND** every line containing `gh pr merge` also contains `--auto --merge`.

### Requirement: Release docs describe the auto-merging sync

`docs/release.md` MUST say that a clean divergence is auto-merged with a merge commit when `RELEASE_TOKEN` is set and the repository allows auto-merge, and that a conflicting divergence fails the run and leaves the pull request open for a person.

#### Scenario: The release docs cover auto-merge and conflicts

- **WHEN** `docs/release.md` is read
- **THEN** it contains `--auto --merge`, `allow auto-merge` and `conflicting`.

### Requirement: The tap owns every formula

The repository MUST NOT carry a Homebrew formula file. `antch57/homebrew-tap` holds the only copies of `factotum.rb` and `factotum-beta.rb`, and the `homebrew` job only updates them in place: it MUST NOT copy any formula into the tap, and its update and pull request steps read the list chosen by "Select formulas to update".

#### Scenario: The repository carries no formula file

- **WHEN** the repository root is listed
- **THEN** it contains no file ending in `.rb`.

#### Scenario: The homebrew job never copies a formula into the tap

- **GIVEN** `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it does not contain `cp "$target"`
- **AND** it does not contain the word `seed` in any case.

#### Scenario: Update and pull request steps read the selected targets

- **GIVEN** `.github/workflows/release.yml`
- **WHEN** the text after the "Add the fct alias when missing" step is read
- **THEN** `TARGETS: ${{ steps.targets.outputs.list }}` appears exactly twice.

### Requirement: A missing tap formula fails the update or is skipped by a stable release

Updating a formula file that does not exist MUST exit non-zero and name the file. With `--targets` for a stable version, when `--beta-formula` names a missing file, the script MUST print only `factotum.rb` and a stderr note that it skips `factotum-beta.rb`. A beta version MUST still target `factotum-beta.rb`, so its missing formula fails the update.

#### Scenario: Updating a missing formula fails and names it

- **GIVEN** a path to a formula file that does not exist
- **WHEN** `scripts/update_homebrew_formula.py --formula <path> --version 0.2.1 --sha256 <64 hex> --repository acme/factotum` runs
- **THEN** it exits non-zero
- **AND** its stderr contains the path.

#### Scenario: A stable release skips a missing beta formula

- **GIVEN** a `--beta-formula` path that does not exist
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.2.1 --beta-formula <path>` runs
- **THEN** it exits 0 and prints exactly `factotum.rb`
- **AND** its stderr contains `skipping factotum-beta.rb`.

#### Scenario: A beta release still targets a missing beta formula

- **GIVEN** a `--beta-formula` path that does not exist
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.2.1-beta.1 --beta-formula <path>` runs
- **THEN** it exits 0 and prints exactly `factotum-beta.rb`.

### Requirement: Tap formula names load in Homebrew

The tap formula names `factotum` and `factotum-beta` MUST map to valid Ruby class names under Homebrew's class-name rule: capitalize the name, upper-case the character after each `-`, `_`, `.` or space and drop the separator, replace `+` with `x`, and turn `@` into `AT` only when a digit follows.

#### Scenario: The stable formula name maps to its class

- **WHEN** Homebrew's class-name rule is applied to `factotum`
- **THEN** the result is `Factotum`.

#### Scenario: The beta formula name maps to its class

- **WHEN** Homebrew's class-name rule is applied to `factotum-beta`
- **THEN** the result is `FactotumBeta`.

#### Scenario: The rule rejects the old beta name

- **WHEN** Homebrew's class-name rule is applied to `factotum@beta`
- **THEN** the result is `Factotum@beta`, which is not a valid Ruby class name
- **AND** applying it to `factotum@2` gives `FactotumAT2`.

### Requirement: The docs name no formula seed

`docs/release.md` MUST say that both formulas live only in the tap, that a missing tap formula fails the `homebrew` job, and that a stable release skips a missing `factotum-beta.rb`. Neither it, `docs/development.md` nor `DESIGN.md` may describe a formula seed in this repository.

#### Scenario: Release docs say the tap owns both formulas

- **WHEN** `docs/release.md` is read
- **THEN** its "homebrew formulas" section says `factotum.rb` and `factotum-beta.rb` live only in the tap
- **AND** `grep -nw seed docs/release.md` prints nothing.

#### Scenario: The layout tables list no formula

- **WHEN** the layout tables in `docs/development.md` and `DESIGN.md` are read
- **THEN** neither has a row for `factotum.rb`.
