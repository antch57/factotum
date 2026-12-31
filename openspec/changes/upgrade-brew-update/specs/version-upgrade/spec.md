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
