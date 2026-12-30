## ADDED Requirements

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

## MODIFIED Requirements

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
