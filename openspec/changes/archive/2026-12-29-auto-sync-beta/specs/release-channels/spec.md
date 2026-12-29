## MODIFIED Requirements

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

## ADDED Requirements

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
