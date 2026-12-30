# Proposal: docs-site-theme

## Why

The docs site looks plain and its top bar is cluttered: `navigation.tabs` turns all ten
top-level nav entries into header tabs. The user wants a left sidebar with grouped,
collapsible sections and a theme they can restyle themselves without learning the theme
engine. After seeing the first build, they chose a deep purple and near-black space theme
with a new logo. They also want a real landing page instead of opening straight into the
docs, and a tidier home: today the "What you get" cards sit at the bottom, after a tip, in
uneven rows.

## What Changes

- Drop the header tabs (`navigation.tabs`) and the always-open sections
  (`navigation.sections`), so the left sidebar holds the whole nav as collapsible groups; the
  group holding the current page opens by itself. The right-hand table of contents stays.
- Regroup the nav into seven top-level entries (Home, Getting started, Concepts, Guides,
  Reference, Security and help, Project). Existing page files do not move.
- Add one stylesheet, `docs/stylesheets/extra.css`, holding a handful of CSS variables
  (primary and accent color for light and dark, dark background, corner radius, page width)
  that restyle the site. Wire it in with `extra_css` and set both palettes to
  `primary = "custom"` / `accent = "custom"` so the variables take effect.
- Space theme: deep purple on near-black, no pink, a faint pure-CSS starfield on the dark
  header and page. Dark is the default scheme; the sun/moon toggle switches to light.
- New logo `docs/assets/logo.svg`: a constellation, one bright central star linked by thin
  lines to five small stars, deep purple to light violet with no pink (the user's pick from
  five options). Shown at the top left of the header, in the landing hero and as the favicon.
- Terminal-style type: headings h1 to h3, the sidebar nav and the header title use a system
  monospace stack with tight letter spacing; body text stays Inter.
- Name the fonts (Inter, JetBrains Mono: the theme's own defaults) in `zensical.toml` so they
  are visible and easy to swap.
- Landing page: `docs/index.md` becomes a centered, dead simple, minimal landing page with no
  sidebar and no table of contents, in one centered column (about 40rem for the text, up to
  64rem for the cards row). Top to bottom: logo, title, tagline, "Get started" (primary) and
  "Install" (secondary) buttons, a three-line terminal snippet as the one demo, and four quiet
  cards with one terse line each. No steps block. Markdown and `extra.css` only, with no
  JavaScript and no images besides the logo.
- Connector-state glyph legend: the connector guide pairs `●` ok, `◐` reauth and `○` not
  connected, and the harness page says the status line prints the words only and links there.
- New page `docs/overview.md`, "What is Factotum": the current home text (the problem, the
  answer, "Try it in 60 seconds", the tip) moves there, first in Getting started, and ends with
  a plain "Next steps" list in place of the cards and the table.
- Tests: every docs page is in the nav; the theme contract (no tabs, stylesheet wired, custom
  palettes, dark first, purple hues); the landing page hides the sidebar and links both
  buttons; the overview page opens Getting started. Layout, type and logo are checked by the
  spec scenarios and the user's manual check.
- Add a short "Customize the docs" section to `docs/development.md`: the two files to edit and
  how to preview with `zensical serve`.

No new dependency: Zensical 0.1.8 (already pinned in `pages.yml`) provides every feature used.
No custom JavaScript, no template overrides.

## Capabilities

### New Capabilities

- `docs-site`: how the published docs site is navigated, themed and entered (landing page),
  and the contract that keeps its nav complete and its theme user-editable.

### Modified Capabilities

None.

## Impact

- Files: `zensical.toml`, `docs/stylesheets/extra.css` (new), `docs/assets/logo.svg`,
  `docs/index.md` (rewritten as the landing page), `docs/overview.md` (new),
  `docs/development.md`, `docs/guides/connectors.md` and `docs/harness.md` (glyph legend),
  `tests/test_package.py` (`DocsSiteTest`). No code changes: the status line already prints
  words only.
- URLs: the home URL stays; the old home text gets a new URL, `/overview/`. No doc links to
  `index.md` today, so no other page changes.
- Pages deploys on push to `main` only, so the new look goes live at the next `beta` to `main`
  promotion.
- Releases nothing: `test(docs)` and `docs(site)` / `docs(development)` commits.
- Touches `docs/development.md`, also edited by PR #22 (merged as c619a7e); branch from `beta`
  at or after that commit.
