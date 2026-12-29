# client-status-line Specification

## Purpose

Shows which client a Factotum lead session belongs to in the Claude Code status line at the bottom of the screen, so sessions for different clients can be told apart at a glance, while never replacing a status line the user set up themselves.

## Requirements

### Requirement: Launch settings show the client in the status line

When the `status_line` setting is on (the default) and neither the client's own Claude settings nor the user's Claude settings (`~/.claude/settings.json`) set a `statusLine` object (a `null` or other non-object value counts as not set), the Claude settings Factotum writes for a launch MUST contain a `statusLine` object with `type` `command`. Its `command`, run by `sh` with any JSON on stdin, MUST print exactly `factotum: <client>` and a newline and exit 0, without needing Factotum, Python or any file.

#### Scenario: The status line names the client

- **GIVEN** a client `acme` with no Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` has `type` `command`
- **AND** running its `command` with `sh -c`, given `{"model": {"display_name": "Opus"}}` on stdin, prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Each client sees its own name

- **GIVEN** clients `acme` and `beta-2.dev`, neither with Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for each are written
- **THEN** the `acme` status line command prints `factotum: acme\n`
- **AND** the `beta-2.dev` status line command prints `factotum: beta-2.dev\n`.

#### Scenario: The command runs without Factotum on PATH

- **GIVEN** a client `acme` with no Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for `acme` are written and their status line `command` is run by `/bin/sh -c` with `PATH` set to `/usr/bin:/bin` and an empty `HOME`
- **THEN** it prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Unreadable user settings do not stop the launch

- **GIVEN** a client `acme` with no Claude settings of its own, and a user Claude settings file holding `not json`
- **WHEN** the launch settings for `acme` are written
- **THEN** no error is raised and their status line command prints `factotum: acme\n`.

### Requirement: A client's own status line is kept

When the client's own Claude settings set a `statusLine` object, the launch settings MUST carry that value unchanged, Factotum MUST NOT add its own, and nothing is printed about it.

#### Scenario: The client's status line wins quietly

- **GIVEN** client `acme`'s own Claude settings are `{"statusLine": {"type": "command", "command": "echo mine", "padding": 2}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` equals `{"type": "command", "command": "echo mine", "padding": 2}`
- **AND** nothing is written to stderr.

### Requirement: Factotum steps aside for the user's status line

When `status_line` is on, the user's Claude settings set a `statusLine` object and the client's own do not, the launch settings MUST NOT contain a `statusLine` key, so Claude Code shows the user's line. Factotum MUST print one line to stderr, once per launch: `note: keeping your Claude Code status line; factotum: <client> is not shown`.

#### Scenario: The user's status line is not overridden

- **GIVEN** a client `acme` with no Claude settings of its own, and user Claude settings `{"statusLine": {"type": "command", "command": "echo global"}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** they have no `statusLine` key.

#### Scenario: Stepping aside prints one short note

- **GIVEN** a client `acme` with no Claude settings of its own, and user Claude settings `{"statusLine": {"type": "command", "command": "echo global"}}`
- **WHEN** the launch settings for `acme` are written twice in one run
- **THEN** stderr holds exactly one line, `note: keeping your Claude Code status line; factotum: acme is not shown`.

### Requirement: The status_line setting turns the feature off

`status_line` MUST be a Factotum setting that either the global or the client settings file may set, with the client value winning. Its built-in default is `true`. When it is `false`, the launch settings MUST NOT gain a `statusLine` from Factotum, and Factotum MUST print nothing about the status line. Any value the client's own Claude settings set for `statusLine` is still copied as it is.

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

- **GIVEN** the global Factotum settings are `{"status_line": false}`, client `acme`'s are `{"status_line": true}`, and neither `acme` nor the user has Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** their status line command prints `factotum: acme\n`.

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

The status line MUST be written into the launch settings at every launch. Neither the client's own Claude settings file nor the user's MUST be changed. Writing the launch settings again MUST give the same `statusLine`.

#### Scenario: The client's file gains no status line

- **GIVEN** client `acme`'s own Claude settings are `{"theme": "dark"}`, and no user Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** the launch settings have a `statusLine` and keep `theme` `dark`
- **AND** the client's own Claude settings file still reads `{"theme": "dark"}`.

#### Scenario: A second launch gives the same status line

- **GIVEN** a client `acme` with no Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for `acme` are written twice
- **THEN** the `statusLine` after the second write equals the one after the first.

### Requirement: The status line shows in Claude Code

A lead started with `factotum <client>` MUST show `factotum: <client>` in the Claude Code status line, at the bottom of the screen, when no status line of the user's own is set.

#### Scenario: Manual check in a real session

- **GIVEN** a scratch client `scratch` whose workspace folder is already trusted in Claude Code, and no `statusLine` in its own or the user's Claude settings
- **WHEN** a person runs `factotum scratch fresh` in a terminal
- **THEN** the line under the prompt reads `factotum: scratch`
- **AND** Claude Code shows no settings error.
