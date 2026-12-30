# Proposal

## Why

The user's rule is that before a branch is pushed and a pull request opened, a code review and a security review run in parallel, each by its own specialized group (`review` and `security`). Nothing in Factotum says so: the lead's Finish step sends only `review`, Go mode offers "the review", and the docs and the security role call security review conditional ("touches secrets, trust boundaries or user data"), so a lead may skip it. In the last 15 merged pull requests (#35 to #49) a code review is recorded in 11 and a security review in none, including #37 (branch-protection rulesets) and #39 (release scripts).

The user's second rule: once a change is finished, the lead always archives it. Today `lead.md` only says to "suggest archiving" when a pull request merges, so finished changes sit unarchived until someone remembers (PR #40 archived six at once).

## What Changes

- The lead's Finish step sends the `review` and `security` groups in parallel, in one message, on every change. Security review is no longer conditional.
- The push is offered only when both have reported `RESULT: done` with no Critical or Important finding left. A Critical or Important finding goes to a build member as a fix commit, then the group that raised it checks the fix.
- The pull request summary names both reviews and their results, as a trace.
- Go mode's all-ticked hand-off offers the code and security reviews, and the wrap-up summary lists both as left for the user.
- The design role plans the step: `tasks.md` gets a `## Workflow follow-up` bullet saying the lead will run review and security review in parallel before the push.
- The security role's "Use when" covers every change before its push; its report ranks findings as Critical, Important or Minor, so the gate reads the same scale from both groups. The review role says it runs alongside the security group and leaves exploit analysis to it.
- The lead's OpenSpec flow gains step 6, **Archive**: always archive a change once its pull request has merged into its target branch and every task is ticked, without asking whether to; never before the merge, and never with a task unticked unless the user says in chat to archive with it open. The archive is its own `chore/archive-<change>` branch, one `chore(openspec): archive <change>` commit (dropping `brief.md`, setting `retire_capabilities: true` first if a spec would be left empty) and a small pull request whose push and merge wait for the user's yes. The "Pull requests" bullet points at the step instead of suggesting it.
- Tests pin this wording in `lead.md` and the built-in role prompts so it cannot drift back.
- Docs: `docs/concepts/workflow.md`, `docs/concepts/lead-and-roles.md`, `docs/security.md` and `README.md` describe both reviews; `docs/concepts/workflow.md` and `AGENTS.md` describe the archive step.

## Capabilities

### New Capabilities

- `pre-push-review`: the gate the lead runs before offering a push (parallel code and security review by the two specialized groups, the clear-findings condition, the pull request trace) and the archive step after the merge, and how roles and docs state them.

### Modified Capabilities

None. `sub-agents` and `security-review-skills` keep their requirements as written: no role is added or removed, the security skills section and its cap are unchanged, and no other prompt names the security skills.

## Impact

- Prompt files: `lead.md` (Finish step, new Archive step, "Pull requests" bullet, Go mode, wrap-up summary line), `sub_agents/design.md`, `sub_agents/security.md`, `sub_agents/review.md`.
- Tests: `tests/test_core.py` (`LeadPromptTests`, `AgentsJsonTests`), three new tests.
- Docs: `docs/concepts/workflow.md`, `docs/concepts/lead-and-roles.md`, `docs/security.md`, `README.md`, `AGENTS.md`.
- Workflow: every merged change now gets a small archive pull request soon after, instead of whenever someone remembers.
- Cost: every change now spends one more sonnet sub-agent run before its push. No code in `factotum.py` changes; no settings, commands or install steps change.
