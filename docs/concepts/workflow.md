# how work flows

how the lead, the role groups and openspec fit together.

## one point of contact

```text
You
└── Lead
    ├── design   research   security
    ├── build    review     docs     triage
```

you only talk to the lead. it chooses the group, gives each sub-agent one
bounded assignment, tracks the work and combines the results. groups may bring
in their own helpers for large jobs, but the lead remains the single point of
coordination and reports blockers and approvals back to you.

## how a change moves

the lead sizes each change first, and nothing is built until you have approved
the plan for it.

- **big** changes change behavior across more than one file or spec, add a
  setting, command or file, or touch a security or trust boundary. they are
  planned with [openspec](https://github.com/Fission-AI/OpenSpec) and go through
  every step below. install the `openspec` CLI first (see
  [prerequisites](../install.md#prerequisites)). if `openspec` is not on your
  `PATH`, the design group stops and reports it instead of writing a change by
  hand.
- **small** changes skip openspec. the lead sends you a one-line plan that names
  the path; your yes is the approval. the build is test first, docs follow when
  behavior changes, and the review and security steps (step 4) still run once
  before any push.

for a big change:

1. **plan.** the design group brainstorms, then in the repository's main
   checkout runs `openspec new change <change>`, writes the proposal, specs,
   design and `tasks.md`, and checks them with `openspec validate <change>`. it
   ends by asking for your approval. it cannot talk to you directly, so its open
   questions come back through the lead, numbered.
2. **approve.** nothing is built until you approve the proposal.
3. **build in go mode.** after approval the build group takes one `tasks.md`
   task at a time in its own worktree. when a task finishes with passing tests,
   the next one starts right away. the lead stops and asks you when a task
   fails, is blocked, or does anything outside the machine or hard to undo:
   pushing, deploying, merging, migrations, deleting data, or touching a real
   external system. say "stop" or "pause <change>" at any time, or "one at a
   time" to approve every task yourself. if a build finds a bug or side issue
   outside its task, the lead asks you about it without stopping the build.
4. **review.** once per change, before it opens the pull request, the lead
   sends the `review` and `security` groups in parallel. this applies to small
   changes too. `review` checks correctness, conventions and maintainability; `security` looks for exploitable risks. "read-only" here
   means their edit tools are blocked, so neither changes code. a critical or
   important finding goes to a build member as a fix, and the group that raised
   it checks the fix. nothing on the branch is pushed before both are clear.
   once both are clear, the lead records a review marker at the commit it
   reviewed, with the base the change merges into:

   ```sh
   git config branch.<branch>.fct-reviewed "$(git rev-parse HEAD) beta"
   ```

   the push gate refuses the lead's `git push` until that marker is on the
   branch, and the marker must name a commit that is on the branch. see
   [the push gate](outward-guard.md#the-push-gate). a fix pushed after the
   pull request opens keeps the marker it already has. a new review needs a new
   marker at the new commit. sub-agents cannot write the marker.
   after the pull request opens, later pushes of fixes that address review or ci
   findings and stay within the reviewed files and behavior do not run the
   reviews again; anything beyond that runs them again on the new changes first.
   pushes, pull requests and merges then wait for your yes.
5. **archive.** the lead always archives a change once its pull request has
   merged into its target branch and every task in `tasks.md` is ticked, without
   asking you whether to. it never archives before the merge, or while a task is
   unticked unless you say in chat to archive with that task open; otherwise it
   names the open tasks in one line. the archive goes on its own
   `chore/archive-<change>` branch and pull request, as one
   `chore(openspec): archive <change>` commit: `openspec archive <change>` folds
   the change into the living specs and moves it to the archive. its push, pull
   request and merge wait for your yes.

## what always waits for you

| action | who decides |
|---|---|
| approving a proposal | you |
| pushing, opening a pull request, merging | you, in the chat |
| deploying, migrations, deleting data | you |
| creating or closing records at a client, sending messages | you |
| starting the next build task | the lead, unless a task fails, is blocked, or is hard to undo |

## why one change at a time

the lead runs a single change from design to merge before starting another,
and starts a second only when the first is hard blocked (waiting on your yes,
on CI, or on an outside system).

when an idea, bug or side issue comes up outside the current task and you choose
to work on it now, that is a switch, not a second change: running tasks finish,
the current change starts no new ones and is saved in `threads.md`, and the lead
goes back to it when the detour is done. until then go mode does not start the
next task in the parked change. anything else you ask for is queued in
`threads.md` without asking, and confirmed in one line such as
`queued: sms retry alarm`. this keeps each agent's context small and your
attention on one thing.

## switching between changes in flight

`factotum list <client>` shows every change in flight across the client's
projects, with its progress, next task and branch. ask the lead what is in flight
and it shows that list; when the current change is hard blocked it says so in one
line and offers the others. if you pick one, the lead parks the current change the
way a detour does (running tasks finish, no new ones start, a line in `threads.md`
says why), runs `factotum switch <client> <change>` and resumes the chosen change
where its `tasks.md` stands. it never switches without your yes. see
[commands](../reference/commands.md#list-and-switch).
