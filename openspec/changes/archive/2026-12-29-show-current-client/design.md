# Design

## Context

See proposal.md for the why. `factotum <client>` ends in `launch()`, which `exec`s `claude` with `--settings <clients/<client>/state/claude-settings.json>`. `write_launch_settings(client)` builds that file at every launch. It starts from the client's own Claude settings (`clients/<client>/.claude/settings.json`, or `{}`), then adds the deny hook, the plugins and the deny rules, and drops `disableAllHooks`. Every other key the client set is copied as it is. Nothing in the repo sets `statusLine` today, and this user's `~/.claude/settings.json` has none.

Claude Code's `statusLine` setting is `{"type": "command", "command": "<shell>", "padding": <n>}`. Claude Code runs the command with session JSON on stdin and shows the first line of stdout under the prompt. Settings passed with `--settings` outrank user settings, so any `statusLine` Factotum writes would hide the user's own.

## Goals / Non-Goals

**Goals:**
- Every Factotum lead session shows `factotum: <client>` at the bottom of the screen, unless the user already has a status line.
- Never replace a status line the user set up. Say so once, quietly.
- Small: a few lines in `write_launch_settings()`, using the merge pattern it already has.

**Non-Goals:**
- More in the line: model, git branch, cost, context. The user asked for the client name only, and it can grow later.
- Plugin installs (`hook-auto`): they have no client.
- A new command, or a one-run command-line flag. The only switch is the `status_line` setting (D7).
- Chaining the user's status line with the client name.
- Project-level status lines in the workspace's `.claude/settings*.json`, and managed or enterprise settings. Only the client's and the user's Claude settings are checked (D4).

## Approaches

1. **Static status line in the launch settings, stepping aside for the user's (chosen).** Add `{"type": "command", "command": "printf '%s\n' 'factotum: <client>'"}` when neither the client's nor the user's Claude settings set `statusLine`. No Python start-up on each refresh, no new command, and it works under Homebrew upgrades because it names no path.
2. **A `factotum statusline <client>` subcommand.** It could read the stdin JSON, add more fields, or wrap the user's own line. But it is a new command, it starts Python on every refresh, and it needs the Homebrew-stable path. That is too much for showing one name.
3. **Export `FACTOTUM_CLIENT` only.** Nothing shows unless the user writes a script, so it does not meet the request.

Other bottom-of-screen options: the terminal or tmux window title is at the top, and a line printed before `exec` scrolls away. The status line is the only fit.

## Decisions

- **D1: Text is `factotum: <client>`** (the user's choice). Client names already match `CLIENT_NAME` (`[A-Za-z0-9][A-Za-z0-9._-]*`). The command still builds its argument with `shlex.quote`, as the hook command does.
- **D2: `printf '%s\n' <quoted text>`, not `echo`.** `printf` behaves the same in every `sh`. The command ignores stdin.
- **D3: The client's own `statusLine` object wins, silently.** The existing copy-everything behavior already carries it through. A `null` or other non-object value is not a status line: Factotum's line replaces it. Setting it in a client's Claude settings is a deliberate Factotum choice, so no note is printed.
- **D4: The user's own `statusLine` wins, with one note** (the user's choice: step aside, low noise).
  - A small helper, `user_status_line()`, reads `Path.home() / ".claude" / "settings.json"`. It returns whether the file is a JSON object whose `statusLine` is itself an object. A `null` or other non-object value counts as not set. A missing or unreadable file counts as "no", the same tolerance `installed_plugins()` has, so a broken user file never stops a launch.
  - When it is set, `write_launch_settings()` adds no `statusLine`, and Claude Code falls back to the user's line.
- **D5: The note is one stderr line through `warn_once()`**: `note: keeping your Claude Code status line; factotum: <client> is not shown`.
  - It is printed before `exec`, so it sits above the Claude screen and costs nothing during the session.
  - `warn_once()` is the existing helper, so the note prints once per run.
  - Quieter options were rejected. Showing it only in `factotum config` means nobody would see it. Printing nothing leaves the user wondering why the feature is missing.
- **D6: No `padding`.** Leave Claude Code's default.
- **D7: The off switch is a settings key, `status_line`** (the user asked for a way to turn the feature off).
  - **Type and scope:** a JSON boolean with built-in default `true`. Either the global or the client file may set it, and the nearest value wins, like `model`.
  - **Code:**
    - Add `"status_line"` to `KEYS`.
    - In `load_settings()`, a non-boolean value raises `SettingsError("%s: status_line must be true or false" % path)`. This matches the existing "must be a string" checks, and `isinstance(value, bool)` rejects `"no"` and `0`.
    - In `resolve()`, append `("status_line",) + nearest("status_line", True)` after `model`. `show_config()` already prints a boolean as `true` or `false` through `json.dumps`.
    - `write_launch_settings()` reads it from `resolve(client)`, as it already does for `plugins`. When it is `false`, the whole status line branch is skipped: no `statusLine`, no `user_status_line()` read, no note.
  - **Why a setting, not a flag:** settings are how Factotum keeps a choice. `--harness` is the only flag, and it lasts one run. A one-run flag would bring the note back at the next launch, which is the annoyance the user wants gone.
  - **Name:** it matches the snake_case keys (`blocked_owners`) and Claude Code's own `statusLine` word.

## Risks / Trade-offs

- [The note scrolls out of view when Claude Code draws its screen] → That is the point of keeping noise low. The docs explain the behavior, and `status_line: false` silences it entirely.
- [A new key makes "seven keys" in the docs wrong] → Task 1.2 updates every mention (`docs/reference/settings.md`, `docs/faq.md`, `DESIGN.md`).
- [A project-level `statusLine` in the workspace is still hidden by Factotum's line] → This is out of scope (Non-Goals). The client-level `statusLine` covers it: set the line there.
- [Claude Code may run status line commands only after the workspace trust prompt is accepted] → Factotum's hook has the same condition. The manual check (task 2.1) notes what shows on first launch.
- [Claude Code changes the `statusLine` schema] → The manual check catches a settings error. The repo pins Claude Code 2.1.295 or later (`MIN_CLAUDE`).

## Migration Plan

None. The file is rewritten at every launch, so the next `factotum <client>` picks the line up. To roll back, revert the commits.

Release: this change bumps no version. `release.yml` runs semantic-release on every push to `main`, so the merge publishes a minor release. The user prefers grouped releases, so the merge waits for the user's go.
