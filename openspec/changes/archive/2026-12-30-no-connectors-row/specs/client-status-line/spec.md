## ADDED Requirements

### Requirement: A client without connectors says so

When a known client (valid name, existing client folder) has no connector names from its global and client connector files together, the status line MUST print a row reading exactly `no connectors` right after the first row, aligned like the connectors row. For an unknown client, or when reading the names fails, it MUST NOT print this row. When Python cannot run, it MUST still print exactly `factotum: <client>`.

#### Scenario: No connector files gives the no connectors row

- **GIVEN** client `acme` has no connector files, no active change, and `COLUMNS` is not set
- **WHEN** the status line runs in the plain look
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: Empty or broken connector files count as none

- **GIVEN** client `acme` has no active change, `COLUMNS` is not set, and its only connector file holds, in turn, `{"mcpServers": {}}`, `{"mcpServers": []}` and `not json`
- **WHEN** the status line runs in the plain look each time
- **THEN** each time it prints exactly `factotum: acme\nno connectors\n`.

#### Scenario: A global connector means no such row

- **GIVEN** the global connector file names `jira` with recent state `ok`, client `acme` has no connector file of its own, and `COLUMNS` is not set
- **WHEN** the status line runs in the plain look
- **THEN** it prints exactly `factotum: acme\nconnectors: jira ok\n`.

#### Scenario: Right-aligned like the connectors row

- **GIVEN** client `acme` has no connectors and no active change
- **WHEN** the status line runs in the plain look once with `COLUMNS` `80`, once with `COLUMNS` `10` and once with `COLUMNS` `wide`
- **THEN** with `80` its second row is 76 characters long, ends with `no connectors` and is spaces before that
- **AND** with `10` and with `wide` its second row is exactly `no connectors`.

#### Scenario: No row for a client Factotum does not know

- **GIVEN** no client folder named `ghost` exists
- **WHEN** the status line runs for `ghost`, and again for the invalid name `bad name`
- **THEN** it prints exactly `factotum: ghost\n`, then exactly `factotum: bad name\n`, and exits 0 each time.

#### Scenario: No row when the connector names cannot be read

- **GIVEN** client `acme` with no active change, and reading its connector names made to raise for the test
- **WHEN** the status line runs in the plain look
- **THEN** it prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Manual check of a client without connectors

- **GIVEN** a client whose workspace folder is already trusted in Claude Code, with no connector files and no `statusLine` in its own or the user's Claude settings
- **WHEN** a person runs `fct <client>` in a terminal and waits up to a minute
- **THEN** the bottom of the screen shows the client row and, below it, `no connectors`
- **AND** Claude Code shows no settings error.

### Requirement: The connectors row lists names, states or none

When the client has connectors, the status line MUST print a second row: `connectors: `, up to 4 entries joined by ` · `, then ` +N more`. Each entry is a cleaned name (`A-Z a-z 0-9 . _ -`, at most 24 characters) from the `mcpServers` keys of the global and client connector files, in file order, without repeats, plus its state word when known. Nothing else from a connector entry MUST appear. A known client with no connectors MUST get `no connectors` instead.

#### Scenario: Names with their states

- **GIVEN** client `acme`'s connectors are `jira`, `datadog` and `github`, with recent states `ok`, `reauth` and `not connected`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nconnectors: jira ok · datadog reauth · github not connected\n`.

#### Scenario: More than four connectors

- **GIVEN** client `acme`'s connectors are `a`, `b`, `c`, `d`, `e` and `f`, all with recent state `ok`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its second row is exactly `connectors: a ok · b ok · c ok · d ok +2 more`.

#### Scenario: A connector without a known state shows its name alone

- **GIVEN** client `acme`'s connectors are `jira` and `slack`, with a recent state `ok` for `jira` only, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its second row is exactly `connectors: jira ok · slack`.

#### Scenario: No connectors, a no connectors row

- **GIVEN** client `acme` has no connector files, or files whose `mcpServers` is empty, not an object, or not JSON, and no active change
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n`.

#### Scenario: Odd names are cleaned and secrets never show

- **GIVEN** client `acme`'s connector file names `jira prod` with a `url` holding `token=s3cret`, `headers` holding `Bearer s3cret`, and `env` holding `s3cret`; and a cache whose states give `jira-prod` the word `ok` and also hold a name `$(touch PWNED)` with word `ok`
- **WHEN** the status line runs with no `COLUMNS`
- **THEN** its second row is exactly `connectors: jira-prod ok`
- **AND** its output does not contain `s3cret` or `PWNED`.

## REMOVED Requirements

### Requirement: The connectors row lists names and states

**Reason**: Replaced by "The connectors row lists names, states or none": its scenario "No connectors, one row" no longer holds, because a known client without connectors now prints a `no connectors` row.

**Migration**: Same rows for clients with connectors; a known client without connectors gains the `no connectors` second row.

## MODIFIED Requirements

### Requirement: Launch settings show the client in the status line

When `status_line` is on (the default) and neither the client's own nor the user's Claude settings (`~/.claude/settings.json`) set a `statusLine` object (a non-object counts as not set), the launch settings MUST contain a `statusLine` with `type` `command` and `refreshInterval` `10`. Its `command`, run by `sh`, MUST print `factotum: <client>` as its first row and exit 0, and MUST still print exactly that row if Python cannot run.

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

### Requirement: A stale cache starts one detached check

When the client has connectors, and its cache was checked 45 seconds ago or more or is missing or unreadable, and no check for that client that started less than 30 seconds ago is running, the status line MUST start one background check (`factotum.py connector-state <client>`) in its own session, detached from Claude Code, without waiting for it. Otherwise it MUST NOT start a check.

#### Scenario: A cache older than 45 seconds starts one check and still shows its states

- **GIVEN** client `acme` has connector `jira`, a cache checked 60 seconds ago saying `jira` is `ok`, and no check running
- **WHEN** the status line runs
- **THEN** its second row is `connectors: jira ok`
- **AND** exactly one background check `connector-state acme` is started in a new session, and the status line exits without waiting for it.

#### Scenario: A running check is not doubled

- **GIVEN** client `acme` has connector `jira`, a cache checked 60 seconds ago, and a check for `acme` that started 5 seconds ago
- **WHEN** the status line runs
- **THEN** no background check is started.

#### Scenario: No connectors, no check

- **GIVEN** client `acme` has no connector files, no cache and no active change
- **WHEN** the status line runs
- **THEN** it prints `factotum: acme\nno connectors\n` and no background check is started.

### Requirement: The plan row shows progress and the next task

When there is an active change, the status line MUST print a row `plan: <change> <done>/<total> · next <number> <title>`, or `plan: <change> <done>/<total> · all done` when every box is done. A checkbox is a line matching `^\s*- \[\s*[xX ]?\s*\]`; it is done when the brackets hold `x` or `X`. A `tasks.md` with no boxes MUST give no plan row.

#### Scenario: Grouped tasks with a next step

- **GIVEN** the active change `plan-role`'s `tasks.md` holds `## 1. Role`, `- [x] 1.1 Write the test`, `- [ ] 1.2 Add the role file` and `- [ ] 1.3 Update docs`, client `acme` has no connectors, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\nplan: plan-role 1/3 · next 1.2 Add the role file\n`.

#### Scenario: Flat tasks with an upper-case X

- **GIVEN** the active change `flat`'s `tasks.md` holds `- [X] 1. First` and `- [ ] 2. Second`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row is exactly `plan: flat 1/2 · next 2 Second`.

#### Scenario: Every box ticked

- **GIVEN** the active change `done-one`'s `tasks.md` holds `- [x] 1.1 A` and `- [x] 1.2 B`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row is exactly `plan: done-one 2/2 · all done`.

#### Scenario: No boxes, no row

- **GIVEN** the active change's `tasks.md` holds only `## 1. Notes` and plain text
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

### Requirement: The plan row sits last and left-aligned

The plan row MUST come after the connectors row or the `no connectors` row, or right after the first row when neither is printed. It MUST NOT be padded. When `COLUMNS` is a positive whole number and the row is longer than `COLUMNS - 4`, the row MUST be cut to `COLUMNS - 5` characters followed by `…`. The connectors row and the `no connectors` row keep their own alignment.

#### Scenario: Third row under connectors

- **GIVEN** client `acme`'s only connector is `jira` with recent state `ok`, the active change `c`'s `tasks.md` holds `- [ ] 1 Go`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nconnectors: jira ok\nplan: c 0/1 · next 1 Go\n`.

#### Scenario: Cut to the terminal width

- **GIVEN** the active change `c`'s next task title is 100 characters long and `COLUMNS` is `40`
- **WHEN** the status line runs
- **THEN** its plan row is 36 characters long, starts `plan: c 0/1 · next `, and ends with `…`.

### Requirement: The plan row never breaks the status line

Reading the plan MUST NOT start any process, MUST NOT write any file, MUST NOT keep a cache, and MUST NOT add a setting: `status_line` stays the one switch for the whole bar. Any error while resolving the workspace or reading `tasks.md` (including a settings error or an unreadable file) MUST drop the plan row only, and the status line MUST still print its other rows and exit 0.

#### Scenario: Settings error keeps the first row

- **GIVEN** client `acme`'s Factotum settings file is not valid JSON and it has no connectors
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: Unreadable tasks.md drops only the plan row

- **GIVEN** the active change's `tasks.md` cannot be read (for example its mode is `000`) and client `acme` has no connectors
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: No process for the plan row

- **GIVEN** client `acme` has no connectors and an active change with an unticked box
- **WHEN** the status line runs
- **THEN** it prints a plan row and starts no subprocess.

#### Scenario: Status line off hides the plan row

- **GIVEN** client `acme`'s Factotum settings are `{"status_line": false}` and it has an active change
- **WHEN** the launch settings for `acme` are written
- **THEN** they have no `statusLine` key, so no plan row is shown.
