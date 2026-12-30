# Brief: docs-site-theme

**Test**
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `docs/site-theme` 8c53f4b: **206 tests, OK** (204 on `beta` c619a7e). On an exported tree (no `.git`) two tests error: `test_build_contains_installable_source_files`, `test_copilot_plugin_files_are_gone`; that is expected.
- One file: `python3 -m unittest tests.test_package`. One class: `python3 -m unittest tests.test_package.DocsSiteTest` (3 tests at 8c53f4b; 5 after task 5.1).
- Also: `python3 scripts/package.py --check` ("metadata is consistent").
- Docs build: `zensical build --clean --strict` must print "No issues found". It does NOT catch a missing nav file or an orphan page; the unit tests do.
- Get Zensical without touching the repo: `python3 -m venv ~/.venvs/zensical && ~/.venvs/zensical/bin/pip install "zensical==0.1.8"` (the pin in `.github/workflows/pages.yml`; `.venv` is not gitignored, so keep the venv outside the checkout). Preview: `~/.venvs/zensical/bin/zensical serve -o` (localhost:8000).

**House style**
- Branch `docs/site-theme` from current `beta`; PR into `beta`, squash merged. Never amend; no `!`.
- Commits: `test(docs): pin the sidebar nav and the custom stylesheet`, `docs(site): move the nav to a collapsible sidebar and add a themable stylesheet`, `docs(development): explain how to customize the docs site`, then `docs(site): deepen the theme purple` (if needed), `test(docs): pin the landing page and the overview page`, `docs(site): add a landing page and move the intro to What is Factotum`. Each ends with the harness's `Co-Authored-By:` trailer. `docs`/`test` release nothing.
- `unittest`, 4-space indent, `test_<plain words>` names, `ROOT / ...` paths, one test per behavior. No formatter or linter config; match surrounding code. TOML uses 2-space list indent and `{ "Title" = [...] }` nav entries as today.

**Key files**
- `zensical.toml`: `[project]` nav and `extra_css`, `[project.theme]` features, font, `[[project.theme.palette]]` entries.
- `docs/stylesheets/extra.css`: new; the only CSS file.
- `docs/development.md`: add "Customize the docs" under "Developer commands".
- `docs/index.md`: becomes the landing page (front matter `hide`, `fct-*` blocks). `docs/overview.md`: new, the old home text.
- `tests/test_package.py`: `nav_pages()` helper and `DocsSiteTest.test_every_nav_entry_exists`; add the two new tests to `DocsSiteTest`. `DocsWorkflowTest.test_pages_workflow_pins_zensical_exactly` pins the build command: leave it.
- `.github/workflows/pages.yml`: deploys on push to `main` only. Do not edit.
- `docs/assets/logo.svg`: constellation logo and favicon (5c5560b). Keep every hue between 250 and 285.

**Gotchas**
- `custom` must be set on BOTH palette entries or the named palette's colors override `extra.css`.
- Do not add `navigation.expand` or `navigation.prune` (expand opens every group; design.md Decision 1).
- Do not move or rename existing doc pages; `overview.md` is the only new page.
- Front matter `hide: [navigation, toc]` is read by Zensical 0.1.8 `base.html` (verified). Buttons: `{ .md-button }` / `{ .md-button--primary }` via `attr_list`; cards: `<div class="grid cards" markdown>` via `md_in_html`. Scope landing CSS under `fct-` classes so other pages are untouched.
- Keep the strict build green: every link in the new pages must resolve (`invalid_links`, `invalid_link_anchors` are on).
- `zensical.toml` keeps `OWNER`/`REPO` placeholders on purpose: the Pages workflow fills them. Leave them.
- macOS BSD sed: `sed -i` fails; edit with Python or the edit tool.
- Under Factotum, never name the user's Factotum settings file in tool text.
- Never stage `openspec/`.
