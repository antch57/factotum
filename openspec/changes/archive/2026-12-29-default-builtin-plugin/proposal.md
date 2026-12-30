# Proposal

## Why

Claude Code 2.1.352 ships a builtin plugin, `cc-plugin-you-should-know@builtin` ("You should know": a side agent that surfaces things worth knowing above the prompt during longer tasks). It is off by default in Claude Code (`defaultEnabled: false`). The user turned it on by hand with `/plugin enable` and wants it on for every client whenever Factotum launches, without repeating that per machine or per client.

## What Changes

- Factotum gains a small built-in list of plugins that are **on** by default in the lead's session. It starts with one entry, `cc-plugin-you-should-know@builtin`. It is separate from the relied-on plugins (superpowers, sharp-edges), which stay off by default.
- The built-in `plugins` default becomes `{"*": false, "superpowers@claude-plugins-official": false, "sharp-edges@trailofbits": false, "cc-plugin-you-should-know@builtin": true}`. The new entry is written only into the generated launch settings (`state/claude-settings.json`), never into the user's own Claude settings or the client's `.claude/settings.json`.
- The usual precedence applies: a client's own Claude `enabledPlugins` entry for it beats the built-in default, and a `plugins` entry in Factotum settings (global or client) beats both. `{"cc-plugin-you-should-know@builtin": false}` turns it off.
- `"*"` does not turn it off. A named entry always beats `*`, as it already does for the relied-on plugins. `*` also expands only over marketplace-installed plugins, never builtins. (The built-in default is itself `"*": false`, so letting `*` win would cancel the feature.)
- `factotum config <client>` shows a new row `plugins.cc-plugin-you-should-know@builtin  true  built-in`.
- No new settings key, no new command, and `factotum setup` does not change.
- Docs: `docs/reference/settings.md` (the `plugins` row, its note, and the `factotum config` sample) and the related line in `docs/reference/commands.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plugin-setup`: adds a requirement that the built-in default turns `cc-plugin-you-should-know@builtin` on in the lead's session, can be overridden through the existing precedence, and is not affected by `*`.

## Impact

- Code: `factotum.py` (one new constant beside `RELIED_PLUGINS`, used where `resolve()` builds the plugin defaults). `write_launch_settings()` does not change, because it already writes every resolved `plugins.*` row.
- Tests: `tests/test_core.py`, widening two existing tests (the config default test and the launch-settings plugin test).
- Users: every Factotum session turns the plugin on unless it is overridden. A user who turned it off with `/plugin disable` at user scope still gets it on in Factotum, because launch settings outrank user settings (this already applies to every plugin Factotum names). The off switch is the `plugins` setting.
- Release: a `feat(plugins)` commit merged to `beta` cuts a beta prerelease (minor bump on the next stable). Not breaking.
