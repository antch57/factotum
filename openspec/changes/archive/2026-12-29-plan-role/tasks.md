## 1. Planner role

- [x] 1.1 Tests first in `tests/test_core.py`. Add `planner` to the list in `test_built_in_roles`. Add one test that builds the agents for a client with no overrides and checks four things: `planner` has `disallowedTools` `Edit`, `Write`, `NotebookEdit`, `MultiEdit`; its model is `sonnet`; its prompt contains `## Job`, `RESULT: done` and `not approval`; and `sub_agents/planner.md` contains none of `superpowers`, `security-review` or `sharp-edges`. Add one test that reads lead.md's `Teams and roles` table and checks that the `subagent_type` column equals the sub_agents role set and that the `planner` members are `juliet, kilo`. Add one test that `sub_agents/design.md` contains `planner`. Watch them fail for the missing role. Then make them pass:
  - add `"planner": "sonnet"` to `DEFAULT_MODELS` in `factotum.py`
  - write `sub_agents/planner.md`, following `review.md`'s header and sections: Job, Use when, How, Writes (nothing; report text only), Done when, Report. It returns ordered steps, dependencies, risks and numbered questions, and it says the plan is not approval.
  - add one bullet to `sub_agents/design.md`'s How: send one `planner` helper first, then write `tasks.md` from its ordered plan
  - in `lead.md`, add the `planner` row (Planning, juliet, kilo, ordering a goal or splitting an oversized one, read-only) to `Teams and roles`, and change the extras line to papa, quebec and romeo. Touch no other lead.md section.

  Verify: `python3 -m unittest tests.test_core` passes. Commit `feat(roles): add read-only planner role`.
- [x] 1.2 Update the role docs, lowercase:
  - `docs/concepts/lead-and-roles.md`: tree and role table row `planner` with model `sonnet`
  - `docs/guides/roles-and-models.md`: defaults list and "seven" becomes "eight"
  - `docs/reference/settings.md`: defaults line and the `models.planner` row in the `config` example
  - `docs/reference/files.md`: the `sub_agents/<role>.md` row
  - `docs/faq.md`: the seven groups
  - `docs/overview.md`, `docs/index.md`, `README.md`, `DESIGN.md`: the role lists

  Keep workflow's "plan" step name. Verify: `python3 scripts/lowercase_docs.py --check` and `python3 -m unittest discover -s tests` pass (`test_docs_role_table_matches_the_roles` included). Commit `docs(roles): document the planner role`.

## 2. Plan row in the status line

- [x] 2.1 Tests first. Add a table-driven pure test beside `test_bar_lines_format_the_rows` for `plan_progress(text)` and the row text. It covers:
  - grouped `1/3 · next 1.2 Add the role file`
  - flat with `X` giving `1/2 · next 2 Second`
  - `· all done`
  - no boxes gives no row
  - a title with no number gives `· next <title>`
  - escape, tab and bell stripped to `Fix red thing`
  - a change name with odd characters cleaned
  - cut to `COLUMNS - 4` with `…` at `COLUMNS` `40`

  Add a check that `bar_lines("acme", [], {}, None)` is still `factotum: acme`. Watch them fail. Then add `plan_progress`, `plan_row` and an optional `plan=None` on `bar_lines` in `factotum.py`, which appends the row last and unpadded. Verify: `python3 -m unittest tests.test_core` passes. Commit `feat(status-line): format the plan row`.
- [x] 2.2 Tests first. Add one `main(["status-line", "acme"])` test with `workspace` set to a temp folder and `subprocess.Popen` patched. Each case is a subtest:
  - the newest `tasks.md` wins
  - `archive` is skipped
  - no connectors gives exactly `factotum: acme\nplan: plan-role 1/3 · next 1.2 Add the role file\n`, with no `Popen` call
  - with connector `jira` the plan row is third
  - an invalid settings file gives exactly `factotum: acme\n` and exit 0
  - a mode-`000` `tasks.md` gives exactly `factotum: acme\n` (skip when running as root)

  Watch them fail. Then add `active_tasks(workspace)` (glob `projects/*/repos/*/openspec/changes/*/tasks.md`, regular files only, newest mtime, read at most 256 KiB) and wire it into `status_line()` inside its own `try`. The workspace comes from `resolve(client)`, and it only runs when the client folder exists. Verify: `python3 -m unittest tests.test_core` passes, and the existing status-line tests are unchanged. Commit `feat(status-line): show the active change's progress`.
- [x] 2.3 Update the status-line docs, lowercase:
  - `docs/supported-harnesses.md` ("the status line" section and its example)
  - `docs/guides/connectors.md` (the "second row" wording)
  - `docs/reference/commands.md` (`status-line`)
  - `docs/reference/settings.md` (the `status_line` row: "both rows" becomes all rows)
  - `docs/reference/files.md` (the status-line row)
  - `DESIGN.md` (the status-line paragraph)

  Each says how the active change is picked, the row format, that it is left out when nothing is active, and that `status_line` is still the one switch. Verify: `python3 scripts/lowercase_docs.py --check` and the full suite pass. Commit `docs(status-line): document the plan row`.

## 3. Final checks (run after section 4)

- [x] 3.1 Run `python3 -m unittest discover -s tests` (baseline 237 tests, all passing on `beta` at 2fb74b6, plus the new ones), `python3 scripts/package.py --check` and `python3 scripts/lowercase_docs.py --check`, all from the git checkout. In a real `fct <client>` session, confirm `planner` is offered as a `subagent_type`, and that with an active change the bottom rows show `plan: <change> d/t · next ...`. No commit.
- [x] 3.2 Last step before push: run the local code review and the security review in parallel, through the review and security groups, as defined by the separate `pre-push-security-gate` change. Fix the Critical and Important findings before asking to push and open the PR into `beta`. No commit unless fixes are needed (`fix(...)`).

## 4. Sub-agent names in the personality

- [x] 4.1 Tests first in `tests/test_core.py`:
  - change `test_lead_roster_matches_the_roles`: parse lead.md's `Teams and roles` table with three columns (rows whose first cell is backticked); its `subagent_type` set equals the sub_agents role set. Then check `lead.md` contains none of `alpha`, `bravo`, `hotel`, `juliet`, `kilo`, `delta`, `papa`, `quebec`, `romeo` as whole words (`re.search(r"(?i)\bNAME\b", ...)`), and does contain `## Sub-agent names`.
  - add `test_default_personality_names_every_group`: take the `## Sub-agent names` section of `personalities/default.md`; its two-column members table (backticked first cell) has the role set as keys, `design` is `bravo, hotel` and `planner` is `juliet, kilo`; the section contains `| bravo | Designer |` and `papa, quebec, romeo`.
  - in `LeadPromptTests` add three tests: a client `personality.md` of `CLIENT-P` gives a prompt with `CLIENT-P` before the one `## Sub-agent names` and the row ``| `design` | bravo, hotel |``; a client personality ``# Band\n\n## Sub-agent names\n\n| `design` | peter |\n`` gives `peter`, one `## Sub-agent names` and no `bravo`; with no overrides `## Sub-agent names` appears exactly once.
  - add a test that with client personality `CLIENT-P` no sub-agent prompt from `agents_json` contains `## Sub-agent names`.
  - add a test that lead.md, whitespace collapsed with `" ".join(text.split())`, contains `voice, tone and sub-agent names` and ``never changes a rule, a `subagent_type`, a branch name or a tool argument``.

  Watch them fail for the missing section. Then make them pass:
  - in `factotum.py` add `NAMES_HEADING = "## Sub-agent names"` with the constants, a pure `names_section(text)` (the section from a line exactly that heading, trailing spaces allowed, to the next `## ` heading or the end; else `None`), and in `lead_prompt()` append the built-in `personalities/default.md` section right after the personality when the resolved personality has none. Leave `agents_json()` alone.
  - add the `## Sub-agent names` section to `personalities/default.md` as in design decision 11 (names moved verbatim from lead.md; planner juliet, kilo; extras papa, quebec, romeo). Leave `focused.md` and `playful.md` alone.
  - edit `lead.md` exactly as design decision 13 says. Do not touch the Finish step, Go mode or the wrap-up bullet (owned by `pre-push-security-gate`).

  Verify: `python3 -m unittest discover -s tests` passes. Commit `feat(personality): move sub-agent names into the personality`.
- [x] 4.2 Update the docs, lowercase:
  - `docs/guides/personality.md`: the table row becomes voice, tone and sub-agent names; add a "rename the sub-agents" section: copy the whole `## Sub-agent names` section from `personalities/default.md`, edit names, nicknames, members and extras; a personality without it keeps the defaults; `subagent_type`s, branches and tool arguments never change; sub-agents see the personality as written.
  - `docs/concepts/lead-and-roles.md`: the "its voice comes from `personality.md`" line also says the sub-agent names come from it.
  - `docs/reference/files.md`: the global `personality.md` row (voice and sub-agent names) and the `personalities/` row.
  - `docs/supported-harnesses.md`: the `--append-system-prompt` row adds "plus the default sub-agent names when the personality has none".
  - `DESIGN.md`: Launch step 3 says the same.

  Verify: `python3 scripts/lowercase_docs.py --check` and the full suite pass. Commit `docs(personality): document sub-agent names in the personality`.

## Workflow follow-up

- After the PR into `beta` is squash merged, archive this change with a `chore(openspec): archive plan-role` commit.
