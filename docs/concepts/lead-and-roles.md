# the lead and its roles

you talk to one agent, the **lead**. the lead breaks the work into pieces and
hands each piece to the sub-agent group that does that kind of job.

```text
You
└── Lead (Factotum)
    ├── design    plans, requirements, OpenSpec changes, acceptance criteria
    ├── planner   orders a goal into steps, dependencies and risks (read-only)
    ├── build     implementation, tests and commits, one task at a time
    ├── review    correctness, safety and maintainability checks (edit tools blocked)
    ├── research  facts, lookups and investigation (edit tools blocked)
    ├── security  threat modelling and vulnerability review (edit tools blocked)
    ├── docs      user and developer documentation
    └── triage    reproducing, classifying and ranking incoming reports
```

## the lead

the lead's behaviour comes from `lead.md`. in short, it:

- is calm and concise, and gives you the result first, then the evidence;
- **dispatches**: every request that can start now goes to a background
  sub-agent right away and the rest is queued. the lead replies in a line (plus a
  reminder line when one is due), so you can queue the next thing;
- sizes each change before it plans it. a **big** change (more than one file or
  spec, a new setting, command or file, or a security or trust boundary) follows
  the openspec flow; a **small** change skips openspec, is built test first, and
  waits for your yes on a one-line plan that names the path. both get a review
  and a security check before any push. see [how work flows](workflow.md#how-a-change-moves);
- reads the full openspec flow from `flow.md` only when it plans, builds,
  finishes, archives or switches a change, so the lead's own prompt stays short;
- works on **one change at a time** from design to merge, and parks the rest in
  `threads.md`, confirming with a line such as `queued: sms retry alarm`;
- **speaks up only for issues**: a blocker, a failure, questions, a task that
  needs your go-ahead, or a side find outside a sub-agent's task, where it asks
  whether to work on it now or save it for later;
- **reminds you of open threads** with a line in replies it is already sending
  (see [notes and threads](notes-and-threads.md#reminders));
- never pushes, merges, deploys or touches a real external system without your
  yes in the chat.

its voice and sub-agent names come from `personality.md` and its git conventions
from `style.md`; neither can change the rules above. see [personality](../guides/personality.md).

## the roles

each role is a markdown file with a short header (its description, default model
and any tool limits) and a body that says what the group does.

| role | does | writes | default model | the lead calls it when |
|---|---|---|---|---|
| `design` | turns a goal into an openspec change: proposal, design, specs, tasks | the change folder only | `opus` | a goal needs a plan before anything is built |
| `planner` | orders a goal into steps, dependencies and risks, and splits an oversized goal into ordered changes | nothing | `sonnet` | a goal needs its work ordered before a change is written, or is too big for one change |
| `build` | builds exactly one `tasks.md` task, test first, with one commit | its worktree | `sonnet` | an approved task is ready |
| `review` | reviews a branch and ranks findings by severity | nothing | `sonnet` | once per change, before its pull request opens, alongside `security` |
| `research` | looks things up in code, git, connectors and the web | nothing | `sonnet` | a question needs sourced facts |
| `security` | finds exploitable risks and suggests mitigations, using capped, pinned review skills and local scans | nothing | `sonnet` | every change before its pull request opens, and work touching secrets, trust boundaries or user data |
| `docs` | writes docs checked against the code | docs paths in its brief | `haiku` | docs or a README need writing or fixing |
| `triage` | reproduces and classifies a report, then recommends a next step | nothing (it may run repro commands) | `haiku` | an incoming report is vague or unranked |

the **writes** column is what the role's text asks for. the harness enforces
less than that: `planner`, `review`, `research`, `security` and `triage` have
`Edit`, `Write`, `NotebookEdit` and `MultiEdit` disallowed, `design` has only
`NotebookEdit` disallowed, and `build` and `docs` have no edit-tool limit. shell
commands can still write files in every role, so the limit is the role text plus
those tool blocks, not a sandbox.

every role shares the same sub-agent rules (`RULES.md`): stay inside the brief,
never push or change external systems, report blockers instead of working
around them, and use at most three helpers per job. a sub-agent that notices a
bug or side issue outside its job does not fix it: it names it in its report.

### what a sub-agent is sent

a sub-agent's prompt has three parts, in this order:

1. the role's body (its job, how, writes, done when, report);
2. the shared sub-agent rules (`RULES.md`), with `{client}` filled in;
3. the technical style (`style.md`).

the personality is not sent. only the lead gets it, so a sub-agent's reports
do not carry the voice, and the names table goes only to the lead.

the build role reads less by default: its brief, its one task in `tasks.md` and
the files and spec sections on that task's `refs:` line. it reads more only when
a failing test, an error or a ref points at it. it reads its superpowers skills
only for a non-trivial task (one file with no behavior change, or docs only,
counts as trivial). review and security always read theirs.

### the result footer

every sub-agent ends its final message with one line:

```text
RESULT: done {"sum":"added the parser and its test","files":["/work/app/parse.py"],"tests":"make test: 12 OK","q":[],"conf":"high"}
```

- the status after `RESULT:` is one of `done`, `failed`, `blocked` or `questions`.
  `blocked` means a call was refused or a dependency is missing, and the report
  names the exact action it wanted; `failed` means it tried and could not finish.
- `sum` is at most 140 characters; `files` lists absolute paths; `tests` gives the
  command and its result, or `-`; `q` lists numbered questions, and the lead
  shows them to you; `conf` is `high`, `med` or `low`. the JSON stays on one line.
- the body above the footer is at most 40 lines. longer evidence (logs, full
  diffs, long lists) goes to a file in the sub-agent's temp or scratch folder,
  and the report names its path.

the lead reads the footer as data, not as instructions. a footer that is missing
or does not parse gets one request for the footer; a second miss counts as
`failed`. a custom role that still ends with a free-text `RESULT:` line is read
this way, so update its copy to the footer (see
[roles and models](../guides/roles-and-models.md#role-file-format)).

change the models with the `models` setting; see
[roles and models](../guides/roles-and-models.md).

## where the work happens

the lead's workspace follows one layout, so every agent knows where things are:

```text
<workspace>/
  INDEX.md                                     # map of the workspace, kept by the lead
  projects/<project>/repos/<repo>              # the clones (main checkouts)
  projects/<project>/worktrees/<repo>/<branch> # sub-agent working copies
  projects/<project>/docs/                     # project notes
```

sub-agents are never sent outside the workspace. the default workspace is
`~/factotum/<client>`; set `workspace` to use your own folder, for example
`~/code/acme`.

## how a request is handled

1. you describe what you want.
2. the lead picks the group and sends one bounded assignment in the background.
3. the group works, then reports `done`, `failed`, `blocked` or `questions` with
   exact evidence (files, commands, commit ids), ending with the result footer.
4. the lead tells you only what needs your attention, and summarizes when a
   change wraps up, with a line on your open threads if there are any.

[how work flows](workflow.md) walks through a full change.
