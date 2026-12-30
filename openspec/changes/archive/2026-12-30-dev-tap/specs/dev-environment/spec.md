## MODIFIED Requirements

### Requirement: Make with no target lists the targets

Running `make` with no target SHALL print every local dev target (`check`, `test`, `lowercase`, `docs`, `sandbox`, `preview`, `sandbox-reset`, `dev-tap`, `dev-tap-clean`) with one line each, and run no check.

#### Scenario: Bare make prints help

- **WHEN** a contributor runs `make` in the checkout
- **THEN** the output names `check`, `test`, `lowercase`, `docs`, `sandbox`, `preview`, `sandbox-reset`, `dev-tap` and `dev-tap-clean`, and the exit code is 0

## ADDED Requirements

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
