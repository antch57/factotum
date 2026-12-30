# Tasks

Branch `feat/default-builtin-plugin` from current `origin/beta`; PR into `beta` only. Test first: each test task must fail for the right reason before its code task.

## 1. Default-on plugin entry (`feat(plugins)`)

- [x] 1.1 Widen `test_config_shows_status_line_default` in `tests/test_core.py`: also assert that the row `plugins.cc-plugin-you-should-know@builtin` splits to `[key, "true", "built-in"]`. Verify: `python3 -m unittest tests.test_core -k test_config_shows_status_line_default` fails because the row is missing.
- [x] 1.2 Widen `test_client_claude_choice_beats_the_built_in_plugin_default` in `tests/test_core.py` (keep its current asserts). Append, with `K = "cc-plugin-you-should-know@builtin"`:
  - (a) `write_global({})`, `make_client("acme")`, `launch_settings(claude={"theme": "dark"}, user={"theme": "dark"})`: `enabledPlugins[K] is True`, and both `.claude/settings.json` files still equal `{"theme": "dark"}`.
  - (b) `write_global({"plugins": {"*": False}})`: `enabledPlugins[K] is True`.
  - (c) `write_global({})`, `launch_settings(claude={"enabledPlugins": {K: False}})`: `False`.
  - (d) `write_global({"plugins": {K: True}})` with the same client file: `True`.
  - (e) `write_global({})`, `make_client("acme", {"plugins": {K: False}})`, `launch_settings(claude={})`: `False`.

  Verify: `python3 -m unittest tests.test_core -k test_client_claude_choice_beats_the_built_in_plugin_default` fails on (a) with a `KeyError` or `None is not True`.
- [x] 1.3 In `factotum.py`, add `DEFAULT_ON_PLUGINS = ("cc-plugin-you-should-know@builtin",)` after `RELIED_PLUGINS`, with a one-line comment that these are session defaults and are not installed by `setup`. In `resolve()`, extend `plugin_defaults` with `True` for each key in it. Leave `write_launch_settings()` unchanged. Verify: both tests from 1.1 and 1.2 pass, `python3 -m unittest discover -s tests` passes 205 tests, and `python3 scripts/package.py --check` prints `metadata is consistent`. Commit `feat(plugins): turn the you-should-know builtin plugin on by default`.

## 2. Docs (`docs(plugins)`, final commit)

- [x] 2.1 In `docs/reference/settings.md`, update the `plugins` row's Default to include `"cc-plugin-you-should-know@builtin": true`, and say it is on by default. In the "Claude Code" note, add that a named entry beats `*` (so `"*": false` leaves it on), that `{"cc-plugin-you-should-know@builtin": false}` turns it off, and that `/plugin disable` inside a Factotum session lasts only that session. Add the row `plugins.cc-plugin-you-should-know@builtin true built-in` to the `factotum config acme` sample after the sharp-edges row. Verify: `grep -n "you-should-know" docs/reference/settings.md` shows the row, the note and the sample line.
- [x] 2.2 In `docs/reference/commands.md`, extend the `setup` note line "Factotum sessions keep the relied-on plugins off by default" with a short clause that the you-should-know builtin is on by default and needs no install. Verify: `grep -n "you-should-know" docs/reference/commands.md` shows one line. Then run `python3 -m unittest discover -s tests` and `python3 scripts/package.py --check`, both green. Commit `docs(plugins): document the default-on you-should-know plugin`.

## Workflow follow-up

- Before the PR, run the superpowers `requesting-code-review` skill and fix Critical and Important findings.
- PR title `feat(plugins): turn the you-should-know builtin plugin on by default`, into `beta`. Merging cuts a beta prerelease (minor on the next stable). Push and PR wait for the user's yes.
- After merge, archive with a `chore(openspec)` commit.
