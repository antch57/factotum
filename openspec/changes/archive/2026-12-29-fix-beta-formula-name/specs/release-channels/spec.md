# Spec Delta: release-channels

## ADDED Requirements

### Requirement: Formula names load in Homebrew

Each formula seed's file name MUST map, under Homebrew's class-name rule, to the class the seed declares. The rule: capitalize the name, upper-case the character after each `-`, `_`, `.` or space and drop the separator, replace `+` with `x`, and turn `@` into `AT` only when a digit follows. No seed named `factotum@beta.rb` may remain in the repository.

#### Scenario: The stable seed name maps to its class

- **GIVEN** `factotum.rb`
- **WHEN** Homebrew's class-name rule is applied to `factotum`
- **THEN** the result is `Factotum`
- **AND** the seed declares `class Factotum < Formula`.

#### Scenario: The beta seed name maps to its class

- **GIVEN** `factotum-beta.rb`
- **WHEN** Homebrew's class-name rule is applied to `factotum-beta`
- **THEN** the result is `FactotumBeta`
- **AND** the seed declares `class FactotumBeta < Formula`.

#### Scenario: The rule rejects the old beta name

- **WHEN** Homebrew's class-name rule is applied to `factotum@beta`
- **THEN** the result is `Factotum@beta`, which is not a valid Ruby class name
- **AND** applying it to `factotum@2` gives `FactotumAT2`.

#### Scenario: The old beta seed is gone

- **WHEN** the repository root is listed
- **THEN** `factotum@beta.rb` does not exist and `factotum-beta.rb` does.

## MODIFIED Requirements

### Requirement: Both formulas install factotum and fct from one keg

The repository MUST carry a `factotum-beta.rb` seed (class `FactotumBeta`) with the same dependencies, caveats and install body as `factotum.rb`. Each seed MUST link both `factotum` and `fct`, MUST declare `conflicts_with` the other formula, and its test MUST check that `fct --version` equals `factotum --version`. Neither seed ships in the release archives.

#### Scenario: The beta seed mirrors the stable seed

- **GIVEN** `factotum.rb` and `factotum-beta.rb`
- **WHEN** both are read
- **THEN** the beta seed declares `class FactotumBeta < Formula`
- **AND** its `depends_on` lines, `def install` body, caveats and `test do` block equal the stable seed's.

#### Scenario: Each seed links both commands

- **WHEN** either seed is read
- **THEN** it links `libexec/"bin/factotum"` as `factotum` and as `fct`.

#### Scenario: The formulas conflict with each other

- **WHEN** both seeds are read
- **THEN** `factotum.rb` declares `conflicts_with "factotum-beta"` and `factotum-beta.rb` declares `conflicts_with "factotum"`.

#### Scenario: Each formula test keeps the two commands in sync

- **WHEN** either seed's `test do` block is read
- **THEN** it asserts that `factotum --version` prints `Factotum`
- **AND** it asserts that `fct --version` prints the same output as `factotum --version`.

#### Scenario: Formula seeds are left out of the archives

- **WHEN** the package build creates the release tarball
- **THEN** neither `factotum.rb` nor `factotum-beta.rb` is inside it.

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
