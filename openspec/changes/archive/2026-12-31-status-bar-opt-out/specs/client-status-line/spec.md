## MODIFIED Requirements

### Requirement: Launch settings show the client in the status line

When `status_line` is on (the default) and the client's own Claude settings set no `statusLine` object (a non-object counts as not set), the launch settings MUST contain a `statusLine` with `type` `command` and `refreshInterval` `10`, whatever the user's or the workspace's Claude settings hold. Its `command`, run by `sh`, MUST print `factotum: <client>` as its first row and exit 0, and MUST still print exactly that row if Python cannot run.

#### Scenario: The status line names the client

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, and no user Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` has `type` `command` and `refreshInterval` `10`
- **AND** running its `command` with `sh -c`, given `{"model": {"display_name": "Opus"}}` on stdin and `NO_COLOR=1`, prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: Each client sees its own name

- **GIVEN** clients `acme` and `beta-2.dev`, neither with Claude settings of its own or connector files, and no user Claude settings
- **WHEN** the launch settings for each are written
- **THEN** the `acme` status line command prints `factotum: acme\nno connectors\n` in the plain look
- **AND** the `beta-2.dev` status line command prints `factotum: beta-2.dev\nno connectors\n` in the plain look.

#### Scenario: The command runs without Factotum on PATH

- **GIVEN** a client `acme` with no Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for `acme` are written, the Python path in their status line `command` is replaced by one that does not exist, and the command is run by `/bin/sh -c` with `PATH` set to a folder that does not exist and an empty `HOME`
- **THEN** it prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Unreadable user settings do not stop the launch

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, and a user Claude settings file holding `not json`
- **WHEN** the launch settings for `acme` are written
- **THEN** no error is raised and their status line command prints `factotum: acme\nno connectors\n` in the plain look.

### Requirement: The status_line setting turns the feature off

`status_line` MUST be a Factotum setting that either the global or the client settings file may set, with the client value winning. Its built-in default is `true`. When it is `false`, the launch settings MUST NOT gain a `statusLine` from Factotum, no connector states are shown, and Factotum MUST print nothing about the status line. Any value the client's own Claude settings set for `statusLine` is still copied as it is.

#### Scenario: Off in the client file adds nothing

- **GIVEN** client `acme`'s Factotum settings are `{"status_line": false}`, it has no Claude settings of its own, and there are no user Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** they have no `statusLine` key
- **AND** nothing is written to stderr.

#### Scenario: Off in the global file silences the step-aside note

- **GIVEN** the global Factotum settings are `{"status_line": false}`, client `acme` has no Claude settings of its own, and the user Claude settings are `{"statusLine": {"type": "command", "command": "echo global"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** they have no `statusLine` key
- **AND** nothing is written to stderr.

#### Scenario: The client file turns it back on

- **GIVEN** the global Factotum settings are `{"status_line": false}`, client `acme`'s are `{"status_line": true}`, neither `acme` nor the user has Claude settings, and `acme` has no connector files
- **WHEN** the launch settings for `acme` are written
- **THEN** their status line command prints `factotum: acme\nno connectors\n` in the plain look.

#### Scenario: Off keeps the client's own status line

- **GIVEN** client `acme`'s Factotum settings are `{"status_line": false}` and its own Claude settings are `{"statusLine": {"type": "command", "command": "echo mine"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` equals `{"type": "command", "command": "echo mine"}`.

#### Scenario: config shows the built-in default

- **GIVEN** a client `acme` whose Factotum settings files do not set `status_line`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and its `status_line` row shows `true` with source `built-in`.

#### Scenario: config shows the client's value

- **GIVEN** client `acme`'s Factotum settings are `{"status_line": false}`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and its `status_line` row shows `false` with source `acme`.

#### Scenario: A wrong-typed value stops with one line

- **GIVEN** client `acme`'s Factotum settings are `{"status_line": "no"}`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1
- **AND** stderr is one line ending `status_line must be true or false`, with no `Traceback`.

### Requirement: The status line is regenerated without touching the client's file

The status line MUST be written into the launch settings at every launch. Factotum MUST NOT change the client's own Claude settings file, the user's Claude settings file, or the workspace's `.claude/settings.json` or `.claude/settings.local.json`. Writing the launch settings again MUST give the same `statusLine`.

#### Scenario: The client's file gains no status line

- **GIVEN** client `acme`'s own Claude settings are `{"theme": "dark"}`, and no user Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** the launch settings have a `statusLine` and keep `theme` `dark`
- **AND** the client's own Claude settings file still reads `{"theme": "dark"}`.

#### Scenario: A second launch gives the same status line

- **GIVEN** a client `acme` with no Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for `acme` are written twice
- **THEN** the `statusLine` after the second write equals the one after the first.

#### Scenario: User and workspace settings files are left byte for byte

- **GIVEN** a client `acme` with no Claude settings of its own, user Claude settings `{"statusLine": {"type": "command", "command": "echo global"}}`, a workspace `.claude/settings.json` of `{"statusLine": {"type": "command", "command": "echo project"}}` and a workspace `.claude/settings.local.json` of `{"theme": "light"}`
- **WHEN** the launch settings for `acme` are written
- **THEN** the user file and both workspace files hold exactly the bytes they held before
- **AND** no other file is created in the user's or the workspace's `.claude` folder.

## REMOVED Requirements

### Requirement: Factotum steps aside for the user's status line

**Reason**: Factotum's status line now wins in its own launches. The user's status line still shows in plain `claude` sessions, because Factotum's lives only in the per-launch settings file.

**Migration**: None (pre-release). To keep another status line inside Factotum, set `statusLine` in the client's own Claude settings, or set `status_line: false`.

## ADDED Requirements

### Requirement: Factotum's status line wins in its own launches

When `status_line` is on and the client's own Claude settings set no `statusLine` object, a `statusLine` object in the user's Claude settings (`~/.claude/settings.json`) or in the workspace's `.claude/settings.json` or `.claude/settings.local.json` MUST NOT stop Factotum from adding its own. Factotum MUST print nothing about it.

#### Scenario: A user status line does not hide Factotum's

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, and user Claude settings `{"statusLine": {"type": "command", "command": "echo global"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their status line command prints `factotum: acme\nno connectors\n` in the plain look
- **AND** nothing is written to stderr.

#### Scenario: A workspace project status line does not hide Factotum's

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, no user Claude settings, and a workspace `.claude/settings.json` of `{"statusLine": {"type": "command", "command": "echo project"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their status line command prints `factotum: acme\nno connectors\n` in the plain look
- **AND** nothing is written to stderr.

#### Scenario: A workspace local status line does not hide Factotum's

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, no user Claude settings, and a workspace `.claude/settings.local.json` of `{"statusLine": {"type": "command", "command": "echo local"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their status line command prints `factotum: acme\nno connectors\n` in the plain look
- **AND** nothing is written to stderr.

#### Scenario: The client's own status line still wins over Factotum's

- **GIVEN** client `acme`'s own Claude settings are `{"statusLine": {"type": "command", "command": "echo mine"}}`, and user Claude settings `{"statusLine": {"type": "command", "command": "echo global"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` equals `{"type": "command", "command": "echo mine"}`
- **AND** nothing is written to stderr.
