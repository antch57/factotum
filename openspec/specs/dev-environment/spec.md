# dev-environment Specification

## Purpose

Gives contributors a local working setup in the checkout, driven by `make`: one command that runs every CI check, a stand-in `claude` that previews a launch, and a throwaway home for trying the launcher without touching the real one.

## Requirements

### Requirement: Make with no target lists the targets

Running `make` with no target SHALL print every local dev target (`check`, `test`, `lowercase`, `docs`, `sandbox`, `preview`, `sandbox-reset`) with one line each, and run no check.

#### Scenario: Bare make prints help

- **WHEN** a contributor runs `make` in the checkout
- **THEN** the output names `check`, `test`, `lowercase`, `docs`, `sandbox`, `preview` and `sandbox-reset`, and the exit code is 0

### Requirement: One command runs every CI check

`make check` SHALL run every check the CI workflow runs (release metadata, the unit tests, the shell syntax check and the JSON check) and the docs lowercase check, stopping at the first failure.

#### Scenario: The check covers CI

- **WHEN** a contributor lists what `make check` would run (`make -n check`)
- **THEN** it includes every single-line command from the CI workflow's steps, a JSON validity check, and `python3 scripts/lowercase_docs.py --check`

### Requirement: Make runs one test module

`make test` SHALL run the unit test suite, and `make test T=<module>` SHALL run only that module.

#### Scenario: One module

- **WHEN** a contributor lists what `make test T=tests.test_dev` would run (`make -n test T=tests.test_dev`)
- **THEN** it runs `python3 -m unittest tests.test_dev` and not the discovery command

### Requirement: Make drives the sandbox

`make sandbox` SHALL run the sandbox script with the given `SANDBOX` folder, and a `CMD` value SHALL be run inside it; `make preview` SHALL run `fct <CLIENT>` in the sandbox, `CLIENT` defaulting to `demo`; `make sandbox-reset` SHALL run the sandbox with `--reset`.

#### Scenario: A command runs in the sandbox

- **WHEN** a contributor lists `make -n sandbox SANDBOX=/tmp/sb CMD="fct config demo"`
- **THEN** it runs `scripts/dev/sandbox` with `--dir /tmp/sb` and `fct config demo`

#### Scenario: Preview launches the demo client

- **WHEN** a contributor lists `make -n preview`
- **THEN** it runs `scripts/dev/sandbox` with `fct demo`

#### Scenario: Reset goes through the script

- **WHEN** a contributor lists `make -n sandbox-reset`
- **THEN** it runs `scripts/dev/sandbox` with `--reset`

### Requirement: The fake claude answers the version check

The fake `claude` SHALL answer `--version` with a version at or above the minimum Claude Code version Factotum requires, so the launcher's version check passes. A `FAKE_CLAUDE_VERSION` environment value SHALL replace that version.

#### Scenario: Default version passes

- **WHEN** `scripts/dev/fake-claude --version` runs
- **THEN** it exits 0 and its first `X.Y.Z` is at or above Factotum's minimum Claude Code version

#### Scenario: An old version can be forced

- **WHEN** `FAKE_CLAUDE_VERSION=1.0.0 scripts/dev/fake-claude --version` runs
- **THEN** the output contains `1.0.0`

### Requirement: The fake claude shows what it was launched with

Run with any other arguments, the fake `claude` SHALL print a `fake claude:` marker line, then each argument, then the content of the file named after `--settings` when that file exists, and exit 0 without starting a session. When `FAKE_CLAUDE_LOG` names a file, it SHALL write the full argument list there as a JSON array.

#### Scenario: Arguments and settings are printed

- **WHEN** the fake `claude` runs with `--model=sonnet --settings <file>` and the file holds `{"k": 1}`
- **THEN** the output holds `fake claude:`, `--model=sonnet` and `{"k": 1}`, and the exit code is 0

#### Scenario: The full argument list is logged

- **WHEN** the fake `claude` runs with `FAKE_CLAUDE_LOG=<path>` and the arguments `a` and `b c`
- **THEN** `<path>` holds the JSON array `["a", "b c"]`

### Requirement: The sandbox keeps the real home untouched

`scripts/dev/sandbox` SHALL run every command with `HOME` set to a home inside the sandbox folder, and SHALL write nothing to the caller's real home.

#### Scenario: The real home stays empty

- **WHEN** `scripts/dev/sandbox --dir <sandbox> true` runs with `HOME` set to an empty folder
- **THEN** that folder is still empty afterwards and `<sandbox>/home` exists

### Requirement: The sandbox has a demo client

On first use, the sandbox SHALL create a client named `demo` inside its home with the default answers, and SHALL leave an existing `demo` client as it is on later runs.

#### Scenario: Demo is created once

- **WHEN** `scripts/dev/sandbox --dir <sandbox> true` runs twice
- **THEN** both runs exit 0 and `<sandbox>/home/.factotum/clients/demo` is a folder

### Requirement: The sandbox runs this checkout with the fake claude

Inside the sandbox, `factotum` and `fct` SHALL run the checkout the script belongs to, and `claude` SHALL always be the fake `claude`.

#### Scenario: A launch reaches the fake claude

- **WHEN** `scripts/dev/sandbox --dir <sandbox> fct demo` runs
- **THEN** it exits 0, the output holds `fake claude:`, and the `--settings` path it prints is inside `<sandbox>`

### Requirement: The sandbox refuses unsafe folders

The sandbox SHALL refuse, with a non-zero exit and nothing written or deleted, a folder that is the caller's home, or a non-empty folder it did not make. `--reset` SHALL delete and rebuild only a folder the sandbox made.

#### Scenario: The real home is refused

- **WHEN** `scripts/dev/sandbox --dir "$HOME" true` runs with `HOME` set to a temporary folder holding one file
- **THEN** it exits non-zero and that folder holds only the same file

#### Scenario: Reset refuses a foreign folder

- **WHEN** `scripts/dev/sandbox --dir <folder> --reset true` runs on a non-empty folder the sandbox did not make
- **THEN** it exits non-zero and every file in the folder is still there

#### Scenario: Reset rebuilds a sandbox

- **WHEN** a file is added under `<sandbox>/home` and `scripts/dev/sandbox --dir <sandbox> --reset true` runs
- **THEN** it exits 0, the added file is gone and the `demo` client exists again

### Requirement: CI checks the sandbox script's syntax

The CI workflow's shell syntax check SHALL include `scripts/dev/sandbox`.

#### Scenario: CI names the script

- **WHEN** `.github/workflows/ci.yml` is read
- **THEN** its `bash -n` line names `scripts/dev/sandbox`

### Requirement: The docs lead with make

`docs/development.md` SHALL present the `make` targets before the raw commands and describe the sandbox and the fake `claude`, and `CONTRIBUTING.md` SHALL name `make check`, in lowercase prose.

#### Scenario: The docs name the targets

- **WHEN** `docs/development.md` and `CONTRIBUTING.md` are read
- **THEN** `docs/development.md` contains `make check`, `make sandbox`, `make preview` and `scripts/dev/fake-claude`, with `make check` before `python3 -m unittest`, `CONTRIBUTING.md` contains `make check`, and `python3 scripts/lowercase_docs.py --check` passes
