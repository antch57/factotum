# dev-environment Specification

## Purpose

Gives contributors a local working setup in the checkout, driven by `make`: one command that runs every CI check, a stand-in `claude` that previews a launch, and a throwaway home for trying the launcher without touching the real one.

## Requirements

### Requirement: Make with no target lists the targets

Running `make` with no target SHALL print every local dev target (`check`, `test`, `lowercase`, `docs`, `sandbox`, `preview`, `sandbox-reset`, `dev-tap`, `dev-tap-clean`) with one line each, and run no check.

#### Scenario: Bare make prints help

- **WHEN** a contributor runs `make` in the checkout
- **THEN** the output names `check`, `test`, `lowercase`, `docs`, `sandbox`, `preview`, `sandbox-reset`, `dev-tap` and `dev-tap-clean`, and the exit code is 0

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

### Requirement: Make drives the dev tap

`make dev-tap` SHALL run the dev tap script with the `SANDBOX` folder, and `make dev-tap-clean` SHALL run it with `--clean`.

#### Scenario: The dev tap uses the sandbox folder

- **WHEN** a contributor lists `make -n dev-tap SANDBOX=/tmp/sb`
- **THEN** it runs `scripts/dev/tap` with `--dir "/tmp/sb"`

#### Scenario: Clean goes through the script

- **WHEN** a contributor lists `make -n dev-tap-clean`
- **THEN** it runs `scripts/dev/tap` with `--clean`

### Requirement: The dev tap mirrors the real tap layout

`scripts/dev/tap --dir <sandbox>` SHALL write a git repository at `<sandbox>/tap/repo` holding `Formula/factotum.rb`, `Formula/factotum-beta.rb`, one keg-only `Formula/factotum@<version>.rb` for each of the dev versions `0.0.1` and `0.0.2-beta.1`, and the links `Aliases/fct` to `../Formula/factotum.rb` and `Aliases/fct-beta` to `../Formula/factotum-beta.rb`.

#### Scenario: The layout is written

- **WHEN** `scripts/dev/tap --dir <sandbox>` runs with a stub `brew` that reports no installed formula
- **THEN** it exits 0, the four formula files exist under `<sandbox>/tap/repo/Formula`, `Aliases/fct` and `Aliases/fct-beta` are symlinks to `../Formula/factotum.rb` and `../Formula/factotum-beta.rb`, and `git -C <sandbox>/tap/repo log` shows a commit

#### Scenario: Versioned formulae are keg-only

- **WHEN** `scripts/dev/tap --dir <sandbox>` runs with a stub `brew` that reports no installed formula
- **THEN** `factotum@0.0.1.rb` and `factotum@0.0.2-beta.1.rb` each contain `keg_only :versioned_formula` and no `conflicts_with`

### Requirement: The dev tap installs the working tree from a local archive

Every dev tap formula SHALL download a `file://` archive inside the sandbox folder, built from the checkout's working tree, with a `sha256` that matches that file. The dev tap SHALL push, publish or download nothing of factotum's.

#### Scenario: Urls are local and checksums match

- **WHEN** `scripts/dev/tap --dir <sandbox>` runs with a stub `brew` that reports no installed formula
- **THEN** each formula's `url` is a `file://` URL of an existing file inside `<sandbox>`, and its `sha256` equals that file's SHA-256

### Requirement: The dev tap installs every switch target with brew

After writing the tap, the script SHALL tap it as `factotum-dev/tap` from `<sandbox>/tap/repo`, install `factotum`, unlink it, install `factotum-beta` and install each versioned formula, all by their `factotum-dev/tap/` names, so `factotum-beta` is linked at the end. No brew call SHALL name `antch57/tap`.

#### Scenario: Brew is called in order

- **WHEN** `scripts/dev/tap --dir <sandbox>` runs with a stub `brew` that logs its calls and reports no installed formula
- **THEN** the log holds, in this order, `tap factotum-dev/tap <sandbox>/tap/repo`, `install factotum-dev/tap/factotum`, `unlink factotum`, `install factotum-dev/tap/factotum-beta`, and installs of `factotum-dev/tap/factotum@0.0.1` and `factotum-dev/tap/factotum@0.0.2-beta.1`, and no line names `antch57/tap`

### Requirement: The dev tap refuses a factotum from another tap

When a `factotum`, `factotum-beta` or `factotum@<version>` keg is installed and its install receipt does not name `factotum-dev/tap` (or it has no readable receipt), the script SHALL exit non-zero, name the keg and the `brew uninstall` command that frees it, and SHALL NOT tap, install, unlink or write the tap folder.

#### Scenario: A foreign keg stops the build

- **WHEN** the stub `brew`'s cellar holds a `factotum-beta` keg whose receipt names `antch57/tap`, and `scripts/dev/tap --dir <sandbox>` runs
- **THEN** the exit code is non-zero, stderr names `factotum-beta` and `brew uninstall`, the log has no `tap`, `install` or `unlink` line, and `<sandbox>/tap` does not exist

### Requirement: The dev tap is torn down cleanly

`scripts/dev/tap --dir <sandbox> --clean` SHALL uninstall only the factotum kegs whose receipt names `factotum-dev/tap`, untap `factotum-dev/tap` when it is tapped, delete `<sandbox>/tap`, and exit 0. A rerun of `make dev-tap` SHALL do this first.

#### Scenario: Clean removes only the dev tap's kegs

- **WHEN** the stub `brew`'s cellar holds a `factotum@0.0.1` keg from `factotum-dev/tap` and a `factotum` keg from `antch57/tap`, the stub lists `factotum-dev/tap` as tapped, and `scripts/dev/tap --dir <sandbox> --clean` runs
- **THEN** it exits 0, the log has exactly one `uninstall` line and it names `factotum@0.0.1`, the log has `untap factotum-dev/tap`, and `<sandbox>/tap` does not exist

### Requirement: The dev tap keeps to the sandbox folder

The dev tap script SHALL apply the sandbox's folder rules to `--dir`, refusing with a non-zero exit, no brew call and nothing written or deleted, a folder that is or contains the caller's home, a folder inside `~/.factotum` or `~/.claude`, or a non-empty folder the sandbox did not make.

#### Scenario: The home folder is refused

- **WHEN** `scripts/dev/tap --dir "$HOME"` runs with `HOME` set to a temporary folder holding one file and a stub `brew` that logs its calls
- **THEN** the exit code is non-zero, the folder holds only the same file, and the log is empty

### Requirement: The docs describe the dev tap

`docs/development.md` SHALL list `make dev-tap` and `make dev-tap-clean`, name the `factotum-dev/tap` tap and the refusal of a factotum from another tap, and no longer call the dev tap planned, in lowercase prose.

#### Scenario: The docs name the dev tap

- **WHEN** `docs/development.md` is read
- **THEN** it contains `make dev-tap`, `make dev-tap-clean` and `factotum-dev/tap`, it does not contain `planned but does not exist yet`, and `python3 scripts/lowercase_docs.py --check` passes
