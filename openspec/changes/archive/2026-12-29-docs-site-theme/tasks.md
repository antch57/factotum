# Tasks

Branch `docs/site-theme` from current `beta` (at or after c619a7e, which holds the merged PR #22
`docs/replace-owner-placeholders`). PR into `beta` only. See brief.md for commands.

## 1. Failing tests first

- [x] 1.1 In `tests/test_package.py` `DocsSiteTest`, add `test_every_page_is_in_the_nav` (every `docs/**/*.md` is in `nav_pages(...)`, failure names the file) and `test_theme_uses_sidebar_and_the_custom_stylesheet` (features contain neither `navigation.tabs` nor `navigation.sections`; `extra_css` lists `stylesheets/extra.css` and the file exists; every palette entry has `primary` and `accent` `custom` and a `media` query; top-level nav titles are Home, Getting started, Concepts, Guides, Reference, Security and help, Project). Verify `python3 -m unittest tests.test_package.DocsSiteTest` fails on the theme test for the right reason (tabs present, no extra_css) and the nav-coverage test passes already. Commit `test(docs): pin the sidebar nav and the custom stylesheet`.

## 2. Sidebar, nav and theme

- [x] 2.1 In `zensical.toml`: remove `navigation.tabs` and `navigation.sections`, add `navigation.instant.progress`; replace `nav` with the seven groups from design.md Decision 4; add `extra_css = ["stylesheets/extra.css"]` under `[project]`; add `font.text = "Inter"` and `font.code = "JetBrains Mono"` to `[project.theme]`; give both palette entries `media`, `primary = "custom"`, `accent = "custom"`. Verify the full suite passes and `zensical build --clean --strict` reports "No issues found".
- [x] 2.2 Create `docs/stylesheets/extra.css` (about 30 lines): commented `--fct-primary`, `--fct-accent`, `--fct-radius`, `--fct-width` on `:root`, dark overrides plus `--md-hue` under `[data-md-color-scheme="slate"]`, mapped to `--md-primary-fg-color(--light|--dark)`, `--md-typeset-a-color`, `--md-accent-fg-color` under the `custom` selectors, radius on `.md-typeset pre > code`, `.admonition`, `details`, `table:not([class])`, width on `.md-grid`. Default values from design.md Decision 6. Verify the test and the strict build pass, then commit 2.1 and 2.2 together as `docs(site): move the nav to a collapsible sidebar and add a themable stylesheet`.
- [ ] 2.3 Manual check with `zensical serve -o`: no header tabs; sidebar groups collapse and expand and the current group opens; breadcrumbs show; light/dark toggle works and dark colors read well; search finds "connector" and highlights it; code copy button works; an admonition (e.g. on `install.md`) has rounded corners; at a phone width (about 390px) the drawer opens with the nav and the TOC. Change `--fct-primary` and confirm the header recolors on reload. Report what was seen.

## 3. Docs

- [x] 3.1 Add "Customize the docs" to `docs/development.md` (under Developer commands): the two files (`docs/stylesheets/extra.css` for colors, radius, width; `zensical.toml` `[project.theme]` for logo, favicon, fonts, palette, `font = false` to stop Google Fonts), and the preview commands from brief.md, with the venv outside the checkout. Verify the strict build and full suite pass. Commit `docs(development): explain how to customize the docs site`.

## 4. Space theme and logo

- [x] 4.1 Purple and black space theme and planet logo (commit 8c53f4b): `extra.css` purple variables, near-black dark background, CSS starfield on the dark header and page; slate palette listed first with no `media` (dark default; this replaces the `media` part of 1.1 and design.md Decision 7's first draft); new `docs/assets/logo.svg` (first draft: gradient planet, tilted ring, star; replaced in 6.4) as logo and favicon.
- [x] 4.2 Shift to a deep purple, no pink: adjust `--fct-primary` / `--fct-accent` (both schemes) and any purple tints in `extra.css` and `logo.svg` so every primary and accent hue is between 250 and 285 degrees and the dark scheme reads as deep purple on near-black. Verify the strict build and the full suite pass. Done in d612c17 `docs(site): shift the theme to a deep purple`.

## 5. Failing tests for the landing and overview pages

- [x] 5.1 In `tests/test_package.py` `DocsSiteTest`, add two tests. `test_home_is_a_landing_page`: read `docs/index.md`, parse the front matter between the leading `---` lines (no YAML dependency: match the `hide:` list with a regex), assert it lists `navigation` and `toc`; assert the text has `(getting-started.md){ .md-button .md-button--primary }`, `(install.md){ .md-button }`, the exact tagline, `class="grid cards`, and no `<script`. `test_overview_opens_getting_started`: the Getting started group's first nav entry is `overview.md`; `docs/overview.md` starts with `# What is Factotum`, contains `## Next steps` as its last `## ` heading and no `grid cards`. Also extend `test_theme_uses_sidebar_and_the_custom_stylesheet`: the first palette entry has scheme `slate`, no entry has `media`, and every `--fct-primary` / `--fct-accent` hex in `extra.css` has an HSL hue between 250 and 285 (`colorsys`, standard library). Verify `python3 -m unittest tests.test_package.DocsSiteTest` fails on the two new tests for the right reason (no front matter; no `overview.md` in the nav) while the extended theme test passes, then commit `test(docs): pin the landing page and the overview page`. Done in 324f09d `test(docs): check the landing page and the overview page`.

## 6. Landing and overview pages

- [x] 6.1 Create `docs/overview.md`: `# What is Factotum`, then the current `docs/index.md` text from "Factotum loads one client's settings..." through the "What you need" tip, unchanged; end with `## Next steps`, a plain bullet list built from today's "Where to go next" table (Getting started, Concepts, Switching clients, Guides, Reference, FAQ). No cards. Add `overview.md` first in the Getting started group in `zensical.toml`.
- [x] 6.2 Rewrite `docs/index.md` as the landing page from design.md Decision 12: front matter `hide: [navigation, toc]`; hero (logo image, `# Factotum`, tagline, two buttons); four feature cards with icons, one line each and a link; "How it works" with three numbered steps; the three-line `sh` snippet. Add the `fct-hero`, `fct-features`, `fct-steps` rules to `docs/stylesheets/extra.css` (four equal columns wide, two below about 60rem, one on phones; full-height cards with the link at the bottom; centered hero; CSS step numbers), using the existing `--fct-*` variables. Grep `docs/` and `README.md` for links to `index.md` that meant the old home text and point them at `overview.md` (none today). Verify the full suite and `zensical build --clean --strict` ("No issues found"), then commit 6.1 and 6.2 together as `docs(site): add a landing page and move the intro to What is Factotum`. Done in 00189c0 `docs(site): add a landing page and a what-is-factotum overview`; the steps block and the longer card text were later dropped in 6.3.

- [x] 6.3 Center and simplify the landing page and add terminal-style type (design.md Decisions 12, 14, 15, 16): drop the "How it works" block and its `fct-steps` CSS; order hero, snippet, four cards; one terse line per card; center the page with `.md-content__inner:has(.fct-hero)` (64rem), `.fct-hero` (40rem) and a 28rem snippet; add the `--fct-mono` rule for h1 to h3, nav and header title with tight letter spacing and `overflow-wrap: anywhere`; add the `●` ok, `◐` reauth, `○` not connected legend to `docs/guides/connectors.md` and the words-only note to `docs/harness.md`. Verify the full suite and the strict build. Done in e61f1bb `docs(site): center the landing page and add the terminal-style type`.
- [x] 6.4 Replace `docs/assets/logo.svg` with the constellation the user picked (design.md Decision 10): central star with a violet glow, five thin lines to five small stars, every hue between 250 and 285. Verify the strict build. Done in 5c5560b `docs(site): use the constellation logo`.
- [x] 6.5 Tidy: in `extra.css` move the dark link color into the one `[data-md-color-scheme="slate"][data-md-color-primary="custom"]` rule with a comment and drop the duplicate card selector; in `docs/harness.md` put the glyph note on its own lines with a link to the connector guide; rewrap the "Customize the docs" list in `docs/development.md`. Verify the full suite and the strict build. Commit `docs(site): tidy the stylesheet and the glyph legend`.

## 7. Manual check (user)

- [ ] 7.1 With `~/.venvs/zensical/bin/zensical serve -o`, the user checks, together with 2.3: first visit opens dark; colors read as deep purple on near-black, no pink; constellation logo top left and as the tab icon; the landing page has no sidebar or TOC and is one centered column: logo, title, tagline, both buttons working (Get started primary, Install secondary), the three-line snippet with its copy button, then four even, quiet cards in one row at full width, and nothing else; headings, the sidebar nav and the header title are monospace while body text is sans; other pages stay left-aligned; the connector guide shows the `●` `◐` `○` legend; footer "Next" leads to What is Factotum, which ends with Next steps; at 390px wide the cards stack, the buttons fit, nothing scrolls sideways (long monospace headings wrap), and the menu button still leads into the docs (design.md Risks). Report what was seen.

## 8. Integration

- [ ] 8.1 Run the full suite, `python3 scripts/package.py --check` and `zensical build --clean --strict`; all green. Run `superpowers:requesting-code-review`, fix Critical and Important findings, then open the PR into `beta` titled `docs(site): add a sidebar nav, a space theme and a landing page` (wait for the user's yes before pushing).

## Workflow follow-up

- The live site changes at the next `beta` to `main` promotion (Pages deploys from `main`).
- After merge, archive the change with a `chore(openspec)` commit.
