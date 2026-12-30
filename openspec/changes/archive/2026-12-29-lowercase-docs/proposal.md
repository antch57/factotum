# Proposal: lowercase-docs

## Why

The user wants the tools they make to read lowercase in their docs: "lower case looks nice".
The ask covers the docs and the README only, never the code. Acronyms stay uppercase. Today
every heading, nav title and sentence is capitalized, so this is a one-time rewrite of nearly
every docs file. It also needs a guard, or new docs will drift back to capitals.

## What Changes

- The rule: prose in the docs set is lowercase. That covers headings, sentences, list items,
  table cells, link text, image alt text, admonition and tab titles, and emphasis. Product and
  brand names in prose are lowercased too (`factotum`, `github`, `claude code`, `macos`).
  Acronyms and initialisms keep their capitals (CLI, MCP, JSON, PRs, SHA-256, `RELEASE_TOKEN`).
- What is never touched: fenced code, inline code, link and image targets, URLs, HTML tags and
  attributes, attribute lists, emoji shortcodes, front matter, admonition type markers, and
  words that look like file names or paths.
- The docs set: `README.md`, `CONTRIBUTING.md`, every `docs/**/*.md` page, and the
  reader-facing text values in `zensical.toml`: site name, description, author, copyright, nav
  titles, the palette toggle labels and the social link name.
- New stdlib script `scripts/lowercase_docs.py`. It rewrites the docs set in place, can run
  twice with no further change, and has a `--check` mode that lists files needing a rewrite,
  exits non-zero and writes nothing.
- Tests: table-driven unit tests for the script (at most five new tests, guard included). A
  guard test runs the check over the repo, so CI fails when new docs prose is capitalized. A
  few existing tests that assert capitalized headings or nav titles switch to the new
  lowercase text.
- One mechanical rewrite commit that runs the script over the docs set, kept apart from the
  script commit so it can be reviewed on its own.
- The rule written down: `CONTRIBUTING.md` and `AGENTS.md` state it and name the script, and
  `docs/development.md` lists the command.

Not in scope: code, tests' production strings, CLI output (`factotum --version` still prints
`Factotum X.Y.Z`), agent prompts (`lead.md`, `sub_agents/`, `personalities/`, `styles/`,
`skills/`), `AGENTS.md`/`CLAUDE.md` and `DESIGN.md` prose (they only gain the rule),
`CHANGELOG.md` (semantic-release writes it), plugin manifests, package metadata and the
formula `desc`. No CSS `text-transform`.

## Capabilities

### New Capabilities

- `docs-style`: the lowercase prose rule for the docs set, the script that applies and checks
  it, and the test guard that keeps new docs lowercase.

### Modified Capabilities

None. The pending `docs-site` capability (change `docs-site-theme`) names nav groups in its
scenarios. Those names still match when compared without regard to case, so no delta is needed.

## Impact

- Files: `scripts/lowercase_docs.py` (new); `tests/test_package.py` (new `DocsStyleTest`, plus
  updated assertions in `BetaChannelDocsTest` and `DocsSiteTest`); `README.md`,
  `CONTRIBUTING.md`, every `docs/**/*.md`, and the text values in `zensical.toml` (about 25 files
  and 1,100 lines measured on `beta`); `AGENTS.md` (one rule bullet);
  `docs/development.md` (the command and the `scripts/` row).
- Sequencing: this lands after `docs-site-theme` (branch `docs/site-theme`, with its landing
  and overview pages) merges to `beta`, and before `docs-beta-site`. The `docs-beta-site` draft
  writes "Factotum beta" and "Beta docs" labels and tests for "Run workflow" in
  `docs/release.md`, so it must be updated to lowercase text.
- Release: the PR is titled `docs: ...` and squash merged into `beta`, so it releases nothing.
- No new dependency. Heading anchors do not change, because the slugs are already lowercase.
