# Design

## Context

See proposal.md for why. The gate lives entirely in prompt text: `lead.md` (built into the lead's prompt by `lead_prompt()` in `factotum.py`) and the role files in `sub_agents/` (built into each sub-agent's prompt by `agents_json()`). No Python changes.

Constraints from existing tests in `tests/test_core.py`:

- `LeadPromptTests.test_rules_kept_cut_features_gone` bans these substrings in `lead.md` and `RULES.md` (lowercased): `card`, `pane`, `board`, `settle`, `feedback-reply`, `ledger`, `review session`. Watch for words that contain them (for example `discard`, `dashboard`).
- `AgentsJsonTests.test_only_the_security_prompt_names_the_review_skills` allows `security-review` and `sharp-edges` only in the `security` prompt. So `design.md` and `review.md` write "security review" with a space, never the hyphenated skill name. `lead.md` is not in that check, but it still does not name the security skills: the security role picks its own skill (decision D2).
- `AgentsJsonTests.test_security_skills_section_stays_within_the_cap` caps the `## Skills and scans` section at 150 words. This change does not touch that section; it edits `## Use when` and `## Report`.
- `LeadPromptTests.test_the_flow_is_in_the_built_in_files` keeps `{skill:superpowers:requesting-code-review}` in `review.md` and the push regex in `lead.md`.

## Goals / Non-Goals

**Goals:**

- One parallel dispatch of both groups at Finish, on every change.
- A clear, checkable stop condition before the push is offered.
- The step is planned in every new `tasks.md`, and recorded in every pull request.
- Wording tests so the gate cannot silently drift back.
- Every finished change is archived by the lead, always, right after its pull request merges, never earlier.

**Non-Goals:**

- No hook or code that blocks a push without both reviews. The outward guard already makes every push wait for the user; this change governs what the lead does before asking.
- No change to the security skills, their pins or their cap.
- No change to the user's global rules file (outside the repo; already updated by the lead).
- No retroactive security review of merged pull requests.
- The `plan-role` change (in flight in the same checkout) owns the role table in `lead.md`; this change does not touch it.
- No code that archives on its own (no hook or workflow watching merges). The archive stays a lead step in prompt text.
- No standing go-ahead for the archive push: it waits for the user's yes in chat like any push (user's decision, D10).
- The design role's `tasks.md` archive follow-up bullet is not changed here; the lead's rule applies whether or not a change's tasks carry it.

## Decisions

### D1. Parallel in one message, both on the branch against its base

Finish sends both groups in one message with two Agent calls, each scoped to the change's branch against its base (for example `origin/beta`). Both are read-only, so running them at once has no conflict, and it halves the wall-clock time against running them in turn. Alternative: security after review, so it sees fixes. Rejected: it doubles the wait and the user asked for parallel; fixes are re-checked by D3 instead.

### D2. The lead names groups, not skills

The lead sends `security` with a brief scoped to the branch's pending changes; the security role already says to start its built-in branch review skill for that case. Naming the skill in `lead.md` would duplicate the role's choice and spread the skill name outside the one prompt the security-review-skills spec allows. Same for `review`: its role carries requesting-code-review, as today.

### D3. The clear condition and the fix loop

The push is offered only when both groups ended `RESULT: done` and no Critical or Important finding is left. A Critical or Important finding goes to a build member as a fix commit on the branch; then only the group that raised it checks the fix, scoped to that commit. Minor findings are listed for the user and do not block. A group that ends `failed` or `questions` stops the gate: the lead tells the user in one line, as Go mode already does for a failed build. Alternative: re-run both groups after any fix. Rejected as costly; the other group's findings did not change.

### D4. One severity scale

The review group already reports Critical, Important and Minor (from requesting-code-review). The security role today says only "ranked by severity". Its `## Report` section gains "rank each as Critical, Important or Minor" so the lead reads one scale. This sits outside `## Skills and scans`, so the cap is unaffected.

### D5. Security is unconditional, and its role says so

`sub_agents/security.md` `## Use when` becomes: "Every change before its push, alongside the `review` group; and any other time code, a change or a configuration touches trust boundaries, secrets, command execution or user data." The conditional triggers stay as the reason to call it outside the gate. `sub_agents/review.md` `## Use when` adds: "Before every push you run alongside the `security` group: keep to correctness, conventions and maintainability, and leave exploit analysis to it." This keeps the two groups from duplicating each other.

### D6. Planned as a Workflow follow-up bullet, not a checkbox

The design role adds to its `## How`: in `tasks.md`, under `## Workflow follow-up`, a bullet saying the lead will run review and security review in parallel before the push (ahead of the archive bullet). A checkbox would be picked up by a build member in Go mode, which cannot send groups, and would keep the change from ever reaching "all ticked". Plain bullets match the existing archive follow-up pattern and OpenSpec's tasks instruction for steps outside tracked progress.

### D7. A pull request trace

The lead writes the pull request, so Finish says its summary names both reviews and their results (for example "code review (review group): 0 Critical, 0 Important, 2 Minor; security review (security group): nothing exploitable found"). This is how a later audit, like the one behind this change, can count them. No template file is added; the lead's own Finish step is enough.

### D8. Exact `lead.md` text

Finish (replaces step 5; builds may rewrap lines, but keep the pinned phrases):

> 5. **Finish**: send the `review` and `security` groups in parallel: one message, two Agent calls, each on the change's branch against its base. `review` runs the Superpowers requesting-code-review skill itself (its role carries it) and says so in its first line; a review without it does not count. `security` reviews the branch's pending changes with its own skills; it runs on every change, not only ones that look security-relevant. Never review it yourself or substitute the unrelated `/code-review` command. A Critical or Important finding from either goes to a build member as a fix commit, then the group that raised it checks the fix; Minor findings are listed for him. When both have ended `RESULT: done` with no Critical or Important finding left, the push waits for his yes, and the pull request summary names both reviews and their results.

Go mode, last bullet: "the change's tasks are all ticked: then summarize and offer the code and security reviews."

Wrap-up summary example (the "Summarize when something wraps up" bullet): "the code review" becomes "the code and security reviews".

### D9. Tests

Three tests, whitespace collapsed with `" ".join(text.split())` because `lead.md` wraps lines:

- `LeadPromptTests.test_finish_runs_review_and_security_in_parallel`: reads `lead.md` and asserts each `lead.md` phrase in the spec, plus the absence of `offer the review.`.
- `LeadPromptTests.test_lead_always_archives_a_merged_change`: reads `lead.md` and asserts each archive phrase in the spec (D11), plus the absence of `suggest archiving`.
- `AgentsJsonTests.test_roles_plan_and_run_the_pre_push_security_review`: builds the agents with `self.agents()` and asserts the `design`, `security` and `review` phrases in the spec. Using the built prompts (not the raw files) also keeps the skill-name check in force on the same text.

Docs text is not asserted (build rule: docs text only when it is a contract).

### D10. Always archive, after the merge, as its own small pull request

The lead archives every change once its pull request has merged into its target branch (for example `beta`) and every `tasks.md` box is ticked, without asking whether to. Today it only "suggests" it, and archives pile up (PR #40 archived six changes at once).

- **When:** after the merge, never before: the change folder must be on the target branch, and archiving earlier would fold specs for code that is not merged. A task left unticked blocks it, and the lead names the open tasks in one line, unless the user says in chat to archive with that task open (as he did for `security-review-skills`). Only his explicit word in chat lifts the block; the lead never infers it.
- **Where:** a new `chore/archive-<change>` branch and worktree from the updated target, made by the lead as in Setup, with a build member doing the archive. Not the feature branch: it is squash-merged and done, and archiving there would be before the merge. This matches PRs #36, #40, #43 and #49.
- **How:** set `retire_capabilities: true` in `.openspec.yaml` first if a spec would be left empty (OpenSpec 2.4; precedent `2026-12-29-retire-stale-specs`), `openspec archive <change> -y`, drop `brief.md` (as in `66df887` and `55e1731`), `openspec validate --specs --strict`, one commit `chore(openspec): archive <change>`.
- **Who says yes:** "without asking" covers the decision to archive. The push, pull request and merge still wait for his yes in chat, like any outward step, as the "Outside the machine" rule and the outward guard require. Alternative: a standing go-ahead for the archive push and pull request. Rejected by the user.

### D11. Exact `lead.md` archive text

New step 6 of "The OpenSpec flow, through the subagent", after Finish (builds may rewrap lines, but keep the pinned phrases):

> 6. **Archive**: always archive a change once its pull request has merged into its target branch and every task in its `tasks.md` is ticked; do not ask him whether to. Never archive before the merge or while a task is unticked, unless he says in this chat to archive with that task open; otherwise tell him in one line which tasks are open. Create a `chore/archive-<change>` branch and worktree from the updated target as in Setup, and send a build member to it. It sets `retire_capabilities: true` in the change's `.openspec.yaml` first if the archive would leave a spec empty, runs `openspec archive <change> -y`, drops `brief.md` (the archive keeps only `.openspec.yaml`, proposal, design, specs and tasks), checks `openspec validate --specs --strict`, and commits `chore(openspec): archive <change>`. Its push, a small pull request into the same target, and its merge wait for his yes, like any other.

"Pull requests" bullet, last sentence: "When a change's pull request is merged and every task is ticked, suggest archiving the change." becomes "When a change's pull request is merged, archive the change (step 6 of the OpenSpec flow)."

Wrap-up summary example: "the archive" becomes "the archive pull request to merge".

## Risks / Trade-offs

- [Every change pays for a security run, even docs-only ones] → It is one sonnet run in parallel with review, so no added wall-clock time; the user asked for it unconditionally. Revisit only if the user asks.
- [Wording tests are brittle] → Each pins one short phrase per behavior, not whole sentences; the design gives the exact text.
- [`plan-role` edits `lead.md` and `docs/concepts/lead-and-roles.md` at the same time] → This change edits only the Finish step, Go mode, the wrap-up bullet and the review and security rows' last cells; whichever merges second rebases. If `plan-role` renames or renumbers the OpenSpec flow steps, the Finish text keeps its pinned phrases.
- [The lead learns of a merge only when it sees it] → It checks the pull request when the user or a notification says it merged; the rule fires then. No watcher is added (non-goal).
- [Archive conflicts with `plan-role` if both archive the same day] → Each archive is its own small pull request from the updated target; the second rebases. Both add requirements to different capabilities except `sub-agents`, which this change does not touch.
- [A lead may still skip the gate] → Prompt text cannot force it; the tests stop the text from drifting, and the pull request trace (D7) makes a skip visible.

## Migration Plan

Prompt-only. Takes effect at the next lead launch after the release. Rollback is a revert of the commits.
