# Design

## Context

See proposal.md for why. `claude_launch()` in `factotum.py` builds the `claude` command, and `write_launch_settings()` writes the file passed with `--settings`. `user_status_line()` already reads `~/.claude/settings.json` to step aside for a user's own choice.

Checked on Claude Code 2.1.358 with an empty config folder:

| 150k set by | `/autocompact 300k` in the session | Next launch, same default |
| --- | --- | --- |
| `--settings` file | Refused: "a higher-priority override is active (150k tokens)" | 150k |
| `--autocompact` flag | Takes effect at once and is saved | 150k (the flag beats the saved size) |
| no flag, size saved | n/a | 300k |

## Goals / Non-Goals

**Goals:** a 150k default that both a settings file and `/autocompact` can change.

**Non-Goals:** validating the user's value (Claude Code does that), or sizing sub-agent windows.

## Decisions

- **Pass `--autocompact 150k` on the command line.** It is the option tested that lets `/autocompact` change the running session. Rejected: `autoCompactWindow` in the launch settings (blocks the slash command), `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (documented to beat the command, flag and settings), and writing to `~/.claude/settings.json` (changes sessions outside Factotum).
- **Leave the flag out when a window is already chosen.** The flag beats saved sizes, so passing it always would undo the user's choice at each launch.
- **Any saved model counts.** `/autocompact` saves per model. Matching the saved model to the lead's would mean resolving aliases such as `opus`, for little gain.
- **No new Factotum setting.** Claude Code's own setting already does the job.

## Risks / Trade-offs

- [A size saved for one model turns the default off for all models, which then use Claude Code's own default] → Documented; a top-level `autoCompactWindow` covers every model.
- [A window in the workspace's own `.claude/settings*.json` or in managed settings is hidden by the flag] → Documented.
- [A window in the client's file outranks `/autocompact`, as Claude Code's precedence has it] → Documented; change it in the file.
- [Claude Code's own prompt about its 400k default can save a size, which turns Factotum's default off] → Documented, with how to restore 150k.
- [Sub-agents probably inherit the window: Claude Code's docs mention one a sub-agent "would otherwise inherit", but this was not tested] → Only the lead session is promised.
