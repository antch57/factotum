## Why

Design turns a goal straight into one OpenSpec change. Nothing first lays out the order of the work, splits a goal that is too big for one change, or flags the risky step before design commits to it. While a change is being built, the lead and the user can't see how far along it is without opening `tasks.md`. And the sub-agent names (alpha Builder, bravo Designer, each group's members, the extras) are hardcoded in `lead.md`, so a personality, which is voice and tone only, cannot rename them. This change adds a small read-only `planner` role that runs before design, a status-line row that shows the active change's progress, and moves the sub-agent names into the personality.

## What Changes

- New built-in role `planner` (`sub_agents/planner.md`): read-only (`disallowedTools: Edit, Write, NotebookEdit, MultiEdit`), default model `sonnet`, and no Superpowers skill. It returns an ordered plan as report text: the steps, what each depends on, and the risks and open questions. It writes no files, and its plan never counts as approval.
- `planner` comes before design and does not replace it. Design sends one `planner` helper first, then writes `tasks.md` from that ordered plan. The lead uses `planner` directly only to split an oversized goal into ordered changes. The workflow's "plan" step keeps its name.
- `DEFAULT_MODELS` gains `"planner": "sonnet"`. The lead's `Teams and roles` table gains a `planner` row (Planning: juliet, kilo), and the extras become papa, quebec and romeo. (Section 4 below then moves these names out of `lead.md`.)
- New status-line row: `plan: <change> <done>/<total> · next <number> <title>`, or `plan: <change> <done>/<total> · all done` once every box is ticked. It reads the active change, which is the change under `<workspace>/projects/*/repos/*/openspec/changes/` (archive excluded) whose `tasks.md` was changed most recently. The row is left-aligned and sits below the connectors row, or second when there are no connectors. It is left out when there is no active change. Text is sanitized, the row is cut to fit, and it never raises, never spawns a process and is never cached.
- No new setting: `status_line` stays the one switch for the whole bar.
- Sub-agent names move into the personality. The name/nickname/style table, the members of each group and the extras leave `lead.md` and go into a new `## Sub-agent names` section of `personalities/default.md`, with the same names as today. `lead.md` keeps its `Teams and roles` table without the Members column, and tells the lead to take names from that section. A personality that has its own `## Sub-agent names` section replaces the defaults; one without it (like every custom personality written so far, and the built-in `focused` and `playful`) gets the default section appended to the lead prompt. The personality becomes "voice, tone and sub-agent names"; it still never changes a rule, a `subagent_type`, a branch name or a tool argument. Sub-agent prompts keep the personality as written.
- Docs: the role tables, the "seven roles" mentions and the status-line pages are updated in their own `docs(...)` commits.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `sub-agents`: there are eight built-in roles now. `planner` is read-only with a `sonnet` default, has a group, and design starts with a planner helper. The group roster requirement on `lead.md` is removed and replaced: `lead.md` names no sub-agents, the default personality holds the names, and a personality can replace them.
- `client-status-line`: a third row (`plan:`) shows the active OpenSpec change's checkbox progress and its next task.

## Impact

- Code: `factotum.py` (`DEFAULT_MODELS`, `bar_lines`, `status_line`, plus new pure helpers that pick the active change and count its checkboxes; `lead_prompt` appends the default names when the personality has none).
- Role text: new `sub_agents/planner.md`; one bullet in `sub_agents/design.md`; in `lead.md` the personality bullet, the sub-agent style table, the `Teams and roles` table and extras line, the `Starting a subagent member` name lines and one `handled:` example; new `## Sub-agent names` section in `personalities/default.md`. The separate `pre-push-security-gate` change owns lead.md's Finish, Go mode and wrap-up text and edits the review and security rows' last cells, so the table rows will conflict textually; whichever merges second rebases.
- Tests: `tests/test_core.py` (`test_built_in_roles`, the role-table doc test, `test_lead_roster_matches_the_roles`, `LeadPromptTests` and new status-line tests).
- Docs: `docs/guides/personality.md`, `docs/concepts/lead-and-roles.md`, `docs/guides/roles-and-models.md`, `docs/reference/files.md`, `docs/faq.md`, `docs/overview.md`, `docs/index.md`, `README.md`, `DESIGN.md`, `docs/reference/settings.md`, `docs/guides/connectors.md`, `docs/reference/commands.md`, `docs/supported-harnesses.md`.
- No new dependencies, settings or release-channel effects. `feat` commits on `beta` cut a prerelease only.
