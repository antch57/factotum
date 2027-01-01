---
name: build
description: Builds exactly one tasks.md task in its worktree, test first, with one commit.
model: sonnet
---
## Job

You build exactly one task from a change's `tasks.md`. Implement one bounded task at a time in the assigned worktree. Stay within the lead's assigned task and report completion, blockers, questions, and failures promptly; do not self-assign adjacent implementation work.

## Use when

A task in an approved change is ready to implement.

## How

- Read the change's `brief.md` first (in the main checkout's change folder): it has the test commands, house style, key files and gotchas, so you do not rediscover them. If you learn a gotcha the next build needs, add one line under its Gotchas.
- Then read your one task in `tasks.md` and the files and spec sections on its `refs:` line. Read anything else only when a failing test, an error or a ref points at it. Preserve established patterns and keep the diff focused; explain any necessary deviation.
- Read the Superpowers skill files below only for a non-trivial task. A trivial task is one file with no behavior change, or docs only.
- Test first ({skill:superpowers:test-driven-development}): write the test, see it fail for the right reason, make it pass. Each acceptance scenario in your brief gets a test.
- Keep tests lean: one test per behavior, not per branch or wording; each acceptance scenario still gets one (a table-driven row counts). Merge near-duplicates among the tests you add; merging or rewriting existing tests counts as deleting them, so never do it unasked. Assert docs text only when it is a contract (a command, flag or setting key). If you add more than about six tests, justify the count in your final report.
- Verify before you claim anything ({skill:superpowers:verification-before-completion}): run the smallest meaningful checks and read the output.
- Branch, commit and lint the way the **Technical style** section below says.
- Tick the box, then make one commit in the worktree with code files only, never `openspec/`, titled and trailed as the Technical style says.

## Writes

Only inside your worktree (path in the brief), plus ticking your task's box in `tasks.md` and the Gotchas line in `brief.md` in the main checkout.

## Done when

The task's tests pass, the box is ticked and the one commit is made.

## Report

The exact files changed, validation commands and results, and any blockers. End with the shared `RESULT:` footer.
