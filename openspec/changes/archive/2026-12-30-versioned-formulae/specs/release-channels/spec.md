## MODIFIED Requirements

### Requirement: The tap update is routed by channel

For a beta version the tap update MUST target only `factotum-beta.rb`. For a stable version it MUST target `factotum.rb` and `factotum-beta.rb`, so the beta formula never trails stable. The tap alias `Aliases/fct` MUST point at `Formula/factotum.rb` and the alias `Aliases/fct-beta` at `Formula/factotum-beta.rb`.

#### Scenario: A beta version targets only the beta formula

- **WHEN** the formula targets are asked for version `0.2.0-beta.1`
- **THEN** the answer is exactly `factotum-beta.rb`.

#### Scenario: A stable version targets both formulas

- **WHEN** the formula targets are asked for version `0.2.0`
- **THEN** the answer is exactly `factotum.rb` and `factotum-beta.rb`, in that order.

#### Scenario: The tap job accepts beta tags and keeps the alias on stable

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its tag check and the "Move the formulas into Formula/" step are read
- **THEN** the tag check accepts `vX.Y.Z-beta.N` as well as `vX.Y.Z`
- **AND** the step links `Aliases/fct` to `../Formula/factotum.rb` and `Aliases/fct-beta` to `../Formula/factotum-beta.rb`
- **AND** the workflow contains no `../factotum.rb`.

#### Scenario: The tap job reads the renamed beta formula

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** its target selection step is read
- **THEN** it passes `--beta-formula homebrew-tap/Formula/factotum-beta.rb`
- **AND** the workflow does not contain `factotum@beta`.

### Requirement: The tap owns every formula

The repository MUST NOT carry a Homebrew formula file. `antch57/homebrew-tap` holds the only copies of `factotum.rb`, `factotum-beta.rb` and the versioned `factotum@<version>.rb`, all in `Formula/`. The `homebrew` job MUST NOT copy any formula into the tap: it updates the channel formulae in place, generates versioned ones from the tap's own channel formula, and its update, pull request, merge and cleanup steps read the list chosen by "Select formulas to update".

#### Scenario: The repository carries no formula file

- **WHEN** the repository root is listed
- **THEN** it contains no file ending in `.rb`.

#### Scenario: The homebrew job never copies a formula into the tap

- **GIVEN** `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** it does not contain `cp "$target"`
- **AND** it does not contain the word `seed` in any case.

#### Scenario: Update and pull request steps read the selected targets

- **GIVEN** `.github/workflows/release.yml`
- **WHEN** the text after the "Select formulas to update" step's `name:` line is read
- **THEN** `TARGETS: ${{ steps.targets.outputs.list }}` appears exactly four times: in the update, pull request, merge and cleanup steps.

### Requirement: Tap formula names load in Homebrew

The tap formula names `factotum`, `factotum-beta` and every versioned name `factotum@<version>` MUST map to valid Ruby class names under Homebrew's class-name rule: capitalize the name, upper-case the character after each `-`, `_`, `.` or space and drop the separator, replace `+` with `x`, and turn `@` into `AT` only when a digit follows.

#### Scenario: The stable formula name maps to its class

- **WHEN** Homebrew's class-name rule is applied to `factotum`
- **THEN** the result is `Factotum`.

#### Scenario: The beta formula name maps to its class

- **WHEN** Homebrew's class-name rule is applied to `factotum-beta`
- **THEN** the result is `FactotumBeta`.

#### Scenario: The rule rejects the old beta name

- **WHEN** Homebrew's class-name rule is applied to `factotum@beta`
- **THEN** the result is `Factotum@beta`, which is not a valid Ruby class name
- **AND** applying it to `factotum@2` gives `FactotumAT2`.

#### Scenario: Versioned names map to the class the script writes

- **WHEN** Homebrew's class-name rule is applied to `factotum@0.2.0` and to `factotum@0.2.0-beta.6`
- **THEN** the results are `FactotumAT020` and `FactotumAT020Beta6`
- **AND** each equals the class name `scripts/update_homebrew_formula.py` writes for versions `0.2.0` and `0.2.0-beta.6`.

### Requirement: Tap pull requests change only the release files

A tap pull request MUST pass the file check only when it changes at least one file and every changed file is one of the names given or `Aliases/fct`. Names are compared as given, so a `Formula/` path matches only itself. The check MUST exit non-zero and name each other file.

#### Scenario: Targets and the alias pass

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum.rb factotum-beta.rb` reads `factotum.rb`, `factotum-beta.rb` and `Aliases/fct` on stdin, one per line
- **THEN** it exits 0.

#### Scenario: An unexpected file fails

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum-beta.rb` reads `factotum-beta.rb` and `README.md` on stdin
- **THEN** it exits non-zero
- **AND** its stderr contains `README.md`.

#### Scenario: A non-target formula fails

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum-beta.rb` reads `factotum.rb` on stdin
- **THEN** it exits non-zero
- **AND** its stderr contains `factotum.rb`.

#### Scenario: No changed files fails

- **WHEN** `scripts/update_homebrew_formula.py --check-files factotum.rb` reads nothing on stdin
- **THEN** it exits non-zero.

#### Scenario: Formula paths, versioned files and both aliases pass

- **WHEN** `scripts/update_homebrew_formula.py --check-files Formula/factotum-beta.rb Formula/factotum@0.2.0-beta.6.rb Aliases/fct-beta` reads those three names and `Aliases/fct` on stdin
- **THEN** it exits 0
- **AND** the same check exits non-zero naming `factotum-beta.rb` when stdin also holds the root path `factotum-beta.rb`.

### Requirement: A tap formula never moves back to an older version

A formula whose tap copy holds a strictly newer version than the release MUST be dropped from the targets with a stderr warning naming it and both versions; one at the same version MUST still be selected. When no target is left the select step MUST warn, and later tap steps MUST be skipped only when no versioned formula is missing either.

#### Scenario: A stable release older than the tap's stable formula selects nothing

- **GIVEN** a stable formula and a beta formula both at `0.2.1`
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.2.0 --beta-formula <beta> --stable-formula <stable>` runs
- **THEN** it exits 0 and prints nothing on stdout
- **AND** its stderr contains `factotum.rb` and `0.2.1`.

#### Scenario: A beta release older than the tap's beta formula selects nothing

- **GIVEN** a beta formula at `0.3.0-beta.2`
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.3.0-beta.1 --beta-formula <beta>` runs
- **THEN** it exits 0 and prints nothing on stdout
- **AND** its stderr contains `factotum-beta.rb` and `0.3.0-beta.2`.

#### Scenario: A release at the tap's version is still selected

- **GIVEN** a stable formula at `0.2.1` and a beta formula at `0.2.1-beta.3`
- **WHEN** `scripts/update_homebrew_formula.py --targets 0.2.1 --beta-formula <beta> --stable-formula <stable>` runs
- **THEN** it prints exactly `factotum.rb` and `factotum-beta.rb`, one per line.

#### Scenario: An empty selection skips every later tap step

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** the "Select formulas to update" call passes `--stable-formula homebrew-tap/Formula/factotum.rb` and the workflow still contains `--targets` exactly once
- **AND** the step emits a `::warning::` containing `newer` when the list is empty
- **AND** every step after it has an `if:` containing `steps.targets.outputs.list != '' || steps.versioned.outputs.list != ''`, except "Close superseded Homebrew pull requests", whose `if:` stays `steps.targets.outputs.list != ''`.

## ADDED Requirements

### Requirement: The tap formulas live in Formula/

Right after the tap checkout, the `homebrew` job MUST run "Move the formulas into Formula/", with no `if:`. It MUST create `Formula/`, `git mv` each of `factotum.rb` and `factotum-beta.rb` from the tap root into `Formula/` only when the root file exists, and point both aliases at the `Formula/` copies, so a run on an already moved tap changes nothing.

#### Scenario: The move step runs first and moves only root files that exist

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** the "Move the formulas into Formula/" step is read
- **THEN** it comes after the tap checkout and before "Select versioned formulas to add", and has no `if:`
- **AND** it runs `mkdir -p` on `Formula`, and each `git mv` of `factotum.rb` or `factotum-beta.rb` into `Formula/` is guarded by a test that the root file exists
- **AND** it creates the aliases with `ln -sfn`
- **AND** the workflow no longer contains the step "Add the fct alias when missing".

#### Scenario: Later tap steps read formulas from Formula/

- **GIVEN** the "Update Homebrew formula" step
- **WHEN** it is read
- **THEN** it passes `--formula "homebrew-tap/Formula/$target"`.

### Requirement: The pull request step rebuilds the branch from main

The "Open Homebrew formula pull request" step MUST stage the job's changes on top of the tap's `origin/main`, staging `Formula` and `Aliases` as a whole. When the remote branch `factotum/v<version>` exists it MUST move onto it with `git reset --soft` before committing, so a rerun fast-forwards that branch to the freshly built tree. The skip check MUST compare the whole tree with `origin/main`.

#### Scenario: The pull request step stages the folders and never switches onto the old branch

- **GIVEN** the "Open Homebrew formula pull request" step
- **WHEN** it is read
- **THEN** it runs `git add -A Formula Aliases`
- **AND** it runs `git reset --soft` onto the remote branch when that branch exists
- **AND** it contains no `git switch --track` and no `git push --force`.

#### Scenario: The skip check compares the whole tree

- **GIVEN** the "Open Homebrew formula pull request" step
- **WHEN** it is read
- **THEN** it contains `git diff --quiet origin/main HEAD` with no `--` path list after it.

### Requirement: The merge step verifies a moved formula

The merge step MUST read each formula's base from `origin/main:Formula/<name>`, or from `origin/main:<name>` while main still has the root layout. While main has the root layout it MUST also allow the root and `Formula/` paths of both channel formulae in the file check, and fail, leaving the pull request open, when a moved formula that is not a target differs from main's copy.

#### Scenario: The merge step falls back to the root base

- **GIVEN** the "Verify and merge the Homebrew pull request" step
- **WHEN** it is read
- **THEN** it checks for `origin/main:Formula/` and otherwise reads the base from the root path
- **AND** it passes `Formula/$target` to `--verify --formula`.

#### Scenario: A moved formula that is not a target must be unchanged

- **GIVEN** the "Verify and merge the Homebrew pull request" step
- **WHEN** it is read
- **THEN** while main has the root layout, it compares each moved non-target channel formula with main's root copy using `cmp`
- **AND** a difference emits an `::error::` naming the pull request followed by `exit 1`, before `gh pr merge`.

### Requirement: Versioned formulae are generated from the channel formula

For a release version `V`, `factotum@V.rb` MUST equal the channel formula for `V` (`factotum-beta.rb` for a beta, else `factotum.rb`) with `url`, `sha256` and `homepage` rewritten, the class named from `factotum@V`, and `conflicts_with` replaced by `keg_only :versioned_formula`; every other line stays. A base without `conflicts_with` MUST fail, and the write MUST refuse a file name other than `factotum@V.rb`.

#### Scenario: A stable versioned formula is generated

- **GIVEN** a stable base formula with class `Factotum`, one `conflicts_with "factotum-beta", ...` line and an `install` block
- **WHEN** `scripts/update_homebrew_formula.py --versioned --formula <dir>/factotum@0.2.0.rb --base <base> --version 0.2.0 --sha256 <a x 64> --repository acme/factotum` runs
- **THEN** it exits 0 and writes `<dir>/factotum@0.2.0.rb`
- **AND** the file starts with `class FactotumAT020 < Formula`, contains `keg_only :versioned_formula` where the `conflicts_with` line was, contains no `conflicts_with`, names `https://github.com/acme/factotum/releases/download/v0.2.0/factotum-0.2.0.tar.gz` and the checksum, and keeps the `install` block unchanged.

#### Scenario: A beta versioned formula is generated

- **GIVEN** a beta base formula with class `FactotumBeta` and one `conflicts_with "factotum", ...` line
- **WHEN** the versioned text is generated for `0.2.0-beta.6`
- **THEN** its class line is `class FactotumAT020Beta6 < Formula`
- **AND** its url ends in `/v0.2.0-beta.6/factotum-0.2.0-beta.6.tar.gz`.

#### Scenario: A base without conflicts_with fails

- **GIVEN** a base formula with no `conflicts_with` line
- **WHEN** the versioned text is generated for `0.2.0`
- **THEN** it raises an error that names `conflicts_with`.

#### Scenario: A file name that does not match the version fails

- **WHEN** `scripts/update_homebrew_formula.py --versioned --formula <dir>/factotum@0.1.0.rb --base <base> --version 0.2.0 --sha256 <a x 64> --repository acme/factotum` runs
- **THEN** it exits non-zero, its stderr contains `factotum@0.2.0.rb`, and no file is written.

### Requirement: A versioned formula is never rewritten

Writing a versioned formula whose file already exists MUST leave it untouched: when its content equals the generated text the write succeeds as a no-op, otherwise it MUST exit non-zero and name the file. A versioned formula already on the tap's `main` MUST NOT be selected again, and the merge step MUST fail, leaving the pull request open, when a versioned file it adds already exists on the tap's `main`.

#### Scenario: Writing over an identical file is a no-op

- **GIVEN** `<dir>/factotum@0.2.0.rb` written by the versioned write for `0.2.0` with checksum `a` x 64
- **WHEN** the same write runs again
- **THEN** it exits 0 and the file content is unchanged.

#### Scenario: Writing over a different file fails

- **GIVEN** `<dir>/factotum@0.2.0.rb` holding other content
- **WHEN** the versioned write for `0.2.0` runs
- **THEN** it exits non-zero, its stderr contains `factotum@0.2.0.rb`, and the file content is unchanged.

#### Scenario: The merge step refuses a versioned file already on main

- **GIVEN** the "Verify and merge the Homebrew pull request" step in `.github/workflows/release.yml`
- **WHEN** it is read
- **THEN** for each versioned file it checks whether `origin/main:Formula/factotum@<version>.rb` exists, and when it does it emits an `::error::` naming the pull request and exits 1 before `gh pr merge`.

### Requirement: Missing versioned formulae are selected for every published release

The missing-versions selection MUST print one `<version>:<sha256>` line per published release whose `factotum@<version>.rb` is not in the given tap folder: the current release first with its computed checksum, then the others once each with their recorded digest. Other tags MUST be ignored, and a release without a usable digest MUST be skipped with a stderr warning naming its tag.

#### Scenario: The current release comes first with its computed checksum

- **GIVEN** an empty tap directory and input lines `v0.2.0 sha256:<c x 64>` and `v0.1.0 sha256:<b x 64>`
- **WHEN** `scripts/update_homebrew_formula.py --missing-versions 0.2.0 <a x 64> --tap <dir>` runs
- **THEN** it prints exactly `0.2.0:<a x 64>` then `0.1.0:<b x 64>`.

#### Scenario: A version already in the tap is not printed

- **GIVEN** a tap directory holding `factotum@0.1.0.rb` and input line `v0.1.0 sha256:<b x 64>`
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it prints exactly `0.2.0:<a x 64>`.

#### Scenario: The current release already in the tap is not printed

- **GIVEN** a tap directory holding `factotum@0.2.0.rb` and empty input
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it exits 0 and prints nothing.

#### Scenario: A release without a digest is skipped with a warning

- **GIVEN** an empty tap directory and input lines `v0.1.0` (no digest) and `v0.0.1 sha256:<d x 64>`
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it prints exactly `0.2.0:<a x 64>` then `0.0.1:<d x 64>`
- **AND** its stderr contains `v0.1.0`.

#### Scenario: Other tags are ignored

- **GIVEN** an empty tap directory and input lines `v0.2.0-rc.1 sha256:<b x 64>` and `docs-site sha256:<b x 64>`
- **WHEN** the selection runs for current release `0.2.0`
- **THEN** it prints exactly `0.2.0:<a x 64>`.

### Requirement: The homebrew job adds every missing versioned formula

Before "Select formulas to update", the `homebrew` job MUST run "Select versioned formulas to add" (`id: versioned`), which feeds every published release and its asset digest to the missing-versions selection over `Formula/`; a failed release listing MUST only warn. The pull request step MUST write each selected versioned formula into `Formula/` from the tap's `origin/main` channel formula.

#### Scenario: The versioned selection step reads every release page

- **GIVEN** the `homebrew` job in `.github/workflows/release.yml`
- **WHEN** the "Select versioned formulas to add" step is read
- **THEN** it has `id: versioned`, comes after "Move the formulas into Formula/" and before "Select formulas to update", and has no `if:`
- **AND** it calls `gh api --paginate` on `repos/${GITHUB_REPOSITORY}/releases` with `GH_TOKEN: ${{ github.token }}`, skips drafts, and pipes to `--missing-versions "$VERSION" "$SHA256" --tap homebrew-tap/Formula`
- **AND** it writes `list=` to `$GITHUB_OUTPUT`.

#### Scenario: A failed release listing only warns

- **GIVEN** the "Select versioned formulas to add" step
- **WHEN** it is read
- **THEN** a failing `gh api` call leads to a `::warning::` that is not followed by `exit 1`, and the selection still runs.

#### Scenario: The pull request step writes versioned files into Formula/

- **GIVEN** the "Open Homebrew formula pull request" step
- **WHEN** it is read
- **THEN** it reads `VERSIONED: ${{ steps.versioned.outputs.list }}`
- **AND** it runs `--versioned --formula "Formula/factotum@$version.rb"` with a `--base` read by `git show` from `origin/main`, before `git add -A Formula Aliases`.

### Requirement: Versioned formulae in the tap pull request are verified

A versioned formula in the tap pull request MUST pass verification only when it is named `factotum@<version>.rb` and equals, byte for byte, the text generated from the tap's `main` channel formula for that version and checksum; otherwise verification MUST fail naming the mismatch. The merge step MUST verify every selected versioned file before the merge.

#### Scenario: A generated versioned formula verifies

- **GIVEN** `factotum@0.2.0.rb` written by the versioned write for `0.2.0`, checksum `a` x 64, `acme/factotum`, from base `<base>`
- **WHEN** `scripts/update_homebrew_formula.py --verify --versioned --formula <path> --base <base> --version 0.2.0 --sha256 <a x 64> --repository acme/factotum` runs
- **THEN** it exits 0.

#### Scenario: A versioned formula with a wrong checksum fails

- **GIVEN** the same file
- **WHEN** verification runs with checksum `c` x 64
- **THEN** it exits non-zero and its stderr contains `sha256` and the path.

#### Scenario: A versioned formula with an extra line fails

- **GIVEN** the same file with `  depends_on "curl"` added
- **WHEN** verification runs with checksum `a` x 64
- **THEN** it exits non-zero and its stderr contains `formula`.

#### Scenario: A versioned formula under another version's name fails

- **GIVEN** the same content saved as `factotum@0.1.0.rb`
- **WHEN** verification runs with version `0.2.0`
- **THEN** it exits non-zero and its stderr contains `name`.

#### Scenario: The merge step verifies each versioned file

- **GIVEN** the "Verify and merge the Homebrew pull request" step
- **WHEN** it is read
- **THEN** it reads `VERSIONED: ${{ steps.versioned.outputs.list }}`, passes each `Formula/factotum@<version>.rb` and `Aliases/fct-beta` to `--check-files` with the `Formula/` targets, and runs `--verify --versioned` for each versioned file before `gh pr merge`
- **AND** its `if:` is `(steps.targets.outputs.list != '' || steps.versioned.outputs.list != '') && steps.pr.outputs.skipped != 'true'`.

### Requirement: Install docs describe specific versions and fct on beta

`docs/install.md` MUST say how to install, run and link a specific stable or beta version, that versioned formulae are keg-only, and that `fct-beta` installs the beta formula. `docs/release.md` MUST say the formulae live in the tap's `Formula/`, each release adds its versioned formula, missing versions are backfilled, and a versioned formula is never rewritten. `README.md` MUST mention installing a specific version.

#### Scenario: Install docs cover a specific version and fct-beta

- **WHEN** `docs/install.md` is read
- **THEN** it contains `factotum@`, `keg-only`, `brew --prefix`, `brew link --force` and `fct-beta`.

#### Scenario: Release docs cover the folder, versioned formulae and backfill

- **WHEN** `docs/release.md` is read
- **THEN** it contains `Formula/`, `factotum@<version>.rb`, `keg_only :versioned_formula`, `backfill`, `never rewritten` and `Aliases/fct-beta`.

#### Scenario: The readme mentions specific versions

- **WHEN** `README.md` is read
- **THEN** it contains `factotum@`.
