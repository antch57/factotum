## Context

Factotum's lead sends work to role groups. Each built-in role is a `sub_agents/<role>.md` file that `agents_json()` turns into one `--agents` entry. Its model comes from the `models` setting, then the file's `model` header, then `DEFAULT_MODELS`. Read-only is enforced only by the `disallowedTools` header; the guard never checks role names. Design currently goes straight from a goal to one OpenSpec change, and nothing orders the work first.

The status line is `python factotum.py status-line <client>`, which Claude Code runs every 10 s (`STATUS_REFRESH`). Claude Code debounces it and cancels a run that is still going. `status_line()` prints `bar_lines()` (row 1 `factotum: <client>`, row 2 connectors, right-aligned) and may spawn one detached `connector-state` check. It must never raise: a non-zero exit triggers the `printf` fallback and doubles row 1. A run takes about 0.03 s today.

Active OpenSpec changes live untracked in each repo's main checkout at `<workspace>/projects/*/repos/*/openspec/changes/<change>/`. Builds tick `tasks.md` there, never in worktrees (`sub_agents/build.md`).

The separate `pre-push-security-gate` change is being drafted at the same time and edits lead.md's Finish step, Go mode, wrap-up bullet and the review and security rows' last cells. This change touches lead.md's personality bullet, sub-agent table, `Teams and roles` table, extras line, `Starting a subagent member` lines and one example.

Sub-agent names today: `lead_prompt()` joins `lead.md`, `style.md` and `personality.md` (each client, then global, then built-in, whole file, via `resolve_markdown()`), then `notes.md` and `threads.md`. `agents_json()` appends `RULES.md`, `style.md` and `personality.md` to every role body. `lead.md` hardcodes the nickname table (alpha..india), the Members column of `Teams and roles` and the extras line, and tells the lead to write "You are <name> '<nickname>': ..." as each brief's second line. The personality is "voice and tone only", so a personality like the user's local `goose` (Coach, band names) can only add a display mapping in prose; it cannot change the names the lead uses. Names are not identifiers: the lead never passes `name`, so `subagent_type`, agent ids, branches and tool arguments do not depend on them.

## Goals / Non-Goals

**Goals:**
- A read-only `planner` role that orders work before design writes a change, and that the lead can use to split an oversized goal into ordered changes.
- A glanceable `plan:` row with the active change's progress and next task.
- Both stay inside existing patterns: a role file plus a `DEFAULT_MODELS` entry, and a pure row builder beside `bar_lines()`.
- Sub-agent names live in the personality, so a personality fully controls them, while every custom personality written before this change keeps working unchanged.

**Non-Goals:**
- Replacing design, renaming the workflow's "plan" step, or giving planner any write access.
- A new setting, a cache, a background check, or anything spawned for the plan row.
- Choosing the active change by git branch, by session or by a pointer file.
- Showing more than one change, or parsing anything in `tasks.md` beyond checkbox lines.
- A separate names file or setting, a named-personality selector, or editing the user's own personality files. Changing `subagent_type`s, branch names or the brief's header format.

## Decisions

1. **One change, two parts (option C).** The role and the row ship together because both serve "see and order the plan". The other option, having design run the built-in Plan agent, was rejected: the lead has no roster group for it, it has no model default to tune, and its name clashes.
2. **The name is `planner`, not `plan`.** This avoids the built-in `Plan` agent type and leaves `docs/concepts/workflow.md`'s "plan" step as it is.
3. **The planner comes before design and does not replace it.** Design sends one `planner` helper first, which counts against the existing 3-helper cap in `RULES.md`. The lead sends `planner` directly only to split a goal that is too big for one change. The planner returns report text only, and its plan is not approval.
4. **Read-only through the header.** `disallowedTools: Edit, Write, NotebookEdit, MultiEdit`, the same as `review.md`. The default model is `sonnet` in `DEFAULT_MODELS`, and the file header says the same. The role uses no Superpowers skill, so `RELIED_PLUGINS` and the "only security names security skills" test are not affected.
5. **The roster row is Planning: juliet, kilo.** They come from the extras, which become papa, quebec and romeo. No new names are invented.
6. **The active change is the newest `tasks.md` by mtime.** It is cheap, needs no state, and follows the change being built, because builds tick boxes in the main checkout. The cost is that touching an old `tasks.md` moves the row to that change. That is acceptable and easy to explain.
7. **The row format.** It is `plan: <change> d/t · next <n> <title>`, or `· all done`. It is left-aligned, sits after connectors, and is cut with `…` to `COLUMNS - 4` when the width is known. Done means `x` or `X`, with OpenSpec's loose spacing allowed. A file with no boxes gives no row.
8. **Pure helpers, wired into `status_line()`.** Three helpers:
   - `active_tasks(workspace)` returns a path or `None`.
   - `plan_progress(text)` returns done, total, number and title.
   - `plan_row(change, progress, columns)` returns a string or `None`.

   `bar_lines()` gains an optional `plan=None` argument that it appends, so the existing table test keeps passing unchanged. `status_line()` finds the workspace through `resolve(client)` and reads `tasks.md` inside its own `try`. Every error drops only the plan row. The plan row runs only when the client folder exists and the name matches `CLIENT_NAME`, as connectors do.
9. **Sanitize like connectors.** The change name goes through the `clean_connector()` regex, capped at 40 characters. In the title, ANSI escape sequences are stripped, whitespace is collapsed, characters that are not printable are dropped, and the ends are trimmed. This keeps terminal control out of a row drawn from repo files.
10. **No new setting.** `status_line: false` already removes the whole `statusLine`, so it also hides this row.

11. **Names live in a `## Sub-agent names` section of the personality.** The user asked for names in the personality, not a new file. The built-in `personalities/default.md` gets the section, moved verbatim from `lead.md`: the name/nickname/style table, "Anyone else uses a plain, polite professional style.", a two-column members table (``| Group (`subagent_type`) | Members |``, one row per built-in role, planner juliet, kilo) and the line "Extras, borrowed when a group is all out: papa, quebec, romeo." It opens with one sentence: names are for the lead's bookkeeping and the brief's header; they never change a `subagent_type`, a branch or a tool argument. `focused.md` and `playful.md` get no copy, so there is one table to maintain.
12. **Fallback in `lead_prompt()` only.** A section is a line exactly `## Sub-agent names` (trailing spaces allowed) up to the next `## ` heading or the end. A pure helper `names_section(text)` returns it or `None`. When the resolved personality has none, `lead_prompt()` appends the built-in default's section right after the personality text. So `focused`, `playful` and every existing custom personality (the user's `goose` included) keep today's names with no edit, and a personality that adds the section replaces them whole. `agents_json()` is unchanged: sub-agents get the personality as written and no fallback, because they don't hand out names; the "Shared text is appended" requirement stays as it is. The cost: a personality that carries the section sends the table to every sub-agent too (about 25 lines each). Stripping it is a later option.
13. **Exact `lead.md` text.**
   - Personality bullet: "**Personality** (the personality text at the end of your prompt): voice, tone and sub-agent names. Its `## Sub-agent names` section names the sub-agents; it never changes a rule, a `subagent_type`, a branch name or a tool argument." The rest of the bullet ("It colors every interaction, ...") stays.
   - `## The subagent`: the nickname table and "Anyone else ..." line become "Names, nicknames, each group's members and the extras come from `## Sub-agent names` in the active personality." The brief-header format sentence stays.
   - `Teams and roles`: columns ``Group (`subagent_type`) | Group focus | For``; the extras line becomes "When a team is all out, borrow from the extras in `## Sub-agent names`."
   - `Starting a subagent member`: "the first free one from the group's members in `## Sub-agent names`" and "The second line: their style, from the name table in `## Sub-agent names`."
   - The `handled: delta's starting pno task 3.` example becomes `handled: <name> is starting pno task 3.`
14. **Spec deltas.** The requirement "The lead's group roster" is REMOVED (OpenSpec MODIFIED blocks can't drop scenarios, and all three of its scenarios read `lead.md`) and replaced by ADDED requirements: the lead's table names no sub-agents, the default personality names them, a personality's own names replace the defaults, a personality without names keeps them, and the personality's reach in the lead. Each description stays under 500 characters.

## Risks / Trade-offs

- [Glob cost on big workspaces] → The pattern has a fixed depth (`projects/*/repos/*/openspec/changes/*/tasks.md`), uses one `stat` per match and reads one file. Only the chosen `tasks.md` is read, capped at 256 KiB.
- [A hostile `tasks.md` in a cloned repo] → Only checkbox lines are parsed, the text is sanitized, and the file is never run. Only regular files are read, so a FIFO cannot hang the run.
- [Mtime picks the "wrong" change] → Documented behavior. Ticking a box in the intended change brings it back.
- [The parallel `pre-push-security-gate` change also edits `lead.md`] → Its Finish, Go mode and wrap-up text don't overlap. It also edits the review and security rows' last cells, and this change drops the Members column from those same rows, so expect a textual conflict on two table lines. Whichever merges second rebases onto `beta` and keeps both edits (three columns, its new For text).
- [A personality's section replaces the defaults whole] → A personality that names only some groups leaves the others without members. The docs say to copy the whole section from `personalities/default.md` and edit it.
- [A personality could rename sub-agents with misleading names] → Names are bookkeeping only; the lead never passes `name`, and `subagent_type`, branches and tool arguments are untouched. The guard does not read names.
- [The planner adds a step to every design] → It is one helper with report text only, on a `sonnet` default. The user can turn the model down per client with `models`.

## Migration Plan

Nothing to migrate. Existing clients get `planner` and the row at their next launch. Existing custom personalities keep the default names through the fallback; to rename sub-agents, copy the `## Sub-agent names` section from `personalities/default.md` into the personality and edit it. A client or global `lead.md` override written before this change still carries its own names and keeps working; it also receives the default section, which it may ignore. A client that already has `roles/planner.md` keeps its own file whole, because the client layer wins. Rollback is a revert of the commits.

## Open Questions

None. The lead accepted all seven recommendations, and the user asked to fold the names move into this change (decisions 11 to 14).
