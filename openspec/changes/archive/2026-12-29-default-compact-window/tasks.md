# Tasks

Base branch: `beta`. No existing test or fixture should break: `test_the_launch_command` checks that flags are present, not the full command.

## 1. Default window

- [x] 1.1 In `tests/test_core.py`, add a test for "No window chosen" and see it fail; then pass `--autocompact 150k` from `claude_launch()` in `factotum.py`. Verify: the new test and the full suite pass.
- [x] 1.2 Add one table-style test covering the four "chosen window" scenarios and see it fail, plus a guard for "Unrelated or unreadable settings" that passes at once; then leave the flag out when either settings file chooses a window. Verify: the new tests and the full suite pass.
- [x] 1.3 Document the default, both ways to change it and the two trade-offs in `docs/harness.md` and `docs/reference/files.md`. Verify: the text matches the spec, and `python3 scripts/package.py --check` passes.

## 2. Integration check

- [x] 2.1 With a temporary config folder, start real Claude Code with the flags Factotum builds. Verify: the window reads 150k, `/autocompact 300k` changes it in that session, and the next launch reads 300k.
