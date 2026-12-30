# brief: sub-agent-docs

**Test**
- Full suite: `python3 -m unittest discover -s tests` (baseline on `origin/beta` 961b4fd: 236 tests OK, from a git checkout).
- One class: `python3 -m unittest tests.test_core.AgentsJsonTests` (11 tests OK today).
- Also: `python3 scripts/package.py --check`; after any docs edit `python3 scripts/lowercase_docs.py --check`.
- Spec: `openspec validate sub-agent-docs --strict`.

**House style**
- Branch `test/sub-agent-docs` from `origin/beta`; PR into `beta` (squash). Never work on `main` or `beta`.
- Conventional Commits `type(scope): subject`; scopes here: `test(roles)`, `docs(roles)`, `docs(openspec)`. Keep the harness's `Co-Authored-By` trailer. Never amend.
- Python: 4-space indent, stdlib `unittest`, one test per behavior. No linter or formatter is configured; match `tests/test_core.py`.
- Docs prose is lowercase (acronyms and code keep their case).

**Key files**
- `factotum.py` `agents_json`: builds the `--agents` JSON (role union, model choice, shared text, `{client}`).
- `factotum.py` `resolve_markdown`, `read_frontmatter`, `DEFAULT_MODELS`: layering, header parsing, built-in models.
- `sub_agents/RULES.md` and `sub_agents/{build,design,docs,research,review,security,triage}.md`: built-in rules and roles.
- `lead.md` `## Teams and roles`: group-to-member-name roster.
- `tests/test_core.py` `AgentsJsonTests`: where the new drift test goes.
- `docs/concepts/lead-and-roles.md`: the role table the test parses (role col 1, default model col 4).
- `docs/guides/roles-and-models.md`, `docs/concepts/clients.md`, `docs/reference/settings.md`, `docs/reference/files.md`: other role docs.

**Gotchas**
- On an exported (non-git) tree two `test_package` tests error; take baselines in the worktree.
- The drift test passes at once because the docs agree today; prove it fails by mutating the table locally, then restore it.
- Do not change `factotum.py`, `lead.md` or `sub_agents/`: this change specifies them, it does not edit them.
- macOS BSD sed: `sed -i` fails; use the edit tool or Python.
- `openspec new change` leaves a stray untracked `openspec/config.yaml`; delete it.
- Under Factotum, the guard blocks naming the user's settings file in tool text.
