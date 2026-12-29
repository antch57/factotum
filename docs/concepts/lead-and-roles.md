# The lead and its roles

You talk to one agent, the **lead**. The lead breaks the work into pieces and
hands each piece to the sub-agent group that does that kind of job.

```text
You
└── Lead (Factotum)
    ├── design    plans, requirements, OpenSpec changes, acceptance criteria
    ├── build     implementation, tests and commits, one task at a time
    ├── review    correctness, safety and maintainability checks (read-only)
    ├── research  facts, lookups and read-only investigation
    ├── security  threat modelling and vulnerability review (read-only)
    ├── docs      user and developer documentation
    └── triage    reproducing, classifying and ranking incoming reports
```

## The lead

The lead's behaviour comes from `lead.md`. In short, it:

- is calm and concise, and gives you the result first, then the evidence;
- **dispatches**: every request goes to a background sub-agent right away, and
  the lead replies in a line, so you can queue the next thing;
- works on **one change at a time** from design to merge, and parks the rest in
  `threads.md`;
- **speaks up only for issues**: a blocker, a failure, questions, or a task that
  needs your go-ahead;
- never pushes, merges, deploys or touches a real external system without your
  yes in the chat.

Its voice comes from `personality.md` and its git conventions from `style.md`;
neither can change the rules above. See [Personality](../guides/personality.md).

## The roles

Each role is a markdown file with a short header (its description, default model
and any tool limits) and a body that says what the group does.

| Role | Does | Writes | Default model | The lead calls it when |
|---|---|---|---|---|
| `design` | Turns a goal into an OpenSpec change: proposal, design, specs, tasks | The change folder only | `opus` | A goal needs a plan before anything is built |
| `build` | Builds exactly one `tasks.md` task, test first, with one commit | Its worktree | `sonnet` | An approved task is ready |
| `review` | Reviews a branch and ranks findings by severity | Nothing | `sonnet` | A change is finished and needs a second look |
| `research` | Looks things up in code, git, connectors and the web | Nothing | `sonnet` | A question needs sourced facts |
| `security` | Finds exploitable risks and suggests mitigations, using capped, pinned review skills and local scans | Nothing | `sonnet` | Work touches secrets, trust boundaries or user data |
| `docs` | Writes docs checked against the code | Docs paths in its brief | `haiku` | Docs or a README need writing or fixing |
| `triage` | Reproduces and classifies a report, then recommends a next step | Nothing (it may run repro commands) | `haiku` | An incoming report is vague or unranked |

Every role shares the same sub-agent rules (`RULES.md`): stay inside the brief,
never push or change external systems, report blockers instead of working
around them, and use at most three helpers per job.

Change the models with the `models` setting; see
[Roles and models](../guides/roles-and-models.md).

## Where the work happens

The lead's workspace follows one layout, so every agent knows where things are:

```text
<workspace>/
  projects/<project>/repos/<repo>              # the clones (main checkouts)
  projects/<project>/worktrees/<repo>/<branch> # sub-agent working copies
  projects/<project>/docs/                     # project notes
```

Sub-agents are never sent outside the workspace. The default workspace is
`~/factotum/<client>`; set `workspace` to use your own folder, for example
`~/code/acme`.

## How a request is handled

1. You describe what you want.
2. The lead picks the group and sends one bounded assignment in the background.
3. The group works, then reports `done`, `failed` or `questions` with exact
   evidence (files, commands, commit ids).
4. The lead tells you only what needs your attention, and summarizes when a
   change wraps up.

[How work flows](workflow.md) walks through a full change.
