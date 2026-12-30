# Spec Delta

## Purpose

The Factotum bar is the first part of the screen Factotum owns: one row in Claude Code's band above the prompt, showing the client and the connectors the session is hooked into, with their connection state.

## ADDED Requirements

### Requirement: A launch loads the bar

When the `bar` setting is on (the default), the command Factotum builds for the lead MUST include `--plugin-dir` followed by the `mods/factotum-bar` folder of the running Factotum install, and the lead's environment MUST hold `FACTOTUM_BAR`. That is a JSON object with `client` (the client name), `connectors` (the cleaned connector names) and `check` (the command that checks connector state: the running Python, the `factotum.py` that ran, `connector-state` and the client name).

#### Scenario: The flag and the variable are added

- **GIVEN** a client `acme` whose client connector file has server `jira`, and a stub `claude` first on `PATH` that records its arguments and its `FACTOTUM_BAR` value
- **WHEN** `factotum acme` runs
- **THEN** the recorded arguments hold `--plugin-dir` followed by the `mods/factotum-bar` folder next to the `factotum.py` that ran
- **AND** the recorded `FACTOTUM_BAR` parses to `{"client": "acme", "connectors": ["jira"], "check": [<sys.executable>, <that factotum.py>, "connector-state", "acme"]}`.

#### Scenario: The shipped mod folder is a valid plugin

- **GIVEN** the repository checkout
- **WHEN** its files are listed
- **THEN** `mods/factotum-bar/.claude-plugin/plugin.json` names the plugin `factotum-bar`
- **AND** `mods/factotum-bar/hooks/hooks.json` lists `./register.js` under `modules`.

#### Scenario: The release archive holds the mod

- **GIVEN** a git checkout of the repository
- **WHEN** `python3 scripts/package.py --output-dir <dir>` builds the release archives
- **THEN** both the `.tar.gz` and the `.zip` contain `factotum-<version>/mods/factotum-bar/hooks/register.js` and `factotum-<version>/mods/factotum-bar/.claude-plugin/plugin.json`.

### Requirement: The bar setting turns the bar off

`bar` MUST be a Factotum setting, a JSON boolean with built-in default `true`, that the global or the client settings file may set; the client value wins. When it is `false`, the lead's command MUST NOT include the bar's `--plugin-dir`, and the environment MUST NOT gain `FACTOTUM_BAR`. A value that is not `true` or `false` MUST stop the command with one line ending `bar must be true or false`.

#### Scenario: Off adds neither

- **GIVEN** client `acme`'s Factotum settings are `{"bar": false}`, its client connector file has server `jira`, and a stub `claude` that records its arguments and environment
- **WHEN** `factotum acme` runs
- **THEN** no recorded argument names `mods/factotum-bar`
- **AND** the recorded environment has no `FACTOTUM_BAR`.

#### Scenario: config shows the default

- **GIVEN** a client `acme` whose Factotum settings files do not set `bar`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and its `bar` row shows `true` with source `built-in`.

#### Scenario: A wrong-typed value stops with one line

- **GIVEN** client `acme`'s Factotum settings are `{"bar": "no"}`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1, and stderr is one line ending `bar must be true or false`, with no `Traceback`.

### Requirement: Connector names are read once and cleaned

The connector names are the keys of `mcpServers` in the global then the client connector file, each in file order. Each name MUST be cleaned: every run of characters outside `A-Z`, `a-z`, `0-9`, `.`, `_` and `-` becomes one `-`, leading and trailing `-` are removed, and the result is cut to 24 characters. Empty names and names equal to an earlier one after cleaning MUST be left out. An unreadable or malformed file MUST contribute nothing, with no error or output.

#### Scenario: Order, repeats and cleaning

- **GIVEN** a client `acme`, a global connector file with servers `github` and `jira prod`, and a client connector file with servers `jira-prod`, `$(touch PWNED)`, `"\u001b[31mred"`, `!!!` and `abcdefghijklmnopqrstuvwxyz0123`
- **WHEN** the bar's connector names for `acme` are read
- **THEN** they are exactly `["github", "jira-prod", "touch-PWNED", "31mred", "abcdefghijklmnopqrstuvwx"]`.

#### Scenario: Broken files give no names quietly

- **GIVEN** a client `acme` whose global connector file holds `not json` and whose client connector file is `{"mcpServers": []}`
- **WHEN** the bar's connector names for `acme` are read
- **THEN** they are `[]`, no error is raised, and nothing is written to stderr.

### Requirement: The bar carries no connector settings

`FACTOTUM_BAR` MUST hold only the client name, cleaned connector names and the check command. No value from inside a server entry (URL, headers, env, command, args) MUST appear in it.

#### Scenario: Tokens stay out of the variable

- **GIVEN** a client `acme` whose client connector file has server `jira` with `url` `https://x.example/mcp?token=s3cret`, `headers` `{"Authorization": "Bearer s3cret"}` and `env` `{"JIRA_TOKEN": "s3cret"}`
- **WHEN** `FACTOTUM_BAR` for `acme` is built
- **THEN** it does not contain `s3cret`.

### Requirement: The bar draws the client and its connectors

When `FACTOTUM_BAR` parses, the mod MUST draw one row in the band above the prompt: `factotum: <client>` at the left and the connector part at the right. The connector part is `connectors: ` then up to four names, each followed by its state word when it has one, joined with `, `, then ` +N more` when names are left out. With no connectors, the row MUST show only the client. When `FACTOTUM_BAR` is missing or invalid, the mod MUST draw nothing.

#### Scenario: Client and connectors without state

- **GIVEN** `FACTOTUM_BAR` is `{"client": "acme", "connectors": ["jira", "datadog"], "check": ["true"]}` and no state check has finished
- **WHEN** the band is drawn in the terminal
- **THEN** it holds the text `factotum: acme` and the text `connectors: jira, datadog`.

#### Scenario: More than four connectors

- **GIVEN** `FACTOTUM_BAR` names connectors `a`, `b`, `c`, `d`, `e` and `f`
- **WHEN** the band is drawn
- **THEN** its connector text is exactly `connectors: a, b, c, d +2 more`.

#### Scenario: No connectors

- **GIVEN** `FACTOTUM_BAR` is `{"client": "acme", "connectors": [], "check": ["true"]}`
- **WHEN** the band is drawn
- **THEN** it holds the text `factotum: acme` and no text starting `connectors:`.

#### Scenario: No variable, no row

- **GIVEN** `FACTOTUM_BAR` is not set
- **WHEN** the band is drawn
- **THEN** the mod draws nothing of its own.

### Requirement: The state check asks Claude Code quietly

`factotum.py connector-state <client>` MUST ask Claude Code for the MCP status of the client's connectors with control requests only, print one JSON object mapping cleaned names to words (`connected` to `ok`, `needs-auth` to `reauth`, `failed` to `not connected`; other statuses left out), and exit 0. It MUST print nothing else from the answer, write no file, and print `{}` when anything fails. The exact command and time limit are in the scenarios.

#### Scenario: Each status maps to its word

- **GIVEN** a client `acme` with connectors `jira`, `datadog`, `github` and `slack`, and a stub `claude` that answers `mcp_status` with `connected`, `needs-auth`, `failed` and `pending`
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** it exits 0 and prints `{"jira": "ok", "datadog": "reauth", "github": "not connected"}`.

#### Scenario: The command and input are quiet

- **GIVEN** a client `acme` with connectors in its global and client connector files, and a stub `claude` that records its arguments and every line it reads
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** the recorded arguments are `-p`, `--input-format stream-json`, `--output-format stream-json`, `--verbose`, `--strict-mcp-config`, `--no-session-persistence`, `--settings` with `{"disableAllHooks": true}`, and `--mcp-config <global file> <client file>`
- **AND** the recorded lines are an `initialize` then one or more `mcp_status` control requests, and none has `type` `user`.

#### Scenario: Error text is never printed

- **GIVEN** a client `acme` with connector `jira`, and a stub `claude` that answers `jira` `failed` with an `error` containing `s3cret`
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** it prints `{"jira": "not connected"}`, and its output does not contain `s3cret`.

#### Scenario: A stuck or missing claude gives an empty answer

- **GIVEN** a client `acme` with connector `jira`, a stub `claude` that never answers, and the 25-second limit shortened for the test
- **WHEN** `factotum.py connector-state acme` runs
- **THEN** it exits 0, prints `{}`, and the stub process is no longer running.

### Requirement: The bar shows state words from the check

The mod MUST run the `check` command from `FACTOTUM_BAR` once when the session starts and then every 60 seconds, never two at once, and show each connector's word after its name. Output that is not a JSON object, a failed run, or a missing word MUST show the name alone.

#### Scenario: Words follow names

- **GIVEN** connectors `jira`, `datadog`, `github` and `slack`, and a check that prints `{"jira": "ok", "datadog": "reauth", "github": "not connected"}`
- **WHEN** the band is drawn after the check
- **THEN** its connector text is exactly `connectors: jira ok, datadog reauth, github not connected, slack`.

#### Scenario: A failed check shows names alone

- **GIVEN** connectors `jira`, and a check whose process cannot start
- **WHEN** the band is drawn after the check
- **THEN** its connector text is exactly `connectors: jira`.

#### Scenario: No overlap

- **GIVEN** a check still running
- **WHEN** the next timer tick arrives
- **THEN** no second check is started.

### Requirement: The status line is unchanged

Loading the bar MUST NOT change the status line Factotum writes, its `status_line` switch, or its step-aside rule.

#### Scenario: The status line still names the client

- **GIVEN** a client `acme` with the bar on, connector `jira`, and no other status line
- **WHEN** the launch settings for `acme` are written and their status line command is run
- **THEN** it prints exactly `factotum: acme\n`.

### Requirement: The bar shows in a real session

A lead started with `factotum <client>` MUST show the bar above the prompt, with state words within about a minute.

#### Scenario: Manual check in a real session

- **GIVEN** a scratch client `scratch` with an already-trusted workspace and a client connector file with a server `broken` whose command does not exist
- **WHEN** a person runs `factotum scratch fresh` and waits a minute
- **THEN** the row above the prompt shows `factotum: scratch` at the left and `connectors: broken`, then `connectors: broken not connected`, at the right
- **AND** `/plugin` lists `factotum-bar` among active mods, and the user's other `claude` sessions do not.
