## RENAMED Requirements

- FROM: `### Requirement: Ten keys; unknown keys warn once and are ignored`
- TO: `### Requirement: Nine keys; unknown keys warn once and are ignored`

## MODIFIED Requirements

### Requirement: Config shows every setting and its source

`factotum.py config <client>` MUST print one row per setting: `workspaces`, `workspace`, `model`, `status_line`, `visuals`, one `models.<role>` and `plugins.<entry>` row per entry, `blocked_owners` and `guard_allow`. Each row MUST show the key, the value and its source: the client name, `global` or `built-in`. A list setting MUST name every file that adds to it. A client that does not exist MUST stop the command with exit code 1.

#### Scenario: Source is shown for a global value

- **GIVEN** the global file sets `"model": "opus"` and client `acme`'s file does not set `model`
- **WHEN** `factotum.py config acme` runs
- **THEN** the `model` row shows `opus` with source `global`.

#### Scenario: Default rows

- **GIVEN** a client `acme` with no settings files
- **WHEN** `factotum.py config acme` runs
- **THEN** it prints rows for `workspaces`, `workspace`, `model`, `status_line`, `visuals`, `models.design` through `models.research`, `plugins.*`, `blocked_owners` and `guard_allow`, each with source `built-in`
- **AND** the first row is `workspaces`.

#### Scenario: Unknown client

- **GIVEN** no client named `nobody`
- **WHEN** `factotum.py config nobody` runs
- **THEN** it exits 1 and stderr says to create it with `factotum client --new nobody`.

#### Scenario: visuals defaults to true

- **GIVEN** a client `acme` whose settings files do not set `visuals`
- **WHEN** `factotum.py config acme` runs
- **THEN** its `visuals` row shows `true` with source `built-in`, on the line right after the `status_line` row.

#### Scenario: visuals from the client file

- **GIVEN** the global file sets `"visuals": true` and client `acme`'s file sets `"visuals": false`
- **WHEN** `factotum.py config acme` runs
- **THEN** its `visuals` row shows `false` with source `acme`.

### Requirement: Nine keys; unknown keys warn once and are ignored

The settings keys MUST be `workspaces`, `workspace`, `model`, `models`, `plugins`, `blocked_owners`, `guard_allow`, `status_line` and `visuals`. Any other key in a settings file MUST be ignored with one stderr line `warning: <path>: ignoring unknown key <key>`, printed once per run, and the command MUST go on.

#### Scenario: An unknown key warns and is ignored

- **GIVEN** client `acme`'s settings file sets `"autopilot": true`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0, stdout has no `autopilot` row, and stderr names the file and `autopilot`.

#### Scenario: The warning is printed once

- **GIVEN** client `acme`'s settings file holds an unknown key
- **WHEN** one command reads that file more than once
- **THEN** stderr carries the warning line exactly once.

#### Scenario: visuals is a known key in either file

- **GIVEN** the global file sets `"visuals": false` and client `acme`'s file sets `"visuals": true`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and stderr is empty.

### Requirement: Wrong-typed values stop the command with one line

A settings file that is not valid JSON, is not a JSON object, or holds a wrong-typed value MUST stop the command with exit code 1 and one stderr line naming the file and the problem, without a traceback. `models` and `plugins` MUST be objects, `workspaces`, `workspace` and `model` strings, `status_line` and `visuals` true or false, `blocked_owners` a string or list of strings, and `guard_allow` entries strings starting `mcp__`.

#### Scenario: Invalid JSON

- **GIVEN** client `acme`'s settings file holds `{not json`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1, stderr names the file, and stderr has no `Traceback`.

#### Scenario: Wrong-typed status_line

- **GIVEN** client `acme`'s settings file sets `"status_line": "no"`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1 and stderr has one line ending `status_line must be true or false`.

#### Scenario: Wrong-typed visuals

- **GIVEN** client `acme`'s settings file sets `"visuals": "off"`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1 and stderr has one line ending `visuals must be true or false`, with no `Traceback`.

#### Scenario: guard_allow entry outside the connector tools

- **GIVEN** client `acme`'s settings file sets `"guard_allow": ["Bash"]`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1 and stderr has one line ending `guard_allow must list connector tools, each starting with mcp__`.

## REMOVED Requirements

### Requirement: --harness is the only flag

**Reason**: Claude Code is the only harness (see the `claude-harness` requirement "Claude Code is the only harness"), so the flag is gone and no settings flag is left.

**Migration**: None; pre-release, the flag is gone.

## ADDED Requirements

### Requirement: There are no settings flags

Every setting MUST be set in a settings file only; no command-line flag MUST set or override a setting.

#### Scenario: Another settings flag is not accepted

- **GIVEN** a client `acme`
- **WHEN** `factotum.py --model opus config acme` runs
- **THEN** it exits non-zero and no `model` value of `opus` is shown.
