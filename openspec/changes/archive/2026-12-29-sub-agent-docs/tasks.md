## 1. Set up and check the baseline

- [ ] 1.1 Create the worktree on branch `test/sub-agent-docs` from current `origin/beta`, and copy `openspec/changes/sub-agent-docs/` from the main checkout into it (including `.openspec.yaml`; leave out `brief.md` only if the lead says so). Verify: `openspec validate sub-agent-docs --strict` passes, `python3 -m unittest discover -s tests` reports 236 tests OK, and `python3 scripts/package.py --check` passes.

## 2. Guard the docs role table

- [ ] 2.1 In `tests/test_core.py`, add one test to `AgentsJsonTests`, `test_docs_role_table_matches_the_roles`: parse the role table rows in `docs/concepts/lead-and-roles.md` (backticked role in the first column, backticked model in the fourth), and assert the role set equals the `sub_agents/*.md` stems minus `RULES`, and each row's model equals the module's `DEFAULT_MODELS[role]`. Load the module the way the class already does; no `HOME` setup is needed. Prove it can fail: locally change the `docs` row's model to `sonnet`, run `python3 -m unittest tests.test_core.AgentsJsonTests` and see the new test fail on that row, then restore the page (`git diff -- docs` empty). Verify: the full suite reports 237 tests OK. Commit `test(roles): guard the docs role table against drift`.

## 3. Docs and the plan

- [ ] 3.1 Read `docs/concepts/lead-and-roles.md`, `docs/guides/roles-and-models.md`, `docs/concepts/clients.md`, `docs/reference/settings.md` and `docs/reference/files.md` against `openspec/changes/sub-agent-docs/specs/sub-agents/spec.md`: seven roles, default models, client/global/built-in whole-file precedence, header keys, `{client}` replaced in the shared files only, and at most three helpers. Scoping found no drift; fix only drift you find, run `python3 scripts/lowercase_docs.py` then `--check`, and commit `docs(roles): match role docs to the sub-agents spec`. If nothing needs fixing, make no docs commit and say so in the report. Verify: `python3 scripts/lowercase_docs.py --check` passes and the suite still reports 237 tests OK.
- [ ] 3.2 Stage the change folder `openspec/changes/sub-agent-docs/` (proposal, design, spec, tasks, brief, `.openspec.yaml`) and commit `docs(openspec): add sub-agents spec`. Verify: `openspec validate sub-agent-docs --strict` passes and `git status` is clean.

## Workflow follow-up

- After the PR merges into `beta`, run `openspec archive sub-agent-docs -y`, drop `brief.md` from the archived folder, check `openspec validate --specs --strict` (14 specs), and commit `chore(openspec): archive sub-agent-docs`.
