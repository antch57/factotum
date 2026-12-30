# Brief: lowercase-docs

**Test**
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `origin/beta` b387277: **204 tests**, OK in a git checkout. On an exported tree (no `.git`), `test_build_contains_installable_source_files` and `test_copilot_plugin_files_are_gone` error; that is expected. `docs/site-theme` adds tests, so retake the baseline from `beta` after it merges.
- One file: `python3 -m unittest tests.test_package` (94 on b387277). One class: `python3 -m unittest tests.test_package.DocsStyleTest`.
- Also: `python3 scripts/package.py --check`, `python3 scripts/lowercase_docs.py --check` (once it exists).
- Docs build: `~/.venvs/zensical/bin/zensical build --clean --strict` must print "No issues found". The venv exists (Zensical 0.1.8, the pin in `.github/workflows/pages.yml`). Preview: `~/.venvs/zensical/bin/zensical serve -o`.

**House style**
- Branch `docs/lowercase-docs` from `beta` after `docs/site-theme` merges; PR into `beta`, squash merged. Never amend; no `!`.
- Commits in order: `test(docs): pin the lowercase docs rules`, `chore(docs): add a script that lowercases docs prose`, `test(docs): expect lowercase docs headings and nav titles`, `docs: lowercase the docs and readme`, `docs(style): add the lowercase docs rule`. Each ends with the harness's `Co-Authored-By:` trailer. None releases anything.
- Python: stdlib only, 4-space indent, `from __future__ import annotations`, `ROOT = Path(__file__).resolve().parents[1]`, argparse, `raise SystemExit(main())` (as `scripts/release_config.py`). No formatter or linter config; match the surrounding code.
- Tests: `unittest`, `test_<plain words>` names, `ROOT / ...` paths, one test per behavior, subTest tables; at most 5 new tests.
- Docs prose in the docs set is lowercase after task 3.2, so any later edit to `CONTRIBUTING.md` or `docs/` is written lowercase. `AGENTS.md` keeps its own case.

**Key files**
- `scripts/lowercase_docs.py`: new. `lowercase_markdown`, `lowercase_zensical`, `docs_files`, `check`, `rewrite`, `main`.
- `tests/test_package.py`: new `DocsStyleTest`; edit `BetaChannelDocsTest.test_release_docs_describe_the_environments`, `test_release_docs_make_branch_protection_optional`, and the `DocsSiteTest` tests that `docs/site-theme` adds. Module-top `importlib` loads (`package`, `release_version`, ...) are the pattern, but load this script inside the class.
- `zensical.toml`: `[project]` `site_name`, `site_description`, `site_author`, `copyright`, `nav`; `[[project.theme.palette]]` `toggle.name`; `[[project.extra.social]]` `name`.
- `README.md`, `CONTRIBUTING.md`, `docs/**/*.md`: rewritten by the script only.
- `AGENTS.md` ("Docs and OpenSpec"), `CONTRIBUTING.md` ("Preview the docs", checklist), `docs/development.md` ("Developer commands" block, `scripts/` row of the layout table): the written rule.

**Gotchas**
- Admonition and card bodies are indented 4 spaces: they are prose, not code. Never treat indentation as code.
- Do not lowercase the `--version` output, formula `desc`, plugin manifests, `CHANGELOG.md`, `lead.md`, `sub_agents/`, `personalities/`, `styles/` or `skills/`.
- `zensical.toml` keeps `OWNER`/`REPO` placeholders; the pages workflow fills them. They are all caps, so the rule keeps them anyway; leave `repo_name`/`repo_url` lines alone.
- `test_release_docs_make_branch_protection_optional` has an `assertNotIn` on capitalized text that would pass for nothing after the rewrite; update it, do not drop it.
- macOS BSD sed: `sed -i` fails; edit with Python or the edit tool.
- Under Factotum, never name the user's Factotum settings file in tool text.
- Never stage `openspec/`.
