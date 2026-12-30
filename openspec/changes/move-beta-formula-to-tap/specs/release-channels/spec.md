# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
