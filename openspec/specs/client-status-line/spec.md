# client-status-line Specification

## Purpose

Shows which client a Factotum lead session belongs to in the Claude Code status line at the bottom of the screen, so sessions for different clients can be told apart at a glance, while never replacing a status line the user set up themselves.

## Requirements

### Requirement: Launch settings show the client in the status line

When `status_line` is on (the default) and neither the client's own nor the user's Claude settings (`~/.claude/settings.json`) set a `statusLine` object (a non-object counts as not set), the launch settings MUST contain a `statusLine` with `type` `command` and `refreshInterval` `10`. Its `command`, run by `sh`, MUST print `factotum: <client>` as its first row and exit 0; with no connectors that row is the whole output. If Python cannot run, it MUST still print exactly that row.

#### Scenario: The status line names the client

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, and no user Claude settings
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` has `type` `command` and `refreshInterval` `10`
- **AND** running its `command` with `sh -c`, given `{"model": {"display_name": "Opus"}}` on stdin, prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Each client sees its own name

- **GIVEN** clients `acme` and `beta-2.dev`, neither with Claude settings of its own or connector files, and no user Claude settings
- **WHEN** the launch settings for each are written
- **THEN** the `acme` status line command prints `factotum: acme\n`
- **AND** the `beta-2.dev` status line command prints `factotum: beta-2.dev\n`.

#### Scenario: The command runs without Factotum on PATH

- **GIVEN** a client `acme` with no Claude settings of its own, and no user Claude settings
- **WHEN** the launch settings for `acme` are written, the Python path in their status line `command` is replaced by one that does not exist, and the command is run by `/bin/sh -c` with `PATH` set to a folder that does not exist and an empty `HOME`
- **THEN** it prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Unreadable user settings do not stop the launch

- **GIVEN** a client `acme` with no Claude settings of its own, no connector files, and a user Claude settings file holding `not json`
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

A lead started with `factotum <client>` MUST show `factotum: <client>` at the bottom of Claude Code, in the status line, when no status line of the user's own is set. When the client has connectors, the row below it MUST show them with their states, and a connector that breaks during the session MUST show its new state within about two minutes, also while the session is idle.

#### Scenario: Manual check in a real session

- **GIVEN** a client whose workspace folder is already trusted in Claude Code, with at least one working connector and no `statusLine` in its own or the user's Claude settings
- **WHEN** a person runs `fct <client>` in a terminal and waits up to a minute
- **THEN** the bottom of the screen shows `factotum: <client>` and, on the row below, `connectors:` followed by each connector's name and `ok`, right-aligned
- **AND** the two rows stay at the bottom while the chat scrolls
- **AND** Claude Code shows no settings error.

#### Scenario: Manual check of a breaking connector

- **GIVEN** the session from "Manual check in a real session" is running and idle
- **WHEN** the person breaks one connector (for example points its `command` at a program that does not exist, or signs it out) and waits
- **THEN** within about two minutes that connector's word changes to `not connected` or `reauth`, without typing anything.

### Requirement: The connectors row lists names and states

When the client has connectors, the status line MUST print a second row: `connectors: `, up to 4 entries joined by ` · `, then ` +N more` for the rest. Each entry is a cleaned name (`A-Z a-z 0-9 . _ -`, at most 24 characters) from the `mcpServers` keys of the global and client connector files, in file order, without repeats, plus a space and its word (`ok`, `reauth`, `not connected`) when a recent state is known. Nothing else from a connector entry MUST appear.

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

#### Scenario: No connectors, one row

- **GIVEN** client `acme` has no connector files, or files whose `mcpServers` is empty, not an object, or not JSON
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\n`.

#### Scenario: Odd names are cleaned and secrets never show

- **GIVEN** client `acme`'s connector file names `jira prod` with a `url` holding `token=s3cret`, `headers` holding `Bearer s3cret`, and `env` holding `s3cret`; and a cache whose states give `jira-prod` the word `ok` and also hold a name `$(touch PWNED)` with word `ok`
- **WHEN** the status line runs with no `COLUMNS`
- **THEN** its second row is exactly `connectors: jira-prod ok`
- **AND** its output does not contain `s3cret` or `PWNED`.

### Requirement: The connectors row is right-aligned when it fits

When the `COLUMNS` environment variable is a positive whole number and the second row is at most `COLUMNS - 4` characters long, the status line MUST pad that row on the left with spaces to exactly `COLUMNS - 4` characters. Otherwise the row MUST be printed unpadded. The first row MUST never be padded.

#### Scenario: Right-aligned to the terminal width

- **GIVEN** client `acme`'s only connector is `jira` with recent state `ok`, and `COLUMNS` is `80`
- **WHEN** the status line runs
- **THEN** its first row is exactly `factotum: acme`
- **AND** its second row is 76 characters long, ends with `connectors: jira ok`, and is spaces before that.

#### Scenario: Too narrow or no width stays left-aligned

- **GIVEN** client `acme`'s only connector is `jira` with recent state `ok`
- **WHEN** the status line runs once with `COLUMNS` `20`, once with `COLUMNS` `wide`, and once with no `COLUMNS`
- **THEN** each time its second row is exactly `connectors: jira ok`.

### Requirement: The status line reads states from a cache

The status line command MUST NOT start `claude` and MUST NOT wait for any connector check. It MUST read the client's cached states from the client folder's `state/connectors.json`, print its rows and exit 0. States in a cache checked less than 180 seconds ago MUST be shown; an older, missing or unreadable cache MUST show names alone.

#### Scenario: A fresh cache starts nothing

- **GIVEN** client `acme` has connector `jira` and a cache checked 10 seconds ago saying `jira` is `ok`
- **WHEN** the status line runs
- **THEN** its second row is `connectors: jira ok`
- **AND** no background check is started.

#### Scenario: A cache older than 3 minutes shows names alone

- **GIVEN** client `acme` has connector `jira`, a cache checked 200 seconds ago saying `jira` is `ok`, and no check running
- **WHEN** the status line runs
- **THEN** its second row is `connectors: jira`
- **AND** one background check is started.

#### Scenario: A missing or broken cache shows names alone

- **GIVEN** client `acme` has connector `jira`, and its cache file is missing, or holds `not json`, or holds `{"checked": "soon", "states": []}`
- **WHEN** the status line runs
- **THEN** each time it exits 0 with second row `connectors: jira`
- **AND** one background check is started each time.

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

- **GIVEN** client `acme` has no connector files and no cache
- **WHEN** the status line runs
- **THEN** it prints `factotum: acme\n` and no background check is started.

### Requirement: The background check keeps a small private cache

After its quiet MCP status check (unchanged; cut off at 25 seconds), `factotum.py connector-state <client>` MUST write the client's cache file with mode 0600, holding only the check time and cleaned names mapped to `ok`, `reauth` or `not connected`; a failed check writes empty states. It MUST print the states as JSON, exit 0, and never write a Claude settings file.

#### Scenario: The check writes names and words only

- **GIVEN** client `acme` has connectors `jira`, `datadog` and `github`, and a stub `claude` that reports them `connected`, `needs-auth` and `failed` with error text `s3cret`
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** it exits 0 and prints `{"jira": "ok", "datadog": "reauth", "github": "not connected"}`
- **AND** the cache file has mode 0600, its states are that same object, and its check time is within a few seconds of now
- **AND** the cache file does not contain `s3cret`.

#### Scenario: A stuck claude leaves an empty cache

- **GIVEN** client `acme` has connector `jira` and a stub `claude` that never answers
- **WHEN** `factotum.py connector-state acme` runs with the cutoff shortened for the test
- **THEN** it exits 0, prints `{}`, the stub process is gone, and the cache's states are `{}`.

### Requirement: One check per client at a time

While another check for the same client that started less than 30 seconds ago is running, `factotum.py connector-state <client>` MUST start no `claude`, leave the cache unchanged, print `{}` and exit 0. A check marker 30 seconds old or more MUST count as abandoned and MUST NOT block a new check.

#### Scenario: One check at a time

- **GIVEN** client `acme` has connector `jira`, a stub `claude`, and a check for `acme` that started 5 seconds ago is still running
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** it exits 0, the stub `claude` is not started, and the cache file is unchanged.

#### Scenario: An abandoned check does not block forever

- **GIVEN** client `acme` has connector `jira`, a stub `claude` that reports it `connected`, and the marker of a check for `acme` that started 60 seconds ago and never finished
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** the stub `claude` is started and the cache's states are `{"jira": "ok"}`.

### Requirement: No mod and no bar setting

A launch MUST NOT pass `--plugin-dir` and MUST NOT set `FACTOTUM_BAR`. The install MUST NOT contain `mods/factotum-bar/`. `bar` MUST NOT be a Factotum setting: a settings file that sets it MUST get the same one-line warning as any unknown key, `warning: <file>: ignoring unknown key bar`, and the launch or command MUST continue as if it were not set. `status_line` is the one switch for the whole bar.

#### Scenario: A launch loads no mod

- **GIVEN** a client `acme` with a connector file naming `jira`
- **WHEN** `factotum acme` builds its Claude Code command
- **THEN** the command has no `--plugin-dir`
- **AND** the environment it starts Claude Code with has no `FACTOTUM_BAR`.

#### Scenario: An old bar key only warns

- **GIVEN** client `acme`'s Factotum settings are `{"bar": false}`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0
- **AND** stderr is exactly one line ending `ignoring unknown key bar`
- **AND** its output has no `bar` row.

#### Scenario: The archive ships no mod

- **GIVEN** a git checkout of this change
- **WHEN** the release archives are built
- **THEN** neither archive contains a path under `mods/`.
