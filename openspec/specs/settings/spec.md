# settings Specification

## Purpose

How every Factotum setting is set by a settings-file key (the harness also by the `--harness` flag), and which layer wins.

## Requirements

### Requirement: Config shows every setting and its source

`factotum.py config <client>` MUST print one row per setting: `harness`, `workspaces`, `workspace`, `model`, `status_line`, `visuals`, one `models.<role>` and `plugins.<entry>` row per entry, `blocked_owners` and `guard_allow`. Each row MUST show the key, the value and its source: the client name, `global`, `built-in` or `--harness`. A list setting MUST name every file that adds to it. A client that does not exist MUST stop the command with exit code 1.

#### Scenario: Source is shown for a global value

- **GIVEN** the global file sets `"model": "opus"` and client `acme`'s file does not set `model`
- **WHEN** `factotum.py config acme` runs
- **THEN** the `model` row shows `opus` with source `global`.

#### Scenario: Default rows

- **GIVEN** a client `acme` with no settings files
- **WHEN** `factotum.py config acme` runs
- **THEN** it prints rows for `harness`, `workspaces`, `workspace`, `model`, `status_line`, `visuals`, `models.design` through `models.research`, `plugins.*`, `blocked_owners` and `guard_allow`, each with source `built-in`.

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

### Requirement: Ten keys; unknown keys warn once and are ignored

The settings keys MUST be `harness`, `workspaces`, `workspace`, `model`, `models`, `plugins`, `blocked_owners`, `guard_allow`, `status_line` and `visuals`. Any other key in a settings file MUST be ignored with one stderr line `warning: <path>: ignoring unknown key <key>`, printed once per run, and the command MUST go on.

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

### Requirement: Precedence is client, global, built-in

A setting MUST resolve from the client file, else the global file, else its built-in default. `models` and `plugins` MUST merge entry by entry in that order. `blocked_owners` and `guard_allow` MUST be the union of both files without duplicates, and a single string MUST count as a one-item list.

#### Scenario: The client file wins

- **GIVEN** the global file sets `"model": "opus"` and client `acme`'s file sets `"model": "haiku"`
- **WHEN** `factotum.py config acme` runs
- **THEN** the `model` row shows `haiku` with source `acme`.

#### Scenario: Object settings merge per entry

- **GIVEN** the global file sets `models.build` to `opus` and client `acme`'s file sets `models.review` to `opus`
- **WHEN** `factotum.py config acme` runs
- **THEN** `models.build` shows `opus` from `global`, `models.review` shows `opus` from `acme`, and `models.docs` shows `haiku` from `built-in`.

#### Scenario: List settings are a union

- **GIVEN** the global file sets `"blocked_owners": "blockedco"` and client `acme`'s file sets `"blocked_owners": ["otherorg"]`
- **WHEN** `factotum.py config acme` runs
- **THEN** the `blocked_owners` row lists both `blockedco` and `otherorg`.

### Requirement: Wrong-typed values stop the command with one line

A settings file that is not valid JSON, is not a JSON object, or holds a wrong-typed value MUST stop the command with exit code 1 and one stderr line naming the file and the problem, without a traceback. `models` and `plugins` MUST be objects, `harness`, `workspaces`, `workspace` and `model` strings, `status_line` and `visuals` true or false, `blocked_owners` a string or list of strings, and `guard_allow` entries strings starting `mcp__`.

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

### Requirement: --harness is the only flag

`--harness <name>` MUST be the only settings flag, and it MUST win over both files for `harness`. Every other setting MUST be set in a settings file only. `--harness` without a name MUST print `--harness needs a name` and exit 2.

#### Scenario: The flag wins for harness

- **GIVEN** a client `acme`
- **WHEN** `factotum.py --harness claude config acme` runs
- **THEN** it exits 0 and the `harness` row shows `claude` with source `--harness`.

#### Scenario: A missing name

- **WHEN** `factotum.py --harness` runs
- **THEN** it prints `--harness needs a name` to stderr and exits 2.

#### Scenario: Another settings flag is not accepted

- **GIVEN** a client `acme`
- **WHEN** `factotum.py --model opus config acme` runs
- **THEN** it exits non-zero and no `model` value of `opus` is shown.

### Requirement: Workspace keys are read from one file each

`workspaces` MUST be read from the global file only, and `workspace` from the client file only. When the other file sets one of them, Factotum MUST ignore that value, print one stderr line `warning: <path>: ignoring <key>, it is read from the <global|client> file only`, and continue normally with exit code 0. It MUST NOT treat this as an error.

#### Scenario: Client file sets workspaces

- **GIVEN** client `acme`'s settings file sets `"workspaces": "/tmp/x"`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0
- **AND** stderr names that file and `workspaces`
- **AND** the `workspaces` row does not show `/tmp/x`.

#### Scenario: Global file sets workspace

- **GIVEN** the global settings file sets `"workspace": "/tmp/w"` and client `acme` has no settings file
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0
- **AND** stderr names the global file and `workspace` and says it is read from the client file only
- **AND** the `workspace` row shows `<workspaces>/acme` with source `built-in`.

### Requirement: Settings come only from two files

Factotum MUST read settings from exactly two JSON files: the global settings file in the Factotum home folder, and the client settings file in `clients/<client>/` under it. A missing file MUST count as empty. No directory file, profile file, config-path flag or environment variable MUST be read as a setting.

#### Scenario: No files means built-in values

- **GIVEN** a client `acme` with no global or client settings file
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and every row shows source `built-in`.
