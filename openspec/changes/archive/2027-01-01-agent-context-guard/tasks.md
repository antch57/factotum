# Tasks

Branch `feat/agent-context-guard` from `origin/beta`, after `agent-context-lead` and `agent-context-subagents` have merged. One commit per task, test first.

Build plan (for swarming):
- wave 1, parallel: 1.1 (`owner_deny`, `GuardHardeningTests`), 2.1 (`run_guard` agent checks, `OutwardGuardTests`), 3.2 (lead.md, `LeadPromptTests`). Each touches its own function and test class; merge one by one and rebase the rest on tests/test_core.py.
- then sequential: 3.1 (after 2.1, both add branches to `run_guard`).
- encore: 4.1 docs, after every other task.

## 1. Path-based settings protection

- [x] 1.1 `fix(guard): protect settings by path, not by name`. First, extend `GuardHardeningTests.test_settings_files_are_protected_even_without_owners`: keep its three denied commands and two allowed ones, and add a denied `Read` of the global Factotum settings file (by `file_path`). Add allowed cases: a `git commit -m` naming the settings file, a `Write` outside the Factotum home whose content names it, and a `Bash` `git config branch.x.y` next to a client Claude settings path in an `echo`. Watch the new allowed cases fail. Then add `protected_path` and a resolver over file-tool paths and `shell_calls` words and redirects, per design D1, with the name-match fallback. Call it from `owner_deny` in place of `names_settings_file` on the whole text. Verify with `make test T=tests.test_core`. refs: specs/outward-guard "Protected settings paths are denied"; design D1; factotum.py `names_settings_file`, `owner_deny`, `shell_calls`, `run_guard`.

## 2. Agent calls

- [x] 2.1 `feat(guard): deny named agents and role briefs without the header`. First, add to `OutwardGuardTests`: `test_a_named_agent_is_denied`, `test_a_role_brief_needs_the_header` (deny for `build` without it, pass with `subagent: delta / repo: - / change: - / task: x`) and `test_other_agent_types_skip_the_header` (`Explore`). Then add the checks to `run_guard` for the client hook only, reading the role names the way `agents_json` does. Verify with `make test T=tests.test_core`. refs: specs/outward-guard "Agent calls with a name are denied", "Role briefs need the header"; design D2; factotum.py `run_guard`, `agents_json`.

## 3. Push gate

- [x] 3.1 `feat(guard): ask for a lead push only after the review marker`. First, add a `PushGateTests` class that builds a temp git repo with a branch and commits, then runs the lead payload through the `hook acme` subprocess: marker at HEAD → ask; marker at the parent → ask; no marker → deny containing `fct-reviewed`; marker not an ancestor → deny; `chore/archive-x` with no marker → ask; `--delete` → ask; `--tags` → ask; a sub-agent `git config branch.feat/x.fct-reviewed` → deny. Then add the branch, skip and marker logic per design D3, with `timeout=2` on each git call, next to `outward_reason`. Verify with `make test T=tests.test_core`. refs: specs/push-gate (all but the lead rule); design D3; factotum.py `git_reason`, `program_words`, `plain_words`, `outward_reason`, `remote_urls` (git call pattern).
- [x] 3.2 `feat(lead): name the review marker and trim rules the guard enforces`. First, add `test_lead_rules_name_the_review_marker` (`gate.review` contains `git config branch.<branch>.fct-reviewed`). Then edit `lead.md`: `gate.review` names the marker, and the `subagent.launch` value keeps `Never pass a name` and the header form in one line each. Check `lead.md` stays at most 6144 bytes. Verify with `make test`. refs: specs/push-gate "The lead records the review marker"; design D4; lead.md `gate.review`, `subagent.launch`.

## 4. Docs

- [x] 4.1 `docs(guard): document path protection, agent checks and the push marker`. Update:
  - docs/concepts/outward-guard.md: path-based protection, agent name and header checks, the push gate.
  - docs/concepts/workflow.md: the marker step after review.
  - docs/reference/files.md, where it describes guard behavior.
  Run `python3 scripts/lowercase_docs.py`, then verify with `make check`. refs: proposal What Changes.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge with every task ticked, the lead archives on `chore/archive-agent-context-guard`.
