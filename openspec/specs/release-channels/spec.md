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

### Requirement: Both formulas install factotum and fct from one keg

The repository MUST carry the stable seed `factotum.rb`, and only that seed. It MUST link both `factotum` and `fct`, MUST declare `conflicts_with "factotum-beta"`, and its test MUST check that `fct --version` equals `factotum --version`. The tap's `factotum-beta.rb` keeps the same shape, but this repository does not check it. The seed does not ship in the release archives.

#### Scenario: The beta seed mirrors the stable seed

- **WHEN** the repository root is listed
- **THEN** `factotum.rb` exists and `factotum-beta.rb` does not, so there is no beta seed to mirror the stable seed.

#### Scenario: Each seed links both commands

- **WHEN** `factotum.rb` is read
- **THEN** it links `libexec/"bin/factotum"` as `factotum` and as `fct`.

#### Scenario: The formulas conflict with each other

- **WHEN** `factotum.rb` is read
- **THEN** it declares `conflicts_with "factotum-beta"`.

#### Scenario: Each formula test keeps the two commands in sync

- **WHEN** the `test do` block of `factotum.rb` is read
- **THEN** it asserts that `factotum --version` prints `Factotum`
- **AND** it asserts that `fct --version` prints the same output as `factotum --version`.

#### Scenario: Formula seeds are left out of the archives

- **WHEN** the package build creates the release tarball
- **THEN** `factotum.rb` is not inside it.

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

### Requirement: Formula names load in Homebrew

The stable seed's file name MUST map, under Homebrew's class-name rule, to the class the seed declares, and the tap formula name `factotum-beta` MUST map to a valid class. The rule: capitalize the name, upper-case the character after each `-`, `_`, `.` or space and drop the separator, replace `+` with `x`, and turn `@` into `AT` only when a digit follows. No seed named `factotum@beta.rb` may remain in the repository.

#### Scenario: The stable seed name maps to its class

- **GIVEN** `factotum.rb`
- **WHEN** Homebrew's class-name rule is applied to `factotum`
- **THEN** the result is `Factotum`
- **AND** the seed declares `class Factotum < Formula`.

#### Scenario: The beta seed name maps to its class

- **WHEN** Homebrew's class-name rule is applied to `factotum-beta`
- **THEN** the result is `FactotumBeta`.

#### Scenario: The rule rejects the old beta name

- **WHEN** Homebrew's class-name rule is applied to `factotum@beta`
- **THEN** the result is `Factotum@beta`, which is not a valid Ruby class name
- **AND** applying it to `factotum@2` gives `FactotumAT2`.

#### Scenario: The old beta seed is gone

- **WHEN** the repository root is listed
- **THEN** `factotum@beta.rb` does not exist.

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

### Requirement: The beta formula lives only in the tap

The repository MUST NOT carry a beta formula file. The tap's `factotum-beta.rb` is its only copy, and the `homebrew` job keeps updating it in place. The job MUST copy a formula into the tap only from a seed that exists in the repository. When the tap lacks a target formula and no seed exists, a beta release MUST fail with an error that names the formula, and a stable release MUST skip that formula with a warning and leave it out of the update and the pull request.

#### Scenario: The seed step copies only seeds that exist

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its "Seed missing formulas" step is read
- **THEN** it copies `$target` into `homebrew-tap/` only when the tap lacks it and `$target` exists in the repository
- **AND** otherwise, on a beta release, it prints a `::error::` line naming the missing formula and exits non-zero.

#### Scenario: A stable release skips a formula it cannot seed

- **GIVEN** a stable release version and a target with neither a tap copy nor a seed
- **WHEN** the "Seed missing formulas" step runs
- **THEN** it prints a `::warning::` line naming the formula and ending "skipping it", and does not exit non-zero
- **AND** the skipped formula is left out of the step's `list` output, so it is neither updated nor committed.

#### Scenario: Release docs say the beta formula is kept in the tap

- **WHEN** `docs/release.md` is read
- **THEN** it says `factotum-beta.rb` lives only in the tap
- **AND** it does not contain "`factotum.rb` and `factotum-beta.rb` in this repository".

#### Scenario: The development layout lists only the stable seed

- **WHEN** the layout table in `docs/development.md` is read
- **THEN** it lists `factotum.rb` as the stable formula seed
- **AND** it does not list `factotum-beta.rb`.

### Requirement: The stable formula caveats point at the setup check

The `factotum.rb` seed's caveats MUST keep the Claude Code version line and MUST add the line `Run \`factotum setup\` once to check the plugins factotum relies on.`

#### Scenario: Caveats name the setup check

- **WHEN** the `def caveats` block of `factotum.rb` is read
- **THEN** it contains `Run \`factotum setup\` once to check the plugins factotum relies on.`
- **AND** it still contains `2.1.295`.
