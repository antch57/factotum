## MODIFIED Requirements

### Requirement: The tap owns every formula

The repository MUST NOT carry a Homebrew formula file. `antch57/homebrew-tap` holds the only copies of `factotum.rb` and `factotum-beta.rb`, and the `homebrew` job only updates them in place: it MUST NOT copy any formula into the tap, and its update, pull request, merge and cleanup steps read the list chosen by "Select formulas to update".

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
- **THEN** `TARGETS: ${{ steps.targets.outputs.list }}` appears exactly four times: in the update, pull request, merge and cleanup steps.

## ADDED Requirements

### Requirement: The tap job fails clearly without the tap token

The first step of the `homebrew` job MUST fail with an error that names `HOMEBREW_TAP_TOKEN` when that secret is empty, before any download or tap checkout. The job MUST NOT fall back to any other token for the tap.

#### Scenario: The token guard is the first step and names the secret

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its first step is read
- **THEN** it exits non-zero when `HOMEBREW_TAP_TOKEN` is empty
- **AND** its error message contains `HOMEBREW_TAP_TOKEN is not set`.

#### Scenario: The tap is only reached with the tap token

- **GIVEN** the steps of the `homebrew` job in `.github/workflows/release.yml` from the tap checkout on
- **WHEN** every `token:` and `GH_TOKEN:` value in them is read
- **THEN** each is `${{ secrets.HOMEBREW_TAP_TOKEN }}`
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

A tap pull request MUST pass the file check only when it changes at least one file and every changed file is one of the selected targets or `Aliases/fct`. The check MUST exit non-zero and name each other file.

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

When selecting targets, a formula whose tap copy already holds a strictly newer version than the release MUST be dropped, with a warning on stderr naming the formula and both versions. A formula at the same version MUST still be selected, so a rerun stays possible. A stable release keeps its existing rule for the beta formula. When no target is left, the "Select formulas to update" step MUST emit a `::warning::` and every later tap step MUST be skipped, so the tap is not changed.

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
- **THEN** the "Select formulas to update" call passes `--stable-formula homebrew-tap/factotum.rb` and the workflow still contains `--targets` exactly once
- **AND** the step emits a `::warning::` containing `newer` when the list is empty
- **AND** every step after it has an `if:` containing `steps.targets.outputs.list != ''`.

### Requirement: Release docs describe the automatic tap merge

`docs/release.md` MUST say that the `homebrew` job verifies and merges the tap pull request itself, what it checks, that a failed check fails the job and leaves the pull request open for a person, that superseded pull requests are closed and their branches deleted, that tap updates run one at a time and never move a formula back to an older version, and that a missing `HOMEBREW_TAP_TOKEN` fails the job.

#### Scenario: The release docs cover the merge, checks and cleanup

- **WHEN** `docs/release.md` is read
- **THEN** it contains `--match-head-commit`, `digest`, `superseded`, `left open`, `concurrency`, `older version` and `HOMEBREW_TAP_TOKEN is not set`
- **AND** it does not contain `once the tap pull request is merged`.
