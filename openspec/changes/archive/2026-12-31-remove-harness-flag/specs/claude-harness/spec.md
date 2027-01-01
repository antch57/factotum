## ADDED Requirements

### Requirement: Claude Code is the only harness

Factotum MUST always launch Claude Code and MUST offer no way to pick another harness: no `--harness` flag, no `harness` setting, no `harness` row in `config`, and no `harness` command. Neither `--help` nor the usage line MUST mention `--harness`.

#### Scenario: Help does not mention a harness flag

- **WHEN** `factotum.py --help` runs
- **THEN** it exits 0 and stdout does not contain `--harness`.

#### Scenario: Config shows no harness row

- **GIVEN** a client `acme` with no settings files
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and stdout has no row whose key is `harness`.

#### Scenario: There is no harness command

- **GIVEN** a client `acme`
- **WHEN** `factotum.py harness acme` runs
- **THEN** it prints the usage line to stderr and exits 2
- **AND** the usage line does not contain `--harness`.

## REMOVED Requirements

### Requirement: The harness setting accepts only claude

**Reason**: Claude Code is the only harness, so the `harness` setting and its `--harness` flag offered a choice with one option. Replaced by "Claude Code is the only harness".

**Migration**: None; pre-release, the flag and the setting are gone.
