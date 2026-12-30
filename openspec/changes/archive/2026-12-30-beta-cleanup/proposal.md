# Proposal: beta-cleanup

## Why

The versioned-formulae and tap-auto-merge work left small loose ends on `beta`. The tap job
merges a pull request without checking where the `fct` and `fct-beta` alias links point. A failed
tap commit or push stops the job with no `::error::` line. One help text is vague, and a few docs
lines are too long to read or edit. Fixing them now keeps the release path tidy while the release
workflow is paused for the history fix.

## What Changes

- The tap job's merge step checks that `Aliases/fct` and `Aliases/fct-beta` in the pull request
  head are symlinks to `../Formula/factotum.rb` and `../Formula/factotum-beta.rb`. If either is
  wrong, it fails with an `::error::` naming the pull request and leaves the pull request open.
- The tap job's pull request step reports an `::error::` when `git commit` or `git push` fails.
- The `--check-files` help text in `scripts/update_homebrew_formula.py` says what the option
  really allows: every path given on the command line, plus `Aliases/fct`. The check itself does
  not change.
- `AGENTS.md` says what the `fct` and `fct-beta` aliases are and which formula each points at.
- Over-long lines in `AGENTS.md`, `docs/index.md`, `docs/release.md` and
  `docs/guides/connectors.md` are wrapped, and one run-on sentence is split. The rendered text
  stays the same.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-channels`:
  - Two added requirements. The merge step checks the alias link targets, and the pull request
    step reports a failed commit or push with an error.
  - Two wording corrections, with no behavior change:
    - The tap-token scenario now allows the `github.token` release listing in "Select versioned
      formulas to add".
    - The stable-routing sentence now points at the rules that drop a target.

## Impact

- `.github/workflows/release.yml`: the "Open Homebrew formula pull request" and "Verify and merge
  the Homebrew pull request" steps of the `homebrew` job.
- `scripts/update_homebrew_formula.py`: one help string in `main()`.
- `AGENTS.md` (and `CLAUDE.md`, a symlink to it), `docs/index.md`, `docs/release.md`,
  `docs/guides/connectors.md`: wording and line breaks only.
- Releases: the commits are `chore(scripts)`, `ci(release)` twice, and `docs`. None is `feat` or
  `fix`, so the change cuts no release.
- No overlap with `version-switch`. That change owns `factotum.py`, `tests/test_core.py`,
  `docs/install.md`, `docs/reference/commands.md`, `README.md` and `VersionedFormulaDocsTest`.
