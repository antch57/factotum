## ADDED Requirements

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

## REMOVED Requirements

### Requirement: Both formulas install factotum and fct from one keg

**Reason**: The repository no longer carries a formula seed. The `fct` link, the `conflicts_with` line, the test block and archive exclusion all concerned the seed; the tap's `factotum.rb` and `factotum-beta.rb` already carry the same shape.

**Migration**: Keep the shape of both formulas in `antch57/homebrew-tap` by hand. The repository guide (`AGENTS.md`) still says `fct` is an alias in both and the two conflict.

### Requirement: Formula names load in Homebrew

**Reason**: Two of its scenarios read the seed (`factotum.rb` declares `class Factotum`, and no `factotum@beta.rb` seed remains), and a MODIFIED block cannot drop them.

**Migration**: Replaced by "Tap formula names load in Homebrew", which keeps the class-name rule and its three name checks. The ban on any formula file is now in "The tap owns every formula".

### Requirement: The beta formula lives only in the tap

**Reason**: It allowed seeding from the repository and listed the stable seed in the development layout. Both formulas now live only in the tap, and the seed step is gone.

**Migration**: Replaced by "The tap owns every formula", "A missing tap formula fails the update or is skipped by a stable release" and "The docs name no formula seed".

### Requirement: The stable formula caveats point at the setup check

**Reason**: The caveats lived in the seed. The tap's `factotum.rb` and `factotum-beta.rb` already carry the `factotum setup` line and the `2.1.295` line.

**Migration**: Edit the caveats in the tap.
