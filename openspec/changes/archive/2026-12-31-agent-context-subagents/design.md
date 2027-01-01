## Context

`agents_json` (factotum.py) builds each sub-agent prompt as the role body + `RULES.md` + style + personality. On beta f787bee the built-in role files total 19533 bytes, of which `RULES.md` is 2364. The personality is appended to all eight roles, and the lead already gets it. Reports end with `RESULT: <status> - <free text>`. `flow.md` (from `agent-context-lead`) keys go mode on `RESULT: done`, and `pre-push-review` checks `RESULT: done` with no Critical or Important finding. Role frontmatter passes only `tools` and `disallowedTools`. No role is scoped to skills or MCP servers, and the lead starts with every configured MCP server.

## Goals / Non-Goals

**Goals:**
- No personality bytes in sub-agent prompts.
- Keyed, short `RULES.md`; role files say only what is role-specific.
- A footer the lead can read mechanically, and bodies with a bound.
- Builds read less by default.
- Measured, not guessed, role scoping.

**Non-Goals:**
- No hook that parses or enforces the footer (see D4).
- No change to skill pinning, the helper cap, the roster or the model defaults.
- No change to how the lead writes briefs beyond dropping personality from sub-agents. The style line from the names table stays in the brief.

## Decisions

### D1. Drop personality from `agents_json`
Remove `("personality.md", "personalities/default.md")` from the shared list. The names table lives in the lead prompt only. **Why not keep a voice line for sub-agents:** they never speak to the user. The lead restyles their reports anyway.

### D2. `RULES.md` as keys
One rule per line under `## Sub-agent rules`: `role`, `scope`, `never`, `blocked`, `side-issue`, `helpers`, `swarm`, `ask`, `report`, `footer`, `example`, `evidence`, `words`, `lessons`. The `## Lessons & Feedback` heading folds into `lessons:`. The required phrases stay verbatim: `working for the client {client}.`, `Never push`, `at most 3 helpers for the whole job`, `RESULT:`. Roles drop lines that restate the rules: the swarm paragraphs in `build.md`, `review.md` and `design.md`, the "Never push" in `build.md`, and the free-text `RESULT:` lines in every Report section.

### D3. Footer `RESULT: <s> <json>`
The brief proposed `RESULT: {"s":"done",...}`. I chose the prefixed form: `RESULT: done {"sum":"...","files":[],"tests":"...","q":[],"conf":"high"}`.
- **Why:** `RESULT: done` is already the contract in `flow.md` go mode, in `pre-push-review` ("reported `RESULT: done`") and in the planner test. Keeping the prefix means no delta to those specs, and the status stays greppable without a JSON parser.
- The JSON half is one line so a tail read gets it whole.
- `blocked` is new: a denied call or a missing dependency, as distinct from `failed` (tried and could not).
- Design's "ready for approval" becomes `RESULT: done {"sum":"ready for approval",...}`, and the `flow.md` steps that quote the old lines are updated to match.
- **Open:** question 1 asks the lead to confirm the prefixed form over the brief's pure-JSON form.

### D4. No deterministic footer check for now
A `SubagentStop` hook could reject a missing footer. But `write_launch_settings` only writes `PreToolUse` today, so it would be new plumbing, and the lead rule "ask once, then treat it as failed" covers the failure cheaply. If the spike (D6) shows that SubagentStop hooks get the final message and cost nothing per call, the finding is recorded and offered as a follow-up change, not built here.

### D5. Reading diet and lazy skills
- `build.md`: read `brief.md`, the task and its `refs:`. Read more only when a failing test, an error or a ref points at it. This replaces "Read the design and existing code before editing."
- `design.md`: every task ends with `refs:`.
- Skills: `build.md` reads its TDD and verification skills only for non-trivial tasks. Trivial means one file with no behavior change, or docs only.
- Review and security are unchanged: their skills are the point of the role.
- Design always does big changes now (`agent-context-lead` size.big), so brainstorming stays.

### D6. Spike first (task 1), apply only what pays
Measure on a scratch HOME with a stub client (never the user's real config):
1. **Baseline:** launch `claude -p` with the current `--agents` JSON, have one `research` sub-agent answer a trivial question, and record the sub-agent's input tokens from `--output-format json` usage. Repeat for `build`.
2. **Skills:** the same run with `skills:` set to the role's own skills. Record the token delta and whether other plugins' skill listings disappear from the sub-agent's context.
3. **MCP:** the same run with one stub MCP server configured, first with `mcpServers:` empty for the role, then without the key. Record the delta.
4. **Lead:** a lead launch with `--strict-mcp-config --mcp-config <client MCP file>`, compared with one without. Record whether user-level servers still load, and the delta.
5. Check that `--agents` accepts `skills` and `mcpServers`. If it rejects or ignores them, stop and report `questions` so the lead can drop the header requirement's new keys.

**Apply rule:**
- Set a built-in role's `skills:` or `mcpServers:` only if it saves tokens, or if it removes tools the role must never use (least privilege) at no loss.
- Add `--strict-mcp-config` only if user-level servers leak into the lead today and the client MCP file already carries the lead's connectors.
- The lead keeps its connectors in every case.
- Numbers go into this file under "Spike results" and into `brief.md` Gotchas.

### D7. Lead `subagent.result` rule
One new key in `lead.md`, within the 6144-byte cap set by `agent-context-lead` (about 250 bytes). If the cap is tight, shorten `subagent.launch` rather than raise the cap.

## Risks / Trade-offs

- [A custom client role that still prints the old free-text line] → `RESULT: done - x` has an unparsable JSON half, so the lead asks once for the footer and treats a second miss as `failed`. This is strict on purpose. Docs tell overriders to switch, and the release notes call it out.
- [Build skips context it needed] → `refs:` is written by design, which has read the code. Build may still read more when a test or error points there.
- [Spike costs real tokens] → a handful of `claude -p` runs on a trivial prompt. This is tooling, not product code, so no test is written for it.
- [Personality removal changes sub-agent tone] → intended. Report style is now set by `RULES.md` `words:`.

## Migration Plan

Pre-release, no shims. Client and global `RULES.md` or role overrides keep working: they are chosen whole by layer. Docs say to update the footer line.

## Spike results

Not measured: `claude -p` is not logged in under the scratch HOME and no isolated login was available, so D6 steps 1-5 ran no live calls and there are no token counts. No real credentials were used.

Decisions (apply rule: no measured saving, so no change):
- Built-in role headers get no `skills` or `mcpServers` (no number shows a saving; least-privilege was not measured).
- The lead launch gets no `--strict-mcp-config` (no measurement that user-level servers leak).
- Only the client-role passthrough of `skills` and `mcpServers` in `agents_json` ships; task 5.1 sets no built-in headers. Whether `--agents` honours those keys is unverified.
- A later measured spike can add built-in headers or `--strict-mcp-config`.
