# Proposal

## Why

The tap `antch57/homebrew-tap` already holds the live `factotum-beta.rb`, and the release workflow rewrites only that copy. The repo's `factotum-beta.rb` is a placeholder seed (`OWNER/REPO`, `v0.0.0`) that the workflow copies only when the tap lacks the file, so it never ships. It still has to be kept in step with `factotum.rb` by hand. The user wants the beta formula to live in the tap alone.

## What Changes

- Delete `factotum-beta.rb` from the factotum repo. The tap's `factotum-beta.rb` becomes the only copy. `factotum.rb` stays as the stable seed.
- The `homebrew` job's "Seed missing formulas" step copies a seed only when one exists in the repo. If the tap lacks a target formula and the repo has no seed, a beta release fails with an error naming the formula, while a stable release skips that formula with a warning so it cannot block `factotum.rb`. Today it would fail on a bare `cp`.
- Routing is unchanged. A beta release still opens a tap PR that bumps `factotum-beta.rb`'s url, sha256 and homepage. A stable release still bumps it when stable is newer. The job still reads `homebrew-tap/factotum-beta.rb` for that check.
- Drop `factotum-beta.rb` from `scripts/package.py`'s `ARCHIVE_EXCLUDED_FILES`. Drop the tests that compared the beta seed with the stable seed. Tests that used the beta seed as a fixture use the stable seed instead.
- Add the caveats line `Run \`factotum setup\` once to check the plugins factotum relies on.` to `factotum.rb`'s caveats, next to the Claude Code version line. `docs/install.md` already tells users to run `factotum setup` after installing, and `brew` prints caveats right at that moment. The live formulas get the same line through one tap PR (see Impact).
- Docs: `docs/release.md` ("homebrew formulas" section) and `docs/development.md` (layout table) say the beta formula lives only in the tap. Remove the outdated sentence saying the live `factotum.rb` needs `conflicts_with` added by hand, because the tap's copy already has it.

Not in scope: why the beta formula looks stale. The tap is at v0.1.0 because tap PRs #34-#37 (v0.1.1-beta.1..4) are open and unmerged. The workflow did run: with `RELEASE_TOKEN` set, the push run skips `homebrew` and the `release` event run does the work. That is a merge action for the user (see design.md), not a code change.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `release-channels`: the repo no longer carries a beta formula seed. The beta formula is kept only in the tap. The seed step fails clearly for a formula that has neither a tap copy nor a seed. The stable seed's caveats point at `factotum setup`. The formula-name requirement no longer expects `factotum-beta.rb` in the repo.

## Impact

- Repo files: `factotum-beta.rb` (deleted), `factotum.rb`, `.github/workflows/release.yml` (homebrew job, seed step), `scripts/package.py`, `tests/test_package.py`, `docs/release.md`, `docs/development.md`.
- Unchanged: `scripts/update_homebrew_formula.py`. Routing and the `--beta-formula` guard read the tap copy already.
- Tap `antch57/homebrew-tap`: nothing has to change there for the move itself. To ship the caveats line, the user needs to approve one tap PR that adds it to both live formulas. The same PR can fix the beta formula's stale placeholder comment and add the beta install line to the tap README. That PR is a follow-up outside this repo and needs the user's yes.
- Users: no change to `brew install antch57/tap/factotum-beta` or to upgrades.
