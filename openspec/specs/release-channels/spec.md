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

- **WHEN** a formula whose url and homepage point at `https://github.com/old/factotum` at `v0.0.0` is updated to `0.2.0-beta.1` with a valid checksum for `acme/factotum`
- **THEN** its url is `https://github.com/acme/factotum/releases/download/v0.2.0-beta.1/factotum-0.2.0-beta.1.tar.gz`
- **AND** its homepage is `https://github.com/acme/factotum`, its sha256 is the given checksum, and `old/factotum` no longer appears.

### Requirement: The tap update is routed by channel

For a beta version the tap update MUST target only `factotum-beta.rb`. For a stable version it MUST target `factotum.rb` and `factotum-beta.rb`, so the beta formula never trails stable, except where the requirements "A tap formula never moves back to an older version" and "A missing tap formula fails the update or is skipped by a stable release" drop a target. The tap alias `Aliases/fct` MUST point at `Formula/factotum.rb` and the alias `Aliases/fct-beta` at `Formula/factotum-beta.rb`.

#### Scenario: A beta version targets only the beta formula

- **WHEN** the formula targets are asked for version `0.2.0-beta.1`
- **THEN** the answer is exactly `factotum-beta.rb`.

#### Scenario: A stable version targets both formulas

- **WHEN** the formula targets are asked for version `0.2.0`
- **THEN** the answer is exactly `factotum.rb` and `factotum-beta.rb`, in that order.

#### Scenario: The tap job accepts beta tags and keeps the alias on stable

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its tag check and the "Move the formulas into Formula/" step are read
- **THEN** the tag check accepts `vX.Y.Z-beta.N` as well as `vX.Y.Z`
- **AND** the step links `Aliases/fct` to `../Formula/factotum.rb` and `Aliases/fct-beta` to `../Formula/factotum-beta.rb`
- **AND** the workflow contains no `../factotum.rb`.

#### Scenario: The tap job reads the renamed beta formula

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its target selection step is read
- **THEN** it passes `--beta-formula homebrew-tap/Formula/factotum-beta.rb`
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
- **THEN** it contains `brew install antch57/tap/factotum-beta`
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

The repository MUST NOT carry a Homebrew formula file. `antch57/homebrew-tap` holds the only copies of `factotum.rb`, `factotum-beta.rb` and the versioned `factotum@<version>.rb`, all in `Formula/`. The `homebrew` job MUST NOT copy any formula into the tap: it updates the channel formulae in place, generates versioned ones from the tap's own channel formula, and its update, pull request, merge and cleanup steps read the list chosen by "Select formulas to update".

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
- **WHEN** the text after the "Select formulas to update" step's `name:` line is read
- **THEN** `TARGETS: ${{ steps.targets.outputs.list }}` appears exactly four times: in the update, pull request, merge and cleanup steps.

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

The tap formula names `factotum`, `factotum-beta` and every versioned name `factotum@<version>` MUST map to valid Ruby class names under Homebrew's class-name rule: capitalize the name, upper-case the character after each `-`, `_`, `.` or space and drop the separator, replace `+` with `x`, and turn `@` into `AT` only when a digit follows.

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

#### Scenario: Versioned names map to the class the script writes

- **WHEN** Homebrew's class-name rule is applied to `factotum@0.2.0` and to `factotum@0.2.0-beta.6`
- **THEN** the results are `FactotumAT020` and `FactotumAT020Beta6`
- **AND** each equals the class name `scripts/update_homebrew_formula.py` writes for versions `0.2.0` and `0.2.0-beta.6`.

### Requirement: The docs name no formula seed

`docs/release.md` MUST say that both formulas live only in the tap, that a missing tap formula fails the `homebrew` job, and that a stable release skips a missing `factotum-beta.rb`. Neither it, `docs/development.md` nor `DESIGN.md` may describe a formula seed in this repository.

#### Scenario: Release docs say the tap owns both formulas

- **WHEN** `docs/release.md` is read
- **THEN** its "homebrew formulas" section says `factotum.rb` and `factotum-beta.rb` live only in the tap
- **AND** `grep -nw seed docs/release.md` prints nothing.

#### Scenario: The layout tables list no formula

- **WHEN** the layout tables in `docs/development.md` and `DESIGN.md` are read
- **THEN** neither has a row for `factotum.rb`.

### Requirement: The tap job fails clearly without the tap token

The first step of the `homebrew` job MUST fail with an error that names `HOMEBREW_TAP_TOKEN` when that secret is empty, before any download or tap checkout. The job MUST NOT fall back to any other token for the tap.

#### Scenario: The token guard is the first step and names the secret

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its first step is read
- **THEN** it exits non-zero when `HOMEBREW_TAP_TOKEN` is empty
- **AND** its error message contains `HOMEBREW_TAP_TOKEN is not set`.

#### Scenario: The tap is only reached with the tap token

- **GIVEN** the steps of the `homebrew` job in `.github/workflows/release.yml` from "Select formulas to update" on
- **WHEN** every `token:` and `GH_TOKEN:` value in them is read
- **THEN** each is `${{ secrets.HOMEBREW_TAP_TOKEN }}`
- **AND** the tap checkout's `token:` is `${{ secrets.HOMEBREW_TAP_TOKEN }}`
- **AND** "Select versioned formulas to add", which only lists this repository's releases, uses `GH_TOKEN: ${{ github.token }}`
- **AND** the workflow still contains `    permissions:\n` exactly three times.

### Requirement: The release archive matches its recorded digest

After downloading the release tarball, the `homebrew` job MUST compare its computed SHA-256 with the `digest` GitHub records for that asset (`sha256:<hex>`). A recorded digest that differs MUST fail the job with an error naming the asset, before the tap is checked out. A missing digest MUST only warn and the job MUST go on, because Homebrew installs check the formula's `sha256`, which the job computes from the downloaded tarball and still verifies before the merge.

#### Scenario: A differing digest fails the download step

- **GIVEN** the "Download release archive and calculate SHA-256" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it reads the asset's `.digest` from the release API and strips the `sha256:` prefix
- **AND** when that value is not empty and differs from the computed SHA-256 it emits an `::error::` containing `digest` and exits 1 before writing `sha256=` to `$GITHUB_OUTPUT`.

#### Scenario: A missing digest only warns

- **GIVEN** the "Download release archive and calculate SHA-256" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** when the digest is empty it emits a `::warning::` containing `digest`, not followed by `exit 1`
- **AND** it still writes `sha256=` to `$GITHUB_OUTPUT`.

### Requirement: Tap pull request formulas are verified against the release

A formula in the tap pull request MUST pass verification only when it equals, byte for byte, the tap's `main` version of that formula updated by `update_formula_text` to `https://github.com/<repo>/releases/download/v<version>/factotum-<version>.tar.gz` and the computed checksum, so any extra or changed line fails. Verification MUST exit non-zero and name the formula and the mismatch (`url`, `sha256` or `formula`) otherwise.

#### Scenario: A formula written for the release verifies

- **GIVEN** a formula updated to `0.3.0-beta.2` with checksum `b` x 64 for `acme/factotum`
- **WHEN** `scripts/update_homebrew_formula.py --verify --formula <path> --base <original formula> --version 0.3.0-beta.2 --sha256 <b x 64> --repository acme/factotum` runs
- **THEN** it exits 0.

#### Scenario: A wrong checksum fails verification

- **GIVEN** a formula updated to `0.3.0-beta.2` with checksum `b` x 64 for `acme/factotum`
- **WHEN** verification runs with version `0.3.0-beta.2` and checksum `c` x 64
- **THEN** it exits non-zero
- **AND** its stderr contains `sha256` and the formula path.

#### Scenario: Extra code fails verification

- **GIVEN** a formula updated to `0.3.0-beta.2` with checksum `b` x 64 for `acme/factotum`, plus an extra `def install` block
- **WHEN** verification runs with version `0.3.0-beta.2` and checksum `b` x 64 against the original formula
- **THEN** it exits non-zero
- **AND** its stderr contains `formula` and the formula path.

#### Scenario: A wrong version fails verification

- **GIVEN** a formula updated to `0.3.0-beta.2` with checksum `b` x 64 for `acme/factotum`
- **WHEN** verification runs with version `0.3.0-beta.3` and checksum `b` x 64
- **THEN** it exits non-zero
- **AND** its stderr contains `url`.

### Requirement: Tap pull requests change only the release files

A tap pull request MUST pass the file check only when it changes at least one file and every changed file is one of the names given or `Aliases/fct`. Names are compared as given, so a `Formula/` path matches only itself. The check MUST exit non-zero and name each other file.

#### Scenario: Targets and the alias pass

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum.rb factotum-beta.rb` reads `factotum.rb`, `factotum-beta.rb` and `Aliases/fct` on stdin, one per line
- **THEN** it exits 0.

#### Scenario: An unexpected file fails

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum-beta.rb` reads `factotum-beta.rb` and `README.md` on stdin
- **THEN** it exits non-zero
- **AND** its stderr contains `README.md`.

#### Scenario: A non-target formula fails

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum-beta.rb` reads `factotum.rb` on stdin
- **THEN** it exits non-zero
- **AND** its stderr contains `factotum.rb`.

#### Scenario: No changed files fails

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum.rb` reads nothing on stdin
- **THEN** it exits non-zero.

#### Scenario: Formula paths, versioned files and both aliases pass

- **WHEN** `scripts/update_homebrew_formula.py --check-files Formula/factotum-beta.rb Formula/factotum@0.2.0-beta.6.rb Aliases/fct-beta` reads those three names and `Aliases/fct` on stdin
- **THEN** it exits 0
- **AND** the same check exits non-zero naming `factotum-beta.rb` when stdin also holds the root path `factotum-beta.rb`.

### Requirement: The tap job merges its verified pull request

After opening or updating the tap pull request, the `homebrew` job MUST wait a bounded time while GitHub reports its merge state as `UNKNOWN`, require that the pull request head is the commit the job holds, run the file check and verify every target formula. Only then MUST it squash-merge the pull request pinned to that head commit, without `--auto` and without `--admin`.

#### Scenario: The merge step polls a bounded number of times

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it reads `mergeStateStatus` and `headRefOid` with `gh pr view`
- **AND** it retries only while the state is `UNKNOWN`, for a fixed number of attempts.

#### Scenario: The merge step checks before it merges

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** `--check-files` and `--verify` both appear before `gh pr merge`
- **AND** the merge command carries `--squash`, `--delete-branch` and `--match-head-commit`
- **AND** the workflow contains neither `gh pr merge --auto` nor `--admin`.

### Requirement: A failed check leaves the tap pull request open

When the head commit differs, the file check or a formula verification fails, the merge state is still `UNKNOWN` after the last attempt, or `gh pr merge` fails, the `homebrew` job MUST fail with an error naming the tap pull request and MUST NOT close it, merge it or push to it, and the cleanup step MUST NOT run.

#### Scenario: Each failure path names the pull request and exits

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** every `::error::` line in it names the tap pull request and is followed by `exit 1`
- **AND** the step contains no `gh pr close` and no `git push`.

#### Scenario: Cleanup runs only after a passing merge step

- **GIVEN** the "Close superseded Homebrew pull requests" step in `.github/workflows/release.yml`
- **WHEN** its `if:` is read
- **THEN** it has no `always()` and no `failure()`, so a failed merge step skips it
- **AND** it contains `steps.targets.outputs.list != ''`.

### Requirement: A rerun for a version the tap already holds passes

When the tap branch has nothing to commit and no open pull request exists for it, the `homebrew` job MUST NOT run `gh pr create` or the merge step, and MUST report that the tap is already at that version.

#### Scenario: The pull request step skips an empty pull request

- **GIVEN** the "Open Homebrew formula pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it prints a message containing `already at v$VERSION` when nothing was committed and no open pull request exists, and does not reach `gh pr create`
- **AND** it writes a `skipped=true` output that the merge step's `if:` reads.

### Requirement: Superseded tap pull requests are found by version and channel

Given open tap branch names, the merged version and its targets, the superseded list MUST hold each `factotum/v<version>` branch whose version is older than the merged one and whose channel formula is a target (`factotum.rb` for stable, `factotum-beta.rb` for beta). It MUST ignore the merged branch, newer versions and any other branch name.

#### Scenario: Older betas are superseded by a newer beta

- **WHEN** `scripts/update_homebrew_formula.py --superseded 0.2.0-beta.7 factotum-beta.rb` reads `factotum/v0.2.0-beta.5`, `factotum/v0.2.0-beta.7`, `factotum/v0.2.0-beta.8` and `docs/readme` on stdin
- **THEN** it prints exactly `factotum/v0.2.0-beta.5`.

#### Scenario: A beta release does not supersede an older stable

- **WHEN** `scripts/update_homebrew_formula.py --superseded 0.3.0-beta.1 factotum-beta.rb` reads `factotum/v0.2.1` on stdin
- **THEN** it prints nothing and exits 0.

#### Scenario: A stable release that skips the beta formula leaves betas open

- **WHEN** `scripts/update_homebrew_formula.py --superseded 0.2.1 factotum.rb` reads `factotum/v0.2.0` and `factotum/v0.2.1-beta.1` on stdin
- **THEN** it prints exactly `factotum/v0.2.0`.

#### Scenario: A stable release that updates both formulas supersedes both

- **WHEN** `scripts/update_homebrew_formula.py --superseded 0.3.0 factotum.rb factotum-beta.rb` reads `factotum/v0.2.0` and `factotum/v0.3.0-beta.4` on stdin
- **THEN** it prints exactly `factotum/v0.2.0` and `factotum/v0.3.0-beta.4`, one per line.

### Requirement: The tap job closes superseded pull requests without failing

After the merge, or when the tap already holds the version, the `homebrew` job MUST close each open same-repository tap pull request on the superseded list with a comment that starts `Superseded by`, and MUST delete its tap branch. Pull requests from forks MUST be skipped: never closed, and their branches never touched. A failed close MUST be a warning, not a failed job.

#### Scenario: The cleanup step closes, deletes the branch and only warns

- **GIVEN** the "Close superseded Homebrew pull requests" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it lists open tap pull requests with `isCrossRepository` and skips cross-repository ones
- **AND** it passes their branch names to `--superseded "$VERSION"`
- **AND** it runs `gh pr close` with `--delete-branch` and a `--comment` containing `Superseded by`
- **AND** a failed close emits `::warning::` and the loop continues.

### Requirement: The homebrew job updates the tap one release at a time

The `homebrew` job MUST declare a job-level `concurrency` group with a fixed name, the same for every tag and branch, and `cancel-in-progress: false`, so release runs select, merge and clean up tap formulas one at a time, in the order they start. The workflow-level `release-${{ github.ref }}` group MUST stay.

#### Scenario: The homebrew job declares a fixed concurrency group

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its text before the first `steps:` is read
- **THEN** it contains `concurrency:` followed by `group: homebrew-tap` and `cancel-in-progress: false`
- **AND** the group does not contain `${{`
- **AND** the workflow still contains `group: release-${{ github.ref }}`.

### Requirement: A tap formula never moves back to an older version

A formula whose tap copy holds a strictly newer version than the release MUST be dropped from the targets with a stderr warning naming it and both versions; one at the same version MUST still be selected. When no target is left the select step MUST warn, and later tap steps MUST be skipped only when no versioned formula is missing either.

#### Scenario: A stable release older than the tap's stable formula selects nothing

- **GIVEN** a stable formula and a beta formula both at `0.2.1`
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.2.0 --beta-formula <beta> --stable-formula <stable>` runs
- **THEN** it exits 0 and prints nothing on stdout
- **AND** its stderr contains `factotum.rb` and `0.2.1`.

#### Scenario: A beta release older than the tap's beta formula selects nothing

- **GIVEN** a beta formula at `0.3.0-beta.2`
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.3.0-beta.1 --beta-formula <beta>` runs
- **THEN** it exits 0 and prints nothing on stdout
- **AND** its stderr contains `factotum-beta.rb` and `0.3.0-beta.2`.

#### Scenario: A release at the tap's version is still selected

- **GIVEN** a stable formula at `0.2.1` and a beta formula at `0.2.1-beta.3`
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.2.1 --beta-formula <beta> --stable-formula <stable>` runs
- **THEN** it prints exactly `factotum.rb` and `factotum-beta.rb`, one per line.

#### Scenario: An empty selection skips every later tap step

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** the "Select formulas to update" call passes `--stable-formula homebrew-tap/Formula/factotum.rb` and the workflow still contains `--targets` exactly once
- **AND** the step emits a `::warning::` containing `newer` when the list is empty
- **AND** every step after it has an `if:` containing `steps.targets.outputs.list != '' || steps.versioned.outputs.list != ''`, except "Close superseded Homebrew pull requests", whose `if:` stays `steps.targets.outputs.list != ''`.

### Requirement: Release docs describe the automatic tap merge

`docs/release.md` MUST say that the `homebrew` job verifies and merges the tap pull request itself, what it checks, that a failed check fails the job and leaves the pull request open for a person, that superseded pull requests are closed and their branches deleted, that tap updates run one at a time and never move a formula back to an older version, and that a missing `HOMEBREW_TAP_TOKEN` fails the job.

#### Scenario: The release docs cover the merge, checks and cleanup

- **WHEN** `docs/release.md` is read
- **THEN** it contains `--match-head-commit`, `digest`, `superseded`, `left open`, `concurrency`, `older version` and `HOMEBREW_TAP_TOKEN is not set`
- **AND** it does not contain `once the tap pull request is merged`.

### Requirement: The tap formulas live in Formula/

Right after the tap checkout, the `homebrew` job MUST run "Move the formulas into Formula/", with no `if:`. It MUST create `Formula/`, `git mv` each of `factotum.rb` and `factotum-beta.rb` from the tap root into `Formula/` only when the root file exists, and point both aliases at the `Formula/` copies, so a run on an already moved tap changes nothing.

#### Scenario: The move step runs first and moves only root files that exist

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** the "Move the formulas into Formula/" step is read
- **THEN** it comes after the tap checkout and before "Select versioned formulas to add", and has no `if:`
- **AND** it runs `mkdir -p` on `Formula`, and each `git mv` of `factotum.rb` or `factotum-beta.rb` into `Formula/` is guarded by a test that the root file exists
- **AND** it creates the aliases with `ln -sfn`
- **AND** the workflow no longer contains the step "Add the fct alias when missing".

#### Scenario: Later tap steps read formulas from Formula/

- **GIVEN** the "Update Homebrew formula" step
- **WHEN** it is read
- **THEN** it passes `--formula "homebrew-tap/Formula/$target"`.

### Requirement: The pull request step rebuilds the branch from main

The "Open Homebrew formula pull request" step MUST stage the job's changes on top of the tap's `origin/main`, staging `Formula` and `Aliases` as a whole. When the remote branch `factotum/v<version>` exists it MUST move onto it with `git reset --soft` before committing, so a rerun fast-forwards that branch to the freshly built tree. The skip check MUST compare the whole tree with `origin/main`.

#### Scenario: The pull request step stages the folders and never switches onto the old branch

- **GIVEN** the "Open Homebrew formula pull request" step
- **WHEN** it is read
- **THEN** it runs `git add -A Formula Aliases`
- **AND** it runs `git reset --soft` onto the remote branch when that branch exists
- **AND** it contains no `git switch --track` and no `git push --force`.

#### Scenario: The skip check compares the whole tree

- **GIVEN** the "Open Homebrew formula pull request" step
- **WHEN** it is read
- **THEN** it contains `git diff --quiet origin/main HEAD` with no `--` path list after it.

### Requirement: The merge step verifies a moved formula

The merge step MUST read each formula's base from `origin/main:Formula/<name>`, or from `origin/main:<name>` while main still has the root layout. While main has the root layout it MUST also allow the root and `Formula/` paths of both channel formulae in the file check, and fail, leaving the pull request open, when a moved formula that is not a target differs from main's copy.

#### Scenario: The merge step falls back to the root base

- **GIVEN** the "Verify and merge the Homebrew pull request" step
- **WHEN** it is read
- **THEN** it checks for `origin/main:Formula/` and otherwise reads the base from the root path
- **AND** it passes `Formula/$target` to `--verify --formula`.

#### Scenario: A moved formula that is not a target must be unchanged

- **GIVEN** the "Verify and merge the Homebrew pull request" step
- **WHEN** it is read
- **THEN** while main has the root layout, it compares each moved non-target channel formula with main's root copy using `cmp`
- **AND** a difference emits an `::error::` naming the pull request followed by `exit 1`, before `gh pr merge`.

### Requirement: Versioned formulae are generated from the channel formula

For a release version `V`, `factotum@V.rb` MUST equal the channel formula for `V` (`factotum-beta.rb` for a beta, else `factotum.rb`) with `url`, `sha256` and `homepage` rewritten, the class named from `factotum@V`, and `conflicts_with` replaced by `keg_only :versioned_formula`; every other line stays. A base without `conflicts_with` MUST fail, and the write MUST refuse a file name other than `factotum@V.rb`.

#### Scenario: A stable versioned formula is generated

- **GIVEN** a stable base formula with class `Factotum`, one `conflicts_with "factotum-beta", ...` line and an `install` block
- **WHEN** `scripts/update_homebrew_formula.py --versioned --formula <dir>/factotum@0.2.0.rb --base <base> --version 0.2.0 --sha256 <a x 64> --repository acme/factotum` runs
- **THEN** it exits 0 and writes `<dir>/factotum@0.2.0.rb`
- **AND** the file starts with `class FactotumAT020 < Formula`, contains `keg_only :versioned_formula` where the `conflicts_with` line was, contains no `conflicts_with`, names `https://github.com/acme/factotum/releases/download/v0.2.0/factotum-0.2.0.tar.gz` and the checksum, and keeps the `install` block unchanged.

#### Scenario: A beta versioned formula is generated

- **GIVEN** a beta base formula with class `FactotumBeta` and one `conflicts_with "factotum", ...` line
- **WHEN** the versioned text is generated for `0.2.0-beta.6`
- **THEN** its class line is `class FactotumAT020Beta6 < Formula`
- **AND** its url ends in `/v0.2.0-beta.6/factotum-0.2.0-beta.6.tar.gz`.

#### Scenario: A base without conflicts_with fails

- **GIVEN** a base formula with no `conflicts_with` line
- **WHEN** the versioned text is generated for `0.2.0`
- **THEN** it raises an error that names `conflicts_with`.

#### Scenario: A file name that does not match the version fails

- **WHEN** `scripts/update_homebrew_formula.py --versioned --formula <dir>/factotum@0.1.0.rb --base <base> --version 0.2.0 --sha256 <a x 64> --repository acme/factotum` runs
- **THEN** it exits non-zero, its stderr contains `factotum@0.2.0.rb`, and no file is written.

### Requirement: A versioned formula is never rewritten

Writing a versioned formula whose file already exists MUST leave it untouched: when its content equals the generated text the write succeeds as a no-op, otherwise it MUST exit non-zero and name the file. A versioned formula already on the tap's `main` MUST NOT be selected again, and the merge step MUST fail, leaving the pull request open, when a versioned file it adds already exists on the tap's `main`.

#### Scenario: Writing over an identical file is a no-op

- **GIVEN** `<dir>/factotum@0.2.0.rb` written by the versioned write for `0.2.0` with checksum `a` x 64
- **WHEN** the same write runs again
- **THEN** it exits 0 and the file content is unchanged.

#### Scenario: Writing over a different file fails

- **GIVEN** `<dir>/factotum@0.2.0.rb` holding other content
- **WHEN** the versioned write for `0.2.0` runs
- **THEN** it exits non-zero, its stderr contains `factotum@0.2.0.rb`, and the file content is unchanged.

#### Scenario: The merge step refuses a versioned file already on main

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** for each versioned file it checks whether `origin/main:Formula/factotum@<version>.rb` exists, and when it does it emits an `::error::` naming the pull request and exits 1 before `gh pr merge`.

### Requirement: Missing versioned formulae are selected for every published release

The missing-versions selection MUST print one `<version>:<sha256>` line per published release whose `factotum@<version>.rb` is not in the given tap folder: the current release first with its computed checksum, then the others once each with their recorded digest. Other tags MUST be ignored, and a release without a usable digest MUST be skipped with a stderr warning naming its tag.

#### Scenario: The current release comes first with its computed checksum

- **GIVEN** an empty tap directory and input lines `v0.2.0 sha256:<c x 64>` and `v0.1.0 sha256:<b x 64>`
- **WHEN** `scripts/update_homebrew_formula.py --missing-versions 0.2.0 <a x 64> --tap <dir>` runs
- **THEN** it prints exactly `0.2.0:<a x 64>` then `0.1.0:<b x 64>`.

#### Scenario: A version already in the tap is not printed

- **GIVEN** a tap directory holding `factotum@0.1.0.rb` and input line `v0.1.0 sha256:<b x 64>`
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it prints exactly `0.2.0:<a x 64>`.

#### Scenario: The current release already in the tap is not printed

- **GIVEN** a tap directory holding `factotum@0.2.0.rb` and empty input
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it exits 0 and prints nothing.

#### Scenario: A release without a digest is skipped with a warning

- **GIVEN** an empty tap directory and input lines `v0.1.0` (no digest) and `v0.0.1 sha256:<d x 64>`
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it prints exactly `0.2.0:<a x 64>` then `0.0.1:<d x 64>`
- **AND** its stderr contains `v0.1.0`.

#### Scenario: Other tags are ignored

- **GIVEN** an empty tap directory and input lines `v0.2.0-rc.1 sha256:<b x 64>` and `docs-site sha256:<b x 64>`
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it prints exactly `0.2.0:<a x 64>`.

### Requirement: The homebrew job adds every missing versioned formula

Before "Select formulas to update", the `homebrew` job MUST run "Select versioned formulas to add" (`id: versioned`), which feeds every published release and its asset digest to the missing-versions selection over `Formula/`; a failed release listing MUST only warn. The pull request step MUST write each selected versioned formula into `Formula/` from the tap's `origin/main` channel formula.

#### Scenario: The versioned selection step reads every release page

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** the "Select versioned formulas to add" step is read
- **THEN** it has `id: versioned`, comes after "Move the formulas into Formula/" and before "Select formulas to update", and has no `if:`
- **AND** it calls `gh api --paginate` on `repos/${GITHUB_REPOSITORY}/releases` with `GH_TOKEN: ${{ github.token }}`, skips drafts, and pipes to `--missing-versions "$VERSION" "$SHA256" --tap homebrew-tap/Formula`
- **AND** it writes `list=` to `$GITHUB_OUTPUT`.

#### Scenario: A failed release listing only warns

- **GIVEN** the "Select versioned formulas to add" step
- **WHEN** it is read
- **THEN** a failing `gh api` call leads to a `::warning::` that is not followed by `exit 1`, and the selection still runs.

#### Scenario: The pull request step writes versioned files into Formula/

- **GIVEN** the "Open Homebrew formula pull request" step
- **WHEN** it is read
- **THEN** it reads `VERSIONED: ${{ steps.versioned.outputs.list }}`
- **AND** it runs `--versioned --formula "Formula/factotum@$version.rb"` with a `--base` read by `git show` from `origin/main`, before `git add -A Formula Aliases`.

### Requirement: Versioned formulae in the tap pull request are verified

A versioned formula in the tap pull request MUST pass verification only when it is named `factotum@<version>.rb` and equals, byte for byte, the text generated from the tap's `main` channel formula for that version and checksum; otherwise verification MUST fail naming the mismatch. The merge step MUST verify every selected versioned file before the merge.

#### Scenario: A generated versioned formula verifies

- **GIVEN** `factotum@0.2.0.rb` written by the versioned write for `0.2.0`, checksum `a` x 64, `acme/factotum`, from base `<base>`
- **WHEN** `scripts/update_homebrew_formula.py --verify --versioned --formula <path> --base <base> --version 0.2.0 --sha256 <a x 64> --repository acme/factotum` runs
- **THEN** it exits 0.

#### Scenario: A versioned formula with a wrong checksum fails

- **GIVEN** the same file
- **WHEN** verification runs with checksum `c` x 64
- **THEN** it exits non-zero and its stderr contains `sha256` and the path.

#### Scenario: A versioned formula with an extra line fails

- **GIVEN** the same file with `  depends_on "curl"` added
- **WHEN** verification runs with checksum `a` x 64
- **THEN** it exits non-zero and its stderr contains `formula`.

#### Scenario: A versioned formula under another version's name fails

- **GIVEN** the same content saved as `factotum@0.1.0.rb`
- **WHEN** verification runs with version `0.2.0`
- **THEN** it exits non-zero and its stderr contains `name`.

#### Scenario: The merge step verifies each versioned file

- **GIVEN** the "Verify and merge the Homebrew pull request" step
- **WHEN** it is read
- **THEN** it reads `VERSIONED: ${{ steps.versioned.outputs.list }}`, passes each `Formula/factotum@<version>.rb` and `Aliases/fct-beta` to `--check-files` with the `Formula/` targets, and runs `--verify --versioned` for each versioned file before `gh pr merge`
- **AND** its `if:` is `(steps.targets.outputs.list != '' || steps.versioned.outputs.list != '') && steps.pr.outputs.skipped != 'true'`.

### Requirement: Install docs describe specific versions and fct on beta

`docs/install.md` MUST say how to install, run and link a specific stable or beta version, that versioned formulae are keg-only, and that `fct-beta` installs the beta formula. `docs/release.md` MUST say the formulae live in the tap's `Formula/`, each release adds its versioned formula, missing versions are backfilled, and a versioned formula is never rewritten. `README.md` MUST mention installing a specific version.

#### Scenario: Install docs cover a specific version and fct-beta

- **WHEN** `docs/install.md` is read
- **THEN** it contains `factotum@`, `keg-only`, `brew --prefix`, `brew link --force` and `fct-beta`.

#### Scenario: Release docs cover the folder, versioned formulae and backfill

- **WHEN** `docs/release.md` is read
- **THEN** it contains `Formula/`, `factotum@<version>.rb`, `keg_only :versioned_formula`, `backfill`, `never rewritten` and `Aliases/fct-beta`.

#### Scenario: The readme mentions specific versions

- **WHEN** `README.md` is read
- **THEN** it contains `factotum@`.

### Requirement: The merge step checks the alias links

Before `gh pr merge`, the "Verify and merge the Homebrew pull request" step MUST check, in the pull request head commit, that `Aliases/fct` is a symlink to `../Formula/factotum.rb` and `Aliases/fct-beta` is a symlink to `../Formula/factotum-beta.rb`. When either is missing, is not a symlink, or points elsewhere, the step MUST fail with an error naming the pull request and the alias, and leave the pull request open.

#### Scenario: The alias check runs before the merge

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it reads `Aliases/fct` and `Aliases/fct-beta` from `$HEAD_SHA`, requires git mode `120000` for each, and compares their targets with `../Formula/factotum.rb` and `../Formula/factotum-beta.rb`
- **AND** that check appears before `gh pr merge`.

#### Scenario: A wrong alias names the pull request and exits

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** the `::error::` lines of the alias check are read
- **THEN** each names the tap pull request with `$url`, names the alias, and is followed by `exit 1` on the same line.

### Requirement: A failed tap commit or push reports an error

In the "Open Homebrew formula pull request" step, a failing `git commit` or `git push` MUST stop the job with an `::error::` line naming the tap branch.

#### Scenario: Commit and push failures are reported

- **GIVEN** the "Open Homebrew formula pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** `git commit -m "factotum $VERSION"` and `git push --set-upstream origin "$branch"` each sit in an `if !` test whose branch prints an `::error::` line containing `$branch` and then runs `exit 1`.

### Requirement: The release workflow names the tap literally

The release workflow MUST name the Homebrew tap as `antch57/homebrew-tap` and MUST NOT derive it from `github.repository_owner`.

#### Scenario: The tap is written out

- **WHEN** `.github/workflows/release.yml` is read
- **THEN** it contains `antch57/homebrew-tap` and does not contain `github.repository_owner`.

### Requirement: The repository carries no one-off ruleset script

The repository MUST NOT carry `scripts/branch-protection.sh`, and no workflow, `Makefile` or release doc MUST name it. The branch rulesets live in the repository's GitHub settings; the release docs describe them without pointing at a script.

#### Scenario: The script and its references are gone

- **WHEN** the repository tree, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `Makefile` and `docs/release.md` are read
- **THEN** `scripts/branch-protection.sh` does not exist and none of those files contains `branch-protection`.
