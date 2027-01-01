# Tasks

Branch `feat/agent-context-subagents` from `origin/beta` after `agent-context-lead` has merged. One commit per task, test first. `refs:` lists what the build reads besides `brief.md`.

Build plan (for swarming):
- wave 1, parallel: 1.1 spike (no code), 2.1 (`agents_json` personality), 3.1 (`sub_agents/RULES.md` and role Report sections), 3.2 (lead.md, flow.md). Only tests/test_core.py is shared, each in its own test; merge one by one and rebase the rest.
- then sequential: 4.1 (after 3.1, both edit `sub_agents/build.md` and `sub_agents/design.md`), 5.1 (after 1.1 for the numbers, 2.1 for `agents_json`, 4.1 for the role headers).
- encore: 6.1 docs, after every other task.

## 1. Spike

- [x] 1.1 SKIPPED, NOT MEASURED (no isolated login); decision recorded in design.md. Original text: Measure role scoping (no product code, no commit). Run design D6 steps 1-5 on a scratch HOME with a stub client. Record each token count and the yes/no findings under design.md "Spike results", plus one line in brief.md Gotchas. If `--agents` rejects or ignores `skills` or `mcpServers`, stop with `RESULT: questions`. Verify that the numbers are written and that each apply/skip decision cites its number. refs: design D6; factotum.py `agents_json`, `claude_launch`, `mcp_files`, `write_launch_settings`.

## 2. Personality out of sub-agents

- [x] 2.1 `feat(agents): stop appending the personality to sub-agents`. First, replace `AgentsJsonTests.test_sub_agents_get_the_personality_as_written` with `test_sub_agents_get_no_personality` (client `CLIENT-P` and global `GLOBAL-P` both absent; trailer line present). Then drop the personality entry from the shared list in `agents_json`. Verify with `make test T=tests.test_core`. refs: specs/sub-agents "Shared text is appended to every role", "A voice-only personality keeps the default names in the lead"; design D1.

## 3. Keyed rules and footer

- [x] 3.1 `feat(agents): key the sub-agent rules and add the result footer`. First, add `test_rules_are_keyed_and_state_the_footer`: keyed lines, no duplicate key, no `warmth`/`relaxed tone`, the footer template and statuses, the `example:` JSON parsing with exactly the five keys, `at most 40 lines`, `evidence file`. Add `test_role_reports_use_the_shared_footer`: no `RESULT: done - `, `RESULT: failed - ` or `RESULT: questions - ` in any role file; each role has `## Report`. Keep `test_planner_is_read_only_and_skill_free` and `test_client_role_override_with_model_setting`. Then rewrite `sub_agents/RULES.md` to design D2 and D3, and trim each role's Report section and repeated rules. Verify with `make test`. refs: specs/sub-agents "The built-in sub-agent rules"; specs/sub-agent-reports (first three requirements); design D2, D3; sub_agents/*.md.
- [x] 3.2 `feat(lead): read the sub-agent footer as data`. First, add `test_lead_reads_the_result_footer` (the `subagent.result` value phrases). Then add the `subagent.result` key to `lead.md`, keeping it within 6144 bytes, and update the `flow.md` lines that quote `RESULT: questions - ...` and `RESULT: done - ready for approval` to the new footer. Verify with `make test`, and check `wc -c lead.md` is at most 6144. refs: specs/sub-agent-reports "The lead reads the footer as data"; design D3, D7; lead.md, flow.md.

## 4. Reading diet, refs and lazy skills

- [x] 4.1 `feat(agents): narrow what build reads and when it loads skills`. First, add `test_build_reads_brief_task_and_refs` (build and design phrases) and `test_build_reads_skills_only_for_non_trivial_tasks` (the build phrases, the TDD ref kept, review's MUST line kept). Then edit `sub_agents/build.md` and `sub_agents/design.md`. Verify with `make test T=tests.test_core`. refs: specs/sub-agents "The build role reads only its brief, task and refs", "Superpowers skills are read only for non-trivial tasks"; design D5.

## 5. Role scoping

- [x] 5.1 `feat(agents): pass skills and mcpServers from role headers`. First, add `test_role_header_scopes_skills_and_mcp_servers` (client role with both keys; a role without them carries neither). Then extend the passthrough loop in `agents_json` to `skills` and `mcpServers`. Set built-in role headers, and `--strict-mcp-config` in `claude_launch`, only where design "Spike results" says it pays. Each header set gets one assertion in the same test. Verify with `make test`. refs: specs/sub-agents "The role file header"; design D6 and "Spike results"; factotum.py `agents_json`, `read_frontmatter`, `claude_launch`.

## 6. Docs

- [x] 6.1 `docs(agents): document the footer, reading diet and sub-agent prompt parts`. Update:
  - docs/concepts/lead-and-roles.md: prompt parts, footer, `blocked`.
  - docs/guides/personality.md: lead only.
  - docs/guides/roles-and-models.md: header keys `skills` and `mcpServers`, and the footer for custom roles.
  - docs/reference/files.md and `DESIGN.md`: the shared-text list.
  Run `python3 scripts/lowercase_docs.py`, then verify with `make check`. refs: proposal What Changes.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge with every task ticked, the lead archives on `chore/archive-agent-context-subagents`.
