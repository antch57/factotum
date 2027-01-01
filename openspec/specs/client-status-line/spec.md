# client-status-line Specification

## Purpose

Shows which client a Factotum lead session belongs to in the Claude Code status line at the bottom of the screen, so sessions for different clients can be told apart at a glance, while never replacing a status line the user set up themselves.

## Requirements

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

### Requirement: A client's own status line is kept

When the client's own Claude settings set a `statusLine` object, the launch settings MUST carry that value unchanged, Factotum MUST NOT add its own, and nothing is printed about it.

#### Scenario: The client's status line wins quietly

- **GIVEN** client `acme`'s own Claude settings are `{"statusLine": {"type": "command", "command": "echo mine", "padding": 2}}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `statusLine` equals `{"type": "command", "command": "echo mine", "padding": 2}`
- **AND** nothing is written to stderr.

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

- **GIVEN** client `acme` has no connector files, no cache and no active change
- **WHEN** the status line runs
- **THEN** it prints `factotum: acme\nno connectors\n` and no background check is started.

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

### Requirement: The active change is the newest tasks.md

The status line MUST use the client's resolved `workspace`. When the client's focus names a change whose folder `projects/<p>/repos/<r>/openspec/changes/<c>/` exists and is not a symlink, that is the active change (no plan row if its `tasks.md` has no boxes). Otherwise the active change MUST be the `projects/*/repos/*/openspec/changes/<c>/tasks.md` with the newest modification time, skipping `<c>` named `archive` and non-regular files. With none, there is no active change.

#### Scenario: Newest tasks.md wins

- **GIVEN** client `acme`'s workspace holds `projects/p/repos/r/openspec/changes/old-one/tasks.md` and `projects/p/repos/r/openspec/changes/new-one/tasks.md`, the second modified later, and the client has no focus file
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one `.

#### Scenario: The archive folder is never active

- **GIVEN** client `acme`'s workspace holds only `projects/p/repos/r/openspec/changes/archive/tasks.md`
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

#### Scenario: The focused change wins over a newer tasks.md

- **GIVEN** client `acme`'s workspace holds `projects/p/repos/r/openspec/changes/old-one/tasks.md` of `- [ ] 1 Old\n` and a later-modified `projects/p/repos/r/openspec/changes/new-one/tasks.md`, and its focus file names project `p`, repo `r`, change `old-one`
- **WHEN** the status line runs with `NO_COLOR=1`
- **THEN** its plan row is exactly `plan: old-one 0/1 · next 1 Old`.

#### Scenario: A focus without tasks shows no plan row

- **GIVEN** client `acme`'s focus file names project `p`, repo `r`, change `draft`, whose folder `projects/p/repos/r/openspec/changes/draft` exists with no `tasks.md`, and `projects/p/repos/r/openspec/changes/new-one/tasks.md` holds `- [ ] 1 Go\n`
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

#### Scenario: A stale focus falls back to the newest tasks.md

- **GIVEN** client `acme`'s focus file names project `p`, repo `r`, change `gone`, which has no folder, and `projects/p/repos/r/openspec/changes/new-one/tasks.md` holds `- [ ] 1 Go\n`
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one `.

#### Scenario: The status line ignores a damaged focus file

- **GIVEN** client `acme`'s focus file holds `{"project": "..", "repo": "r", "change": "x"}` and `projects/p/repos/r/openspec/changes/new-one/tasks.md` holds `- [ ] 1 Go\n`
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one ` and nothing is written to stderr.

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

### Requirement: The next task's number and title

The next task MUST be the first box not done. `<number>` MUST be the first word after the box when that word is digits and dots, with a trailing dot dropped, and `<title>` the rest of the line. When the first word is not a number, the row MUST read `· next <title>`.

#### Scenario: Next task without a number

- **GIVEN** the active change `loose`'s `tasks.md` holds `- [ ] Write the test`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row is exactly `plan: loose 0/1 · next Write the test`.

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

### Requirement: The plan row shows only clean text

The change name in the plan row MUST be cleaned like a connector name (characters outside `A-Z a-z 0-9 . _ -` become `-`) and cut to 40 characters. The task title MUST have, in order: terminal escape sequences removed, each run of whitespace turned into one space, every remaining character that is not printable removed, and the ends trimmed.

#### Scenario: Escape codes never reach the terminal

- **GIVEN** the active change's next task line is `- [ ] 1.1 Fix \x1b[31mred\x1b[0m\tthing\x07` (with a real escape, tab and bell character), and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row ends exactly `· next 1.1 Fix red thing`
- **AND** its output contains no escape (`\x1b`) or bell (`\x07`) character.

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
