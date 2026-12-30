# Design

## Context

See proposal.md for the why. Current state on `beta` (7ea8e31):

- `resolve()` in `factotum.py` builds the plugin defaults as `{"*": False}` plus `False` for every key in `RELIED_PLUGINS`. It merges the global and client `plugins` objects over them entry by entry and emits `plugins.<key>` rows with a source. `show_config()` prints those rows.
- `write_launch_settings()` reads the client's `.claude/settings.json` and drops built-in rows for keys that the client's own `enabledPlugins` names. It expands `*` over `installed_plugins()`, then layers the client's own choices and then the remaining rows on top. The result is written to `state/claude-settings.json`, which is passed to `claude --settings`.
- `installed_plugins()` lists `installed_plugins.json` keys and `cache/*/*` folders, so builtin plugins (`*@builtin`) never appear there. Today `*` never reaches a builtin.

Verified read-only on Claude Code 2.1.352:

- `claude plugin list --json` lists `cc-plugin-you-should-know@builtin` with `defaultEnabled: false`, category `notices`. `claude plugin details` reports 0 skills, agents, hooks and MCP servers, and about 0 always-on tokens.
- `claude --settings '{"enabledPlugins":{"cc-plugin-you-should-know@builtin":true}}' plugin list --json` reports it `enabled: true` (and `false` for a builtin mapped to `false`). Flag-level `enabledPlugins` therefore controls builtins, which is the mechanism Factotum's launch settings use.
- An unknown key (`cc-plugin-does-not-exist@builtin: true`) in flag settings gives exit 0 and no stderr, so a Claude Code without this plugin ignores the entry quietly.

## Goals / Non-Goals

**Goals:**

- One built-in default-on entry, visible in `factotum config`, using the existing `plugins` precedence.

**Non-Goals:**

- No new settings key (no `default_plugins` or similar).
- No change to `factotum setup`. Builtins need no install.
- No writes to `~/.claude/settings.json` or the client's `.claude/settings.json`.
- No general mechanism to turn other builtins on or off by default. The list just holds one entry today.

## Decisions

1. **A separate constant, `DEFAULT_ON_PLUGINS = ("cc-plugin-you-should-know@builtin",)`, beside `RELIED_PLUGINS`.** `resolve()` adds `True` for each key: `dict({"*": False}, **{k: False for k in RELIED_PLUGINS}, **{k: True for k in DEFAULT_ON_PLUGINS})`. A separate constant keeps the meanings apart: `RELIED_PLUGINS` drives `setup`, skill-reference hints and pins, while this list is only a session default.
   - Alternative: hard-code the key in `write_launch_settings()`. Rejected, because `factotum config` would not show it and the precedence would need separate handling.
   - Alternative: run `claude plugin enable` from `factotum setup`. Rejected, because it changes user scope (plain `claude` too) and needs consent.

2. **`*` does not turn it off.** The rule is already structural: `*` expands over `installed_plugins()` first, and named rows are layered after it. The built-in default is itself `"*": false`, so letting `*` win would cancel the feature for everyone. "A named entry beats `*`" matches how the relied-on plugins already hold under `"*": true`. The docs state it in one sentence.

3. **`write_launch_settings()` does not change.** The new row travels the existing path, and the built-in-versus-own check already gives the client's `enabledPlugins` priority over it.

4. **Tests: widen two existing tests, add none.** `test_config_shows_status_line_default` gains the new row (`true`, `built-in`). `test_client_claude_choice_beats_the_built_in_plugin_default` gains asserts for the default-on key: on with no own choice, `false` when the client's own `enabledPlugins` says so, and `false` when the Factotum `plugins` setting says so. It also gains asserts that the client's and user's `.claude/settings.json` files are left as written. That test already sets a global `"*": true`, so it adds one launch with a global `{"*": false}` to cover the star scenario.

## Risks / Trade-offs

- [A user who turned it off with `/plugin disable` at user scope gets it back in Factotum, because `--settings` outranks user settings] → Same as every plugin Factotum names today. The settings doc names the off switch `{"cc-plugin-you-should-know@builtin": false}`.
- [`/plugin disable` inside a Factotum session lasts only that session; the next launch writes `true` again] → Documented together with the off switch.
- [Claude Code older than the plugin] → The unknown key is ignored quietly (verified with a made-up builtin key). There is no version gate.
- [The plugin runs a side agent, which could cost tokens on longer tasks] → It is the user's explicit choice. It shows in `factotum config` and is one setting to turn off.

## Migration Plan

None needed. The next launch rewrites `state/claude-settings.json`. To roll back, revert the commit.
