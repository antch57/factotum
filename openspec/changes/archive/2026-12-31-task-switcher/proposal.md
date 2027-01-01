# Proposal

## Why

When a change hits a blocker (waiting on the user's yes, on CI, on an outside system), the user needs to sweep to other work, and today there is no way to see what else is in flight: changes live as folders across several repos, parked work is free text in `threads.md`, and the status line just shows whichever `tasks.md` was touched last. This must work before beta is promoted, so it stays small: a view of the work in flight plus a switch, not a priority manager.

## What Changes

- New command `factotum list <client>`: prints every OpenSpec change in flight in the client's workspace, one line per change, sorted by project, repo and change, with its task progress, next task and build branch, and a `*` on the change in focus. Read-only; it derives everything from the existing `openspec/changes/<change>/` folders, their `tasks.md` ticks and the build worktree folders.
- New command `factotum switch <client> <change>`: moves the client's focus to one change in flight (by `<change>`, `<repo>/<change>` or `<project>/<repo>/<change>`), recorded in one small file in the client's `state/` folder, and prints that change's line.
- The status line's plan row follows the focus: the focused change is the active change while its folder exists; otherwise the existing newest-`tasks.md` rule applies, so an archived or missing focus falls back on its own.
- The built-in `lead.md` gets a "switching work" rule: the lead shows `factotum list <client>` when asked what is in flight, offers it in one line when the active change is hard blocked, and on a switch parks the current change the way a detour switch already does (running tasks finish, no new ones, a line in `threads.md`), runs `factotum switch`, and resumes the chosen change where its `tasks.md` stands.
- `list` and `switch` become reserved words, so a client folder with either name can no longer be launched by name (same pattern as `use` and `upgrade`).
- Docs: the commands reference, workflow and notes-and-threads concepts, the files reference (`state/focus.json`), every page that describes the newest-`tasks.md` rule, and the README command list.

## Capabilities

### New Capabilities

- `active-work`: listing the OpenSpec changes in flight across a client's workspace, switching the client's focus between them, and the lead's rule for using both when work is blocked.

### Modified Capabilities

- `client-status-line`: the requirement "The active change is the newest tasks.md" changes so that the focused change, while its folder exists, is the active change; the newest-`tasks.md` rule becomes the fallback.

## Impact

- `factotum.py`: two new verbs in `main`, `RESERVED`, the usage text; a scan of change folders built on `plan_progress`; `active_tasks` learns to read the focus.
- New file per client: `~/.factotum/clients/<client>/state/focus.json` (owner-only, written only by `factotum switch`).
- `lead.md`: one new rule; `threads.md` usage unchanged.
- `tests/test_core.py`: new tests for `list`, `switch`, the focus in the status line, reserved words and the lead text.
- Docs listed above. No new dependency, no network, no git subprocess. The `--harness` flag is untouched.
