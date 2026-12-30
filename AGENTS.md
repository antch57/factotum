# Factotum repo guide

Patterns specific to this repo. `CLAUDE.md` is a symlink to this file. Details live in
`CONTRIBUTING.md`, `docs/release.md` and `docs/development.md`.

## Branches

- Feature branches start from `beta` and open a PR into `beta`, squash merged.
- Promote `beta` to `main` with a PR merged by a merge commit; that cuts the stable release.
- Hotfixes: fix branch from `main`, PR to `main` (merge commit). Then `beta` is resynced by the
  `sync-beta` workflow (fast-forward when behind; on divergence, a PR that auto-merges by merge
  commit when `RELEASE_TOKEN` is set, and a failed run if it conflicts; never forced).
- Never push straight to `main` or `beta`. The repo setting deletes branches after merge.

## Releases

- semantic-release reads commit types: `feat` minor, `fix` patch, `!` or `BREAKING CHANGE:` major.
- `beta` only tags and publishes a GitHub prerelease (no changelog, no `VERSION` bump). Stable
  updates `VERSION`, the plugin manifests and `CHANGELOG.md`. Never edit those by hand.
- `docs`, `chore`, `ci`, `refactor`, `test` and `build` commits release nothing.
- Tap formulas live in the tap's `Formula/` folder: `factotum` and `factotum-beta` (Homebrew cannot
  load `factotum@beta`), plus one keg-only `factotum@<version>.rb` per release, added once and never
  rewritten. `fct` and `fct-beta` are symlinks in the tap's `Aliases/` folder to the channel
  formulae: `fct` points at `Formula/factotum.rb` (stable only) and `fct-beta` at
  `Formula/factotum-beta.rb`. They must stay in sync. The two channel formulas conflict with each
  other.

## Tests

- Tests first, and keep them lean: one per behavior (rule in `sub_agents/build.md`).
- Run `make check`. It runs `python3 scripts/package.py --check`, the unittest
  suite (`python3 -m unittest discover -s tests -p 'test_*.py'`), `bash -n` on the
  shell scripts, a JSON parse of every `*.json` file, and `python3 scripts/lowercase_docs.py --check`.
- Take the baseline from a git checkout; on an exported tree one test errors:
  `test_build_contains_installable_source_files`.

## Docs and OpenSpec

- Update affected docs in the same change, as its last `docs(scope): ...` commit.
- Docs and README prose is lowercase, acronyms and code keep their case; run
  `python3 scripts/lowercase_docs.py` and check with `--check`.
- OpenSpec changes live in `openspec/changes`. After merge, with every task ticked, always
  archive on its own `chore/archive-<change>` branch and pull request, as one
  `chore(openspec): archive <change>` commit.
- `openspec new change` leaves a stray untracked `openspec/config.yaml`; delete it.

## Gotchas

- macOS has BSD sed: `sed -i` fails here, edit with Python or the edit tool.
- When running under Factotum: never name the user's Factotum settings file in tool text, and
  never put the Factotum home folder name and the MCP file name in one call; the guard blocks both.
- Never amend commits.
