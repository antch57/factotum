## Why

Every sub-agent prompt carries the role body plus `RULES.md`, the technical style and the whole personality (`agents_json` in `factotum.py`). The personality is voice for the user, and sub-agents never talk to him, so those bytes buy nothing. `RULES.md` is prose that asks for "a little human warmth". Reports end with a free-text `RESULT:` line the lead has to interpret, and the bodies have no length bound. Builds re-read the design and code by habit. Every role also loads its Superpowers skills from disk, even for a one-line task. On top of that, no role is scoped to the tools, skills or MCP servers it needs, so each sub-agent may inherit the full tool list and every MCP server's tool definitions.

## What Changes

- Sub-agent prompts are the role body + `RULES.md` + technical style. The personality is no longer appended: it reaches only the lead.
- `sub_agents/RULES.md` is rewritten as agent-first `key: value` rules. Role files keep only role-specific lines. The role bodies' "Technical style section below" pointers stay, since the style is still appended.
- Reports end with one structured footer line: `RESULT: <s> {"sum":"...","files":[],"tests":"...","q":[],"conf":"high|med|low"}`. `<s>` is one of `done`, `failed`, `blocked` or `questions`. The `RESULT: <s>` prefix keeps every existing `RESULT: done` check and the go-mode trigger working. The body is at most 40 lines, and longer evidence goes to a file in the sub-agent's temp or scratch folder, named in the report. "Human warmth" and the "relaxed tone" lines are dropped.
- The build role reads `brief.md`, its own task and the task's `refs:` only. Design writes a `refs:` line on every task. Anything beyond the refs is read only when a test or the refs point at it.
- Superpowers skills are read from disk only for non-trivial tasks. Trivial means one file, no behavior change, or docs only. Skill pins are unchanged. Review and security keep their mandatory skills.
- Task 1 is a measured spike on role scoping: `tools:`, `skills:` and `mcpServers:` in role frontmatter passed through `agents_json`, and `--strict-mcp-config` on the lead. The scoping is applied only where the spike shows a token saving, or where it is plain least-privilege with no loss. The lead keeps its connectors.

## Capabilities

### New Capabilities

- `sub-agent-reports`: the structured footer, the body bound, the evidence file and how the lead reads the status.

### Modified Capabilities

- `sub-agents`: shared text no longer includes the personality; the built-in rules are keyed and state the footer; the build role's reading diet and `refs:`; lazy Superpowers skills; role frontmatter scoping (only what the spike proves).

## Impact

- Code: `factotum.py` `agents_json` (shared list; `skills` and `mcpServers` header passthrough; built-in values only if the spike pays), `claude_launch` (`--strict-mcp-config` only if the spike pays; `probe_states` already uses it). Also `sub_agents/RULES.md`, every `sub_agents/*.md` Report section, `sub_agents/build.md`, `sub_agents/design.md`, and the `flow.md` and `lead.md` lines that quote the footer.
- Tests: `tests/test_core.py` `AgentsJsonTests` (`test_sub_agents_get_the_personality_as_written` replaced; shared-text and rules tests).
- Docs: docs/concepts/lead-and-roles.md, docs/guides/roles-and-models.md, docs/guides/personality.md, docs/reference/files.md, `DESIGN.md`.
- Ordering: second of three. It lands after `agent-context-lead`, which creates `flow.md` and the neutral personality, and before `agent-context-guard`. `remove-harness-flag` reshapes `claude_launch`/`launch`, so land it first. `task-switcher`, `drop-owner-repo-placeholders`, `docs-version-dropdown` and `status-bar-opt-out` do not touch `agents_json` or `sub_agents/`. `drop-owner-repo-placeholders` touches `lead.md` only in its placeholder lines.
