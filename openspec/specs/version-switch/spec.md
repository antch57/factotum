# version-switch Specification

## Purpose

How `factotum use` lists the installed keg-only factotum formulae and switches which version is on `PATH`.

## Requirements

### Requirement: The launcher lists the installed factotum formulae

`factotum use` with no further argument SHALL print each installed formula named `factotum`,
`factotum-beta` or `factotum@<version>`, mark the one whose `factotum` is linked into Homebrew's `bin`
folder, and exit 0. It SHALL NOT install, unlink or link anything.

#### Scenario: Listing marks the linked formula

- **WHEN** `factotum-beta` and `factotum@0.2.0-beta.7` are installed, `factotum-beta` is linked, and the
  user runs `factotum use`
- **THEN** both names are printed, only `factotum-beta` is marked as linked, the exit code is 0, and the
  only brew calls are read-only (`--prefix` and `list`)

### Requirement: A pinned version is put on PATH

`factotum use <version>` SHALL, in this order: install `antch57/tap/factotum@<version>` when that
formula is not installed, unlink the factotum formula that is linked (when one is and it is not the
target), then run `brew link --force factotum@<version>`. It SHALL print each brew command before it
runs, and before it unlinks anything print the brew commands that switch back to the previous formula.

#### Scenario: Switching to a version that is not installed

- **WHEN** `factotum-beta` is linked, `factotum@0.2.0-beta.7` is not installed, and the user runs
  `factotum use 0.2.0-beta.7`
- **THEN** brew is called with `install antch57/tap/factotum@0.2.0-beta.7`, then
  `unlink factotum-beta`, then `link --force factotum@0.2.0-beta.7`, in that order, and the exit code is 0

#### Scenario: A failed install changes nothing

- **WHEN** `factotum-beta` is linked, the install of `factotum@0.2.0-beta.7` fails, and the user runs
  `factotum use 0.2.0-beta.7`
- **THEN** no unlink or link call is made and the exit code is 1

### Requirement: The channel formulae are the way back

`factotum use stable` and `factotum use beta` SHALL target `factotum` and `factotum-beta`. When the
target is installed, the command SHALL unlink the linked factotum formula and run `brew link <target>`;
when it is not installed, it SHALL unlink the linked factotum formula and run
`brew install antch57/tap/<target>`.

#### Scenario: Going back to beta from a pinned version

- **WHEN** `factotum@0.2.0-beta.7` is linked, `factotum-beta` is installed, and the user runs
  `factotum use beta`
- **THEN** brew is called with `unlink factotum@0.2.0-beta.7`, then `link factotum-beta`, and the exit
  code is 0

### Requirement: A failed link restores the previous formula

When the link of the target fails after another factotum formula was unlinked, the command SHALL link the
previous formula again (with `--force` when it is a `factotum@<version>` formula), report the failure, and
exit 1.

#### Scenario: Link failure relinks the previous formula

- **WHEN** `factotum-beta` is linked, `factotum@0.2.0-beta.7` is installed, `brew link --force
  factotum@0.2.0-beta.7` fails, and the user runs `factotum use 0.2.0-beta.7`
- **THEN** the last brew call is `link factotum-beta` and the exit code is 1

### Requirement: Only validated targets reach brew

The command SHALL accept as a target only `stable`, `beta`, or a version that fully matches the release
version pattern (`X.Y.Z` or `X.Y.Z-beta.N`, no leading zeros). Any other target, or more than one
argument, SHALL exit 2 with a usage message and no brew call. Brew SHALL always be called with an
argument list, never through a shell. When `brew` is not on `PATH`, the command SHALL exit 1 naming
Homebrew, with no other effect.

#### Scenario: An invalid version is refused before brew runs

- **WHEN** the user runs `factotum use "0.2.0;rm -rf ~"`
- **THEN** the exit code is 2 and brew is never called

#### Scenario: Missing Homebrew is reported

- **WHEN** `brew` is not on `PATH` and the user runs `factotum use beta`
- **THEN** the exit code is 1 and the message names Homebrew

### Requirement: Selecting the linked formula is a no-op

When the target is already the linked factotum formula, the command SHALL say so and exit 0 without
installing, unlinking or linking.

#### Scenario: Already on the requested version

- **WHEN** `factotum@0.2.0-beta.7` is linked and the user runs `factotum use 0.2.0-beta.7`
- **THEN** the exit code is 0 and no install, unlink or link call is made

### Requirement: `use` is a reserved name

`use` SHALL be a reserved name, so `factotum client --new use` is refused and `factotum use` never starts
a client.

#### Scenario: A client named use cannot be created

- **WHEN** the user runs `factotum client --new use`
- **THEN** the command fails and no `use` client folder is created

### Requirement: The install docs explain keg-only formulae and switching

`docs/install.md` SHALL explain that `factotum@<version>` formulae are keg-only and never linked by
Homebrew on install, show `factotum use <version>` and `factotum use stable` / `factotum use beta`, and
say that versions released before `use` existed need the printed brew commands to switch back.
`docs/reference/commands.md` and `README.md` SHALL name `factotum use`.

#### Scenario: The docs name the switch command

- **WHEN** the versioned formula docs test reads `docs/install.md`, `docs/reference/commands.md` and
  `README.md`
- **THEN** each contains `factotum use`, and `docs/install.md` also contains `keg-only` and
  `factotum use beta`
