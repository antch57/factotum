## ADDED Requirements

### Requirement: The themed look says when there are no connectors

When the plain look would print the `no connectors` row, the themed look MUST print it on its own row right after the badge row, in the muted color (`\x1b[38;2;169;159;201mno connectors\x1b[0m`), with no glyph. It MUST never share the badge row. With a usable `COLUMNS` it MUST be left-padded to `COLUMNS - 4` visible characters, or cut as any themed row when it does not fit. The plan row, when there is one, MUST follow it unchanged.

#### Scenario: The muted row under the badge

- **GIVEN** client `acme` with no connectors, no active change, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it prints exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m\n\x1b[38;2;169;159;201mno connectors\x1b[0m\n`.

#### Scenario: Right-aligned on its own row when wide

- **GIVEN** client `acme` with no connectors, no active change, `COLUMNS` `80` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it prints two rows
- **AND** the first row is exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m`
- **AND** the second row is 63 spaces followed by `\x1b[38;2;169;159;201mno connectors\x1b[0m`.

#### Scenario: Cut cleanly when too narrow

- **GIVEN** client `acme` with no connectors, no active change, `COLUMNS` `15` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its second row with escapes removed is exactly `no connect…`
- **AND** it ends with `\x1b[0m` and every `\x1b` in it starts a match of `\x1b\[[0-9;]*m`.

#### Scenario: The plan row comes after it

- **GIVEN** client `acme` with no connectors, the active change `c`'s `tasks.md` holds `- [x] 1.1 A`, `- [x] 1.2 B`, `- [ ] 1.3 C` and `- [ ] 1.4 D`, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its rows with escapes removed are exactly ` factotum  acme`, `no connectors` and `plan c █████░░░░░ 2/4`.

#### Scenario: No themed row for a client whose connector names cannot be read

- **GIVEN** client `acme` with no active change, `NO_COLOR` not set, and reading its connector names made to raise for the test
- **WHEN** the status line runs
- **THEN** it prints exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m\n`.

## MODIFIED Requirements

### Requirement: The look is themed or plain

The status line MUST use the plain look when the resolved `visuals` setting is `false`, when the `NO_COLOR` environment variable is set to a non-empty value, when the client name is not valid or has no client folder, or when the settings cannot be resolved. Otherwise it MUST use the themed look. Requirements of `client-status-line` that give exact rows describe the plain look.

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

### Requirement: The switch takes effect at the next refresh

`visuals` MUST be read each time the status line runs, so a changed value shows at the next refresh with no relaunch. `visuals` MUST NOT change the launch settings: the written `statusLine` MUST be the same for `true` and `false`.

#### Scenario: Turning it off between two runs

- **GIVEN** client `acme` with no connectors, no active change, `NO_COLOR` not set, and Factotum settings `{"visuals": true}`
- **WHEN** the status line runs, then the client's settings are changed to `{"visuals": false}`, then the status line runs again
- **THEN** the first output contains `\x1b[`
- **AND** the second output is exactly `factotum: acme\nno connectors\n`.

#### Scenario: Same launch settings either way

- **GIVEN** a client `acme` with no Claude settings of its own and no user Claude settings
- **WHEN** the launch settings are written once with `{"visuals": true}` and once with `{"visuals": false}` as `acme`'s Factotum settings
- **THEN** both have the same `statusLine`.

### Requirement: The client badge

The themed first row MUST start with the badge: ` factotum ` in bold white on the brand purple (`\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m`), one space, then the client name in bold heading lavender (`\x1b[1;38;2;196;181;253m<client>\x1b[0m`). With no connectors the first row MUST be exactly the badge and the client name.

#### Scenario: The badge bytes

- **GIVEN** client `acme` with no connectors, no active change and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its first row is exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m`.

### Requirement: The themed look never breaks the status line

Building the themed look MUST NOT start any process, write any file or read any file beyond what the plain look reads. Any error while building it MUST fall back to the plain look for that run, and the status line MUST still exit 0.

#### Scenario: No process for the look

- **GIVEN** client `acme` with connector `jira`, a cache checked 10 seconds ago saying `ok`, an active change with an unticked box, and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it exits 0 and starts no subprocess.

#### Scenario: A failure while theming falls back to plain

- **GIVEN** client `acme` with no connectors and no active change, `NO_COLOR` not set, and the themed row builder made to raise for the test
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.
