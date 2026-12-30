## REMOVED Requirements

### Requirement: Two settings files are the only sources

**Reason**: Replaced by the same requirement without the `AGENTDECK_HARNESS` scenario, which named a variable from AgentDeck and had no test or code behind it.

**Migration**: None. The rule is unchanged; see the ADDED requirement "Settings come only from two files".

## ADDED Requirements

### Requirement: Settings come only from two files

Factotum MUST read settings from exactly two JSON files: the global settings file in the Factotum home folder, and the client settings file in `clients/<client>/` under it. A missing file MUST count as empty. No directory file, profile file, config-path flag or environment variable MUST be read as a setting.

#### Scenario: No files means built-in values

- **GIVEN** a client `acme` with no global or client settings file
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and every row shows source `built-in`.
