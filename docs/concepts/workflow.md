# How work flows

How the lead, the role groups and OpenSpec fit together.

## One point of contact

```text
You
└── Lead
    ├── design   research   security
    ├── build    review     docs     triage
```

You only talk to the lead. It chooses the group, gives each sub-agent one
bounded assignment, tracks the work and combines the results. Groups may bring
in their own helpers for large jobs, but the lead remains the single point of
coordination and reports blockers and approvals back to you.

## How a change moves

Every change is planned with [OpenSpec](https://github.com/Fission-AI/OpenSpec)
before anything is built. Install the `openspec` CLI first (see
[Prerequisites](../install.md#prerequisites)). If `openspec` is not on your `PATH`,
the design group stops and reports it instead of writing a change by hand. Then:

1. **Plan.** The design group brainstorms, then in the repository's main
   checkout runs `openspec new change <change>`, writes the proposal, specs,
   design and `tasks.md`, and checks them with `openspec validate <change>`. It
   ends by asking for your approval. It cannot talk to you directly, so its open
   questions come back through the lead, numbered.
2. **Approve.** Nothing is built until you approve the proposal.
3. **Build in go mode.** After approval the build group takes one `tasks.md`
   task at a time in its own worktree. When a task finishes with passing tests,
   the next one starts right away. The lead stops and asks you when a task
   fails, is blocked, or does anything outside the machine or hard to undo:
   pushing, deploying, merging, migrations, deleting data, or touching a real
   external system. Say "stop" or "pause <change>" at any time, or "one at a
   time" to approve every task yourself.
4. **Review.** The review group reviews the branch read-only. Pushes, pull
   requests and merges then wait for your yes.
5. **Archive.** After the pull request is merged and every task is ticked,
   `openspec archive <change>` folds the change into the living specs and moves
   it to the archive. This is a step for you or the lead, not a sub-agent.

## What always waits for you

| Action | Who decides |
|---|---|
| Approving a proposal | You |
| Pushing, opening a pull request, merging | You, in the chat |
| Deploying, migrations, deleting data | You |
| Creating or closing records at a client, sending messages | You |
| Starting the next build task | The lead, unless a task fails, is blocked, or is hard to undo |

## Why one change at a time

The lead runs a single change from design to merge before starting another,
and starts a second only when the first is hard blocked (waiting on your yes,
on CI, or on an outside system). Everything else is queued in `threads.md`.
This keeps each agent's context small and your attention on one thing.
