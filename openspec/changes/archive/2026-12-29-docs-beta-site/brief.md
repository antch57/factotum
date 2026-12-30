# Brief: docs-beta-site

**Test**
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `origin/beta` 9502e06: **216 tests**, OK in a git checkout. On an exported tree (no `.git`), `test_build_contains_installable_source_files` and `test_copilot_plugin_files_are_gone` error. That is expected.
- One file: `python3 -m unittest tests.test_package`. One class: `python3 -m unittest tests.test_package.DocsWorkflowTest` (1 test today: `test_pages_workflow_pins_zensical_exactly`).
- Also: `python3 scripts/package.py --check` and `python3 scripts/lowercase_docs.py --check` (clean today).
- Docs build: `zensical build --clean --strict` must print "No issues found". Zensical is not installed. Use a venv outside the checkout: `python3 -m venv ~/.venvs/zensical && ~/.venvs/zensical/bin/pip install "zensical==0.1.8"` (the pin in `pages.yml`).

**House style**
- Branch `ci/docs-beta-site` from current `origin/beta` (local `main` is stale). PR into `beta`, squash merged. Never amend; no `!`.
- Commits: `test(pages): pin the combined stable and beta docs deployment`, `ci(pages): publish the beta docs under /beta/ next to the stable docs`, `docs(site): describe the stable and beta docs channels` (last). Each ends with the harness `Co-Authored-By:` trailer. `test`/`ci`/`docs` release nothing (`AGENTS.md`, Releases).
- `unittest`, 4-space indent, `test_<plain words>` names, `ROOT / ...` paths, scripts loaded with `importlib.util.spec_from_file_location` (top of `tests/test_package.py`). Keep tests lean: one per behavior. No formatter or linter config, so match the surrounding code.
- Docs prose and labels are lowercase (acronyms and code keep their case). Fix with `python3 scripts/lowercase_docs.py`, check with `--check`. Headings in `docs/release.md` are lowercase (`## environments`).
- Workflow YAML: 2-space indent, `uses:` pins as in the current `pages.yml` (`configure-pages@v5`, `checkout@v4`, `setup-python@v5`, `upload-pages-artifact@v3`, `deploy-pages@v4`).

**Key files**
- `.github/workflows/pages.yml`: the Pages job (environment `docs`). Rewrite per design.md Decision 4.
- `scripts/docs_site.py`: new channel-prep helper (design.md Decision 3). It writes `.docs-channel/main.html` with the version switcher (Decision 5, inline HTML/JS, no dependency) and the beta banner and `noindex`.
- `tests/test_package.py`: `DocsWorkflowTest` (workflow and helper tests), `BetaChannelDocsTest` (release-docs test), `PackageTest.test_a_real_owner_name_is_not_hard_coded` and `DocsStyleTest.test_docs_are_lowercase` (must keep passing).
- `docs/release.md`: add `## docs site` after `## environments` (which already describes the `docs` environment).
- `docs/development.md`: `scripts/` row of the layout table, and the "### customize the docs" text that says the build runs "on push to `main`".
- `zensical.toml`: read only. The helper patches a build copy, so do not edit it.

**Gotchas**
- `zensical.toml` keeps `OWNER`/`REPO` placeholders on purpose; the helper fills them in the build copy only. Do not rewrite docs pages: `docs/release.md` has a literal `OWNER/REPO` that must stay.
- `DocsStyleTest` checks the text values in the tracked `zensical.toml` are lowercase; helper output is never tracked, but keep its labels lowercase too.
- The `docs` environment already allows `main` and `beta`. Do not create or change environments or branch policies, and never change GitHub settings yourself.
- A workflow edit on `beta` does not run for `main` pushes until promotion (design.md, Migration Plan).
- The switcher uses channel home *paths* on the current origin, so preview under `/r/` (`preview/r/`, `preview/r/beta/`, serve `preview`), not at `/`. The theme uses instant navigation: check the switcher survives a page change (task 1.1). No footer `beta docs` link: the switcher replaces it.
- `robots.txt` is useless on a project site. Use the `noindex` meta tag.
- macOS BSD `sed -i` fails. Edit files with Python or the edit tool, and do the substitution in the helper, not in `sed`.
- Under Factotum, never name the user's Factotum settings file in tool text. Never stage `openspec/`. Delete a stray untracked `openspec/config.yaml` after `openspec` commands.

## Task 1.1 findings (2026-12-29, decided by the lead)
- custom_dir, announce, extrahead and scripts overrides work in Zensical 0.1.8 (strict build clean); `document$` exists; there are no `md-version` styles, so the switcher ships its own inline CSS in `extrahead`.
- Header placement in `.md-header__topic` fails: the first topic fades out and loses pointer events on scroll. Place the switcher in `.md-header__inner`, before `.md-header__option`. The announce-bar fallback is not needed. Update design.md Decision 5 and the PR note accordingly.
- Ship a static `<nav class="fct-version">` in the template (so JavaScript off still gives the two home links); the inline script only moves it into `.md-header__inner` and adds same-page switching. Tests in 1.3 assert this static markup in the generated `main.html`.
- Not yet browser-verified: the same-page HEAD-check click logic and the stable build; cover both in task 2.3.
