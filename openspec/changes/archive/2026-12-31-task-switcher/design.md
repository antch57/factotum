# Design

## Context

A client's workspace holds main checkouts at `projects/<project>/repos/<repo>` and build worktrees at `projects/<project>/worktrees/<repo>/<type>/<change>` (branch `<type>/<change>`). OpenSpec changes in flight are the folders under each checkout's `openspec/changes/`, `archive` aside. The status line already scans them: `active_tasks(workspace)` picks the newest `tasks.md`, `plan_progress(text)` counts boxes and finds the next open task, and `plan_row` prints it. The lead runs one change at a time; a detour is a switch (running tasks finish, no new ones, a line in `threads.md`, return when done), and parked work is free text in `threads.md`.

What is missing: a way to see every change in flight at once, and a way to say "work on that one now" that sticks. The newest-`tasks.md` rule cannot express a switch, because a build still finishing in the parked change ticks a box and takes the status line back.

## Goals / Non-Goals

**Goals:**

- One command that lists every change in flight across the client's workspace with progress, next task and branch.
- One command that moves the client's focus to one of them; the status line follows it.
- A lead rule that uses both when the active change is blocked, reusing the detour-switch mechanics.
- Fully working and documented before beta is promoted; small enough to review in one sitting.

**Non-Goals:**

- Priorities, ordering, due dates or a queue: this is a view and a switch, not a priority manager.
- Parsing `threads.md`, or listing parked non-OpenSpec work.
- Calling git (branches, dirty state, PR status) or the network.
- Listing the work at session start, or the lead switching without the user asking.
- Showing the focus in `factotum config`.
- Any change to the `--harness` flag (being removed separately).

## Decisions

**D1. Two verbs: `factotum list <client>` and `factotum switch <client> <change>`.** They read as plain English, follow the user's own word ("switch"), and match how `config <client>` takes a client. Alternatives: one `factotum work <client> [<change>]` like `use` (rejected: `work` is a likely client name, and reserving it would lock that client out); lead-only, no CLI (rejected: nothing to see in a plain terminal, and nothing testable outside the model). Cost: `list` and `switch` become reserved client names (risk below).

**D2. The view is derived, never stored.** Changes come from the `openspec/changes/<change>/` folders (skipping `archive`, symlinks, non-folders); progress from `plan_progress` on at most `PLAN_READ_MAX` of `tasks.md`; the branch from the worktree folder `projects/<p>/worktrees/<repo>/<type>/<change>` (first in sorted order when several). The archive branch `chore/archive-<change>` never matches because its last part is `archive-<change>`. Alternatives: git branches or `git worktree list` (rejected: a subprocess per repo, slower, and the folder layout already says it); a registry file (rejected: drifts from the folders, which are the truth).

**D3. The focus is one small file, `state/focus.json` in the client folder.** It holds `{"project", "repo", "change"}`, written only by `switch` through `write_private` into a temp file in `state/` and `os.replace`, mode 0600. It is the only new state; it is needed because a switch must survive the parked change's mtime moving. Alternatives: touching the chosen `tasks.md` mtime (rejected: a hack that a finishing build undoes, and it writes into the repo); a line in `threads.md` (rejected: free text the status line would have to parse). Reading: each value must match `[A-Za-z0-9][A-Za-z0-9._-]*` and `change` must not be `archive`, else the file counts as no focus, so a hand-edited file cannot point outside the workspace. A focus whose folder is gone (archived or deleted) is ignored, so it clears itself. No `--clear` flag: archiving clears it.

**D4. The status line follows the focus, with the old rule as fallback.** A focused change whose folder exists is the active change even without boxes (no plan row then): the user chose it, so falling back to another change would mislead. The status line still never writes and never starts a process.

**D5. The lead rule reuses the detour switch.** When the user asks what is in flight, the lead runs `factotum list <client>` and shows it. When the active change is hard blocked, it says so in one line and offers the other changes in flight. On a switch it parks the current change as a detour switch does, runs `factotum switch <client> <change>`, and resumes the chosen change where its `tasks.md` stands (go mode if approved and its worktree exists, otherwise the next OpenSpec step). A `switch` run by the user in another terminal moves the focus and the status line only; the lead learns of it when told (documented).

**D6. Switch matching is exact and conservative.** `<name>` matches `<change>`, `<repo>/<change>` or `<project>/<repo>/<change>` against the scanned changes only, so typed names never build a path. One match switches; none or several exit 1 and leave the focus alone; the ambiguous case lists the qualified names to pick from.

## Risks / Trade-offs

- [A client named `list` or `switch` can no longer be launched by name] → same trade as `use` and `upgrade`; the commands reference lists reserved names.
- [The lead does not see a focus moved from another terminal] → documented; the lead rule tells it to run `factotum list` when asked, which shows the `*`.
- [Branch detection is a folder heuristic] → it matches how the lead names worktrees today; a missing branch only drops the ` · <branch>` suffix.
- [Large workspaces make `list` slow] → reads are capped at 256 KiB per `tasks.md`; no subprocess or network.
- [Serial edits to `main` and `RESERVED`] → tasks 1 to 3 run in sequence in one worktree.

## Migration Plan

None. No focus file means today's behavior exactly. Rollback is reverting the commits; a leftover `state/focus.json` is then ignored.

## Open Questions

- None blocking. The verb names and the focus file are decisions for the lead to confirm at approval.
