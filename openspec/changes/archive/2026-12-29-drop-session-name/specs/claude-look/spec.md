## ADDED Requirements

### Requirement: The launch names no session

The launch command MUST NOT carry `--name`, with the look on or off, with or without `--continue`. Claude Code then titles the session as it does any session.

#### Scenario: No name on a fresh launch

- **GIVEN** a client `acme` with empty Factotum settings and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme` with `fresh` true
- **THEN** the argv has no `--name` and no argument starting `factotum:`.

#### Scenario: No name on a continued launch

- **GIVEN** a client `acme` with empty Factotum settings, a saved chat for its workspace, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme` with `fresh` false
- **THEN** the argv holds `--continue` and has no `--name`.

### Requirement: One switch turns every look piece off

When `visuals` resolves to `false`, or `NO_COLOR` is set to a non-empty value at launch, the launch MUST add none of the theme, `--plugin-dir`, `spinnerVerbs` or `spinnerTipsOverride`, and the status line MUST show the plain look. An empty `NO_COLOR` counts as not set. There is no separate switch per piece. These pieces are read at launch, so a change applies at the next launch.

#### Scenario: Visuals false gives no theme and no plugin folder

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings have no `theme` key and the argv has no `--plugin-dir`.

#### Scenario: Visuals false gives no spinner verbs or tips

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** they have no `spinnerVerbs` and no `spinnerTipsOverride` key.

#### Scenario: Visuals false gives the plain status line

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no connectors, no active change, and `NO_COLOR` not set
- **WHEN** `factotum status-line acme` runs
- **THEN** it prints exactly `factotum: acme` and a newline.

#### Scenario: NO_COLOR turns every launch piece off

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings anywhere, and `NO_COLOR` set to `1`
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings have no `theme`, `spinnerVerbs` or `spinnerTipsOverride` key, and the argv has no `--plugin-dir`.

#### Scenario: An empty NO_COLOR keeps the look

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings anywhere, and `NO_COLOR` set to the empty string
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `theme`, `spinnerVerbs` and `spinnerTipsOverride`, and the argv holds `--plugin-dir`.

#### Scenario: Client true beats global false

- **GIVEN** global Factotum settings holding `{"visuals": false}`, a client `acme` whose Factotum settings hold `{"visuals": true}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `theme` and the argv holds `--plugin-dir`.

#### Scenario: The status line still works with the look off

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** they still hold Factotum's `statusLine` and its `PreToolUse` hook.

## REMOVED Requirements

### Requirement: One switch turns the whole look off

**Reason**: It lists `--name` and has a "Visuals false gives no session name" scenario; replaced by "One switch turns every look piece off", the same switch without `--name`.
**Migration**: None; `visuals` and `NO_COLOR` work as before.

### Requirement: The session is named for the client

**Reason**: The user found `factotum:<client>` in the prompt box in the way and asked for it to go.
**Migration**: Run `/rename <name>` inside Claude Code to name a session; the status-line badge still shows the client.
