## ADDED Requirements

### Requirement: Homebrew is refreshed before the upgrade

Once the selected formula is known to be installed, `factotum upgrade` SHALL run `brew update` before
`brew upgrade`. When `brew update` fails it SHALL say so on stderr, exit 1 and SHALL NOT upgrade.

#### Scenario: Update runs first

- **WHEN** the user runs `factotum upgrade --beta` with `factotum-beta` installed
- **THEN** brew is called with `update` and then `upgrade factotum-beta`

#### Scenario: A failed update stops the upgrade

- **WHEN** `brew update` exits non-zero
- **THEN** the exit code is 1, stderr names `brew update`, and no upgrade is run

## MODIFIED Requirements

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
