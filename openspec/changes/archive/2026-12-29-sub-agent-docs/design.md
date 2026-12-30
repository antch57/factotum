# Design

## Context

See proposal.md for the motivation. Today's behavior, read from `origin/beta` at `961b4fd`:

- `agents_json(client)` in `factotum.py` builds the `--agents` JSON passed by the launcher (`argv += ["--agents", agents_json(client), ...]`). It unions the `*.md` stems of `sub_agents/`, `~/.factotum/roles/` and `~/.factotum/clients/<client>/roles/`, minus `RULES`.
- `resolve_markdown(client, name, builtin)` picks client, then global, then built-in for each role file and for `RULES.md`, `style.md`, `personality.md`.
- `read_frontmatter` parses the `---` header; `description`, `model`, `tools` and `disallowedTools` are used. The built-in files also carry `name:`, which is ignored.
- Model: `models` setting rows whose source is not `built-in`, then the header `model`, then `DEFAULT_MODELS`.
- `{client}` is replaced only in the shared files; the body only goes through `render_skill_refs` (covered by `security-review-skills`).
- The helper cap (3) is prose in `sub_agents/RULES.md`; the group roster is prose in `lead.md` (`Teams and roles` table). Neither is enforced by code.
- Existing tests in `tests/test_core.py` (`AgentsJsonTests`, `test_rules_kept_cut_features_gone`, `test_role_override_without_a_model_uses_the_default`) already cover most of the spec's code behavior.

Docs checked while scoping: `docs/concepts/lead-and-roles.md`, `docs/guides/roles-and-models.md`, `docs/concepts/clients.md`, `docs/reference/settings.md`, `docs/reference/files.md`. All agree with the code today: seven roles, the same default models, whole-file precedence, `{client}` in shared files only, at most three helpers. No drift was found.

## Goals / Non-Goals

**Goals:**

- One `sub-agents` spec that matches the code today, so later role changes have a contract.
- One cheap test that catches the most likely drift: a role added, removed or re-modelled without the docs' role table following.

**Non-Goals:**

- Changing any role text, `lead.md`, `factotum.py` or a setting.
- Enforcing the helper cap or the roster in code.
- Skill references and pins (already in `security-review-skills`) and the guard's sub-agent rules (already in `outward-guard`).
- A test for every docs sentence; the dev guide says to assert docs text only when it is a contract.

## Decisions

- **One capability, `sub-agents`.** It owns discovery, layering, header, models, shared text, the built-in set, the rules and the roster. Alternative: fold it into `settings`; rejected because only the `models` key is a setting and the rest is role behavior.
- **The roster and helper cap are specified as built-in text.** They live in prompt files, not code, so the requirements say what the built-in files state. Alternative: leave them out; rejected because the goal names them and later changes to them should go through a spec.
- **One drift test, against `docs/concepts/lead-and-roles.md` only.** It parses that page's role table (first column backticked role, the `default model` column) and compares it with the `sub_agents/*.md` stems minus `RULES` and with `DEFAULT_MODELS`. That table is the one place listing every role with its model, so it is the most likely to drift. It needs no `HOME` setup and runs in milliseconds. Alternatives: also parse the prose default lists in `roles-and-models.md` and `settings.md` (brittle sentence parsing), or check `lead.md`'s roster (a prompt, not a doc); both rejected to keep it to one test. The other pages' defaults are covered by the spec and the final docs task's manual check.
- **The new test passes on its first run.** The docs agree today, so test-first here means proving it can fail: the build task breaks the table locally (for example, change `docs` to `sonnet`), watches the test fail naming that role, then restores it.

## Risks / Trade-offs

- [The test ties a docs table's layout to a test] → It parses only the role and default model columns and fails with a message naming the page, so a layout change is a one-line fix.
- [Roster and cap specs can drift from `lead.md` and `RULES.md` with no test] → The existing `test_rules_kept_cut_features_gone` and `test_the_flow_is_in_the_built_in_files` read those files; reviewers check prompt edits against the spec. Accepted to keep the change small.
- [The lowercase docs check rewrites prose] → No docs edit is planned; if the docs task edits a page it runs `python3 scripts/lowercase_docs.py --check`.
