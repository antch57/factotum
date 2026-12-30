# Proposal

## Why

The specs in `openspec/specs/` on `beta` still describe the tmux board, usage panes, the event log, the `thread` command, self-update, the old release-branch flow and a flag-per-setting schema. The code removed all of these some time ago. A spec that contradicts the code misleads every design and build group that reads it, so the specs need to match the code before the next change is planned on top of them.

## What Changes

- Retire six capabilities whose code is gone by removing every requirement in each (archive deletes the folder):
  - `board-layout`: the tmux board.
  - `group-usage`: the usage pane and transcript counting.
  - `self-update`: the source update.
  - `open-threads`: the `thread` command.
  - `subagent-pane`: the sub-agent rows.
  - `release-automation`: `release_branch.sh` and `tag-release.yml`.
- Rewrite `settings` to match the code. It now has two settings files and nine keys, and unknown keys warn once and are ignored. Precedence is client, then global, then built-in. Wrong-typed values stop the command with one line, and `--harness` is the only flag. The flag/directory/profile layering, retired-variable rules and docs-parity requirements are removed.
- Rewrite `claude-harness` to drop the event-log hook requirements, the `harness` command scenario, the `--no-notifier` installer flag and the `release_branch.sh` reference. Its other requirements stay as they are.
- Rewrite `claude-settings` around the one launch settings file Factotum writes at every launch: one PreToolUse guard hook, the user's hooks kept, deny rules for Factotum's settings files, a private file, and stable Homebrew paths. The `profile_hooks`, `init_client`, tmux restart and self-edit requirements are removed.
- Bring `docs-site` up to date with the lowercase docs and the new landing page:
  - Remove the connector-state glyph legend (the status bar prints words only; the legend left the docs in #44).
  - Replace "Minimal landing page content" with the three landing sections that exist today.
  - Update the nav, hero, layout, overview and customize-section text to their lowercase forms.
- No code, test, workflow or user doc changes. No **BREAKING** change: specs only.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `board-layout`: all requirements removed (capability retired).
- `group-usage`: all requirements removed (capability retired).
- `self-update`: all requirements removed (capability retired).
- `open-threads`: all requirements removed (capability retired).
- `subagent-pane`: all requirements removed (capability retired).
- `release-automation`: all requirements removed (capability retired).
- `settings`: requirements rewritten to the two-file, nine-key, client > global > built-in model.
- `claude-harness`: harness and Copilot-cleanup requirements corrected, and event-log hook requirements removed.
- `claude-settings`: requirements rewritten around the generated launch settings file.
- `docs-site`: glyph legend and old landing content removed, and the landing, nav and overview requirements updated to the current pages.

## Impact

- Files: `openspec/specs/**` only. Six spec folders are deleted at archive, and four specs are rewritten.
- Code, tests, CI, docs: unchanged. `python3 -m unittest discover -s tests` stays at its baseline.
- Archive must run on a tree that has `docs-site` (that is, `beta` with #43 and #44 merged), with `retire_capabilities: true` in `.openspec.yaml`.
- The specs reviewed and kept unchanged are listed in `design.md`, along with the questions about them.
