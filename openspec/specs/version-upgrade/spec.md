# version-upgrade Specification

## Purpose

The `factotum upgrade` (and `fct upgrade`) command: one verb that runs `brew upgrade` for the installed channel's formula, stable by default or beta with `--beta`, without installing a missing channel.

## Requirements

### Requirement: Upgrade runs brew upgrade for the stable formula only

`factotum upgrade` with no argument SHALL run `brew upgrade factotum` (bare name) and no other upgrade. It SHALL NOT upgrade `factotum-beta` or any `factotum@<version>` formula, SHALL NOT unlink or link anything, SHALL print the brew command before it runs, and SHALL exit 0 when that command succeeds (including when nothing newer exists).

#### Scenario: Only stable is upgraded

- **WHEN** `factotum`, `factotum-beta` and `factotum@0.2.0` are installed and the user runs `factotum upgrade`
- **THEN** the only upgrade call is `upgrade factotum`, no call names `factotum-beta` or `factotum@0.2.0`, and the exit code is 0

### Requirement: The beta flag upgrades only the beta formula

`factotum upgrade --beta` SHALL run `brew upgrade factotum-beta` and no other upgrade. It SHALL NOT upgrade `factotum` or any `factotum@<version>` formula, and SHALL NOT unlink or link anything.

#### Scenario: Only beta is upgraded

- **WHEN** `factotum`, `factotum-beta` and `factotum@0.2.0` are installed and the user runs `factotum upgrade --beta`
- **THEN** the only upgrade call is `upgrade factotum-beta` and the exit code is 0

### Requirement: A missing channel formula is reported, not installed

When the selected formula is not installed (`factotum` with no flag, `factotum-beta` with `--beta`), `factotum upgrade` SHALL exit 1 with a message giving the `brew install antch57/tap/<formula>` command, and SHALL make no upgrade, install, unlink or link call.

#### Scenario: Stable is not installed

- **WHEN** only `factotum-beta` is installed and the user runs `factotum upgrade`
- **THEN** the exit code is 1, stderr contains `brew install antch57/tap/factotum`, and no state-changing brew call is made

#### Scenario: Beta is not installed

- **WHEN** only `factotum` is installed and the user runs `factotum upgrade --beta`
- **THEN** the exit code is 1, stderr contains `brew install antch57/tap/factotum-beta`, and no state-changing brew call is made

### Requirement: A failed upgrade fails the command

When the `brew upgrade` call exits non-zero, `factotum upgrade` SHALL report which formula failed on stderr and exit 1.

#### Scenario: The beta upgrade fails

- **WHEN** `factotum-beta` is installed, `brew upgrade factotum-beta` exits 1, and the user runs `factotum upgrade --beta`
- **THEN** stderr names `factotum-beta` and the exit code is 1

### Requirement: Arguments are checked before brew runs

`factotum upgrade` SHALL accept no argument or exactly `--beta`. Any other argument, or more than one, SHALL exit 2 with a usage message and no brew call. When `brew` is not on `PATH`, it SHALL exit 1 naming Homebrew, with no other effect. Brew SHALL be called with an argument list, never through a shell.

#### Scenario: A bad argument is refused

- **WHEN** the user runs `factotum upgrade --stable`
- **THEN** the exit code is 2 and brew is never called

#### Scenario: Missing Homebrew is reported

- **WHEN** `brew` is not on `PATH` and the user runs `factotum upgrade --beta`
- **THEN** the exit code is 1 and the message names Homebrew

### Requirement: `upgrade` is a reserved name

`upgrade` SHALL be a reserved name, so ``factotum client --new upgrade`` is refused and the word never starts a client.

#### Scenario: A client named upgrade cannot be created

- **WHEN** the user runs `factotum client --new upgrade`
- **THEN** the command fails and no `upgrade` client folder is created

### Requirement: The docs name the upgrade command

`docs/install.md`, `docs/reference/commands.md` and `README.md` SHALL name `factotum upgrade` and `factotum upgrade --beta`, and `docs/install.md` SHALL keep the plain `brew upgrade` commands as the fallback for versions released before `upgrade` existed.

#### Scenario: The docs name the upgrade command

- **WHEN** the versioned formula docs test reads `docs/install.md`, `docs/reference/commands.md` and `README.md`
- **THEN** each contains `factotum upgrade` and `factotum upgrade --beta`, and `docs/install.md` also contains `brew upgrade antch57/tap/factotum-beta`

### Requirement: Homebrew is refreshed before the upgrade

Once the selected formula is known to be installed, `factotum upgrade` SHALL run `brew update` before
`brew upgrade`. When `brew update` fails it SHALL say so on stderr, exit 1 and SHALL NOT upgrade.

#### Scenario: Update runs first

- **WHEN** the user runs `factotum upgrade --beta` with `factotum-beta` installed
- **THEN** brew is called with `update` and then `upgrade factotum-beta`

#### Scenario: A failed update stops the upgrade

- **WHEN** `brew update` exits non-zero
- **THEN** the exit code is 1, stderr names `brew update`, and no upgrade is run
