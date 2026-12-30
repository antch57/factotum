## MODIFIED Requirements

### Requirement: The look is themed or plain

The status line MUST use the plain look when the resolved `visuals` setting is `false`, when the `NO_COLOR` environment variable is set to a non-empty value, when the client name is not valid, or when the settings cannot be resolved. Otherwise it MUST use the themed look, whether or not the client folder exists. Requirements of `client-status-line` that give exact rows describe the plain look.

#### Scenario: Themed by default

- **GIVEN** client `acme` with no Factotum settings files, no connectors, no active change, and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its output contains `\x1b[`
- **AND** with escape sequences removed it reads exactly ` factotum  acme\nno connectors\n`.

#### Scenario: visuals false gives the plain look

- **GIVEN** client `acme`'s Factotum settings are `{"visuals": false}`, it has no connectors and no active change, and `NO_COLOR` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: NO_COLOR gives the plain look

- **GIVEN** client `acme` with no Factotum settings files, no connectors and no active change
- **WHEN** the status line runs with `NO_COLOR=1`
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: An empty NO_COLOR is ignored

- **GIVEN** client `acme` with no Factotum settings files, no connectors and no active change
- **WHEN** the status line runs with `NO_COLOR` set to the empty string
- **THEN** its output contains `\x1b[`.

#### Scenario: Unreadable settings give the plain look

- **GIVEN** client `acme`'s Factotum settings file holds `{not json`, and it has no connectors
- **WHEN** the status line runs with `NO_COLOR` not set
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: The global file turns it off, the client file back on

- **GIVEN** the global Factotum settings are `{"visuals": false}`, client `acme`'s are `{"visuals": true}`, it has no connectors and no active change, and `NO_COLOR` is not set
- **WHEN** the status line runs
- **THEN** its output contains `\x1b[`.

#### Scenario: A client with no folder gets the badge

- **GIVEN** no client folder for `ghost`, no global Factotum settings file, and `NO_COLOR` not set
- **WHEN** `factotum status-line ghost` runs
- **THEN** it prints exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253mghost\x1b[0m\n`, starts no subprocess and exits 0.

#### Scenario: An invalid client name stays plain

- **GIVEN** `NO_COLOR` not set
- **WHEN** `factotum status-line "bad name"` runs
- **THEN** it prints exactly `factotum: bad name\n` and exits 0.
