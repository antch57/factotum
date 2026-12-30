# Design: docs-site-theme

## Context

See proposal.md for the why. Today (`origin/beta` c619a7e) `zensical.toml` enables
`navigation.tabs` and `navigation.sections`, has ten top-level nav entries, two palettes with
no colors set (so the theme default indigo), no `extra_css`, and `docs/assets/logo.svg` as
logo and favicon. Pages runs `pip install "zensical==0.1.8"` then
`zensical build --clean --strict`, on push to `main` only.

What was verified against the installed Zensical 0.1.8 / zensical-ui 0.0.47 package (not from
memory), and by building a prototype of this design on an exported `origin/beta` tree:

- Feature flags the templates read include `navigation.tabs`, `navigation.sections`,
  `navigation.expand`, `navigation.prune`, `navigation.indexes`, `navigation.path`,
  `navigation.top`, `navigation.footer`, `navigation.instant(.progress)`, `toc.follow`,
  `toc.integrate`, `search.highlight`, `search.share`, `content.code.copy`.
- `partials/nav-item.html`: with `navigation.sections` and no tabs, level-1 groups render as
  fixed, non-clickable section headers (not collapsible). Without it they render as toggles,
  `checked` only when the group holds the current page. Prototype confirmed: on
  `concepts/clients/` only the Concepts group is open.
- `base.html` sets `data-md-color-primary` / `-accent` from the first palette entry, loads
  `extra_css` after the palette stylesheet, and loads `theme.font.text` / `.code` from Google
  Fonts (it already does so today with the variant defaults Inter / JetBrains Mono).
- The palette stylesheet defines colors only for named palettes (`indigo`, `teal`, ...);
  `custom` matches none, so variables set in `extra.css` win.
- Theme variables exist: `--md-primary-fg-color(--light|--dark)`, `--md-accent-fg-color`,
  `--md-typeset-a-color`, `--md-hue` (dark background tint); `.md-grid` caps width at
  `61rem`; code blocks and admonitions use `border-radius: .4rem`.
- `zensical build --strict` stays green with the prototype ("No issues found"). It also stays
  green with a nav entry pointing at a missing file and with a page missing from the nav, so
  the strict build is not a nav check; the unit tests are.
- `zensical serve` exists (`-o` opens the browser, `-a` sets the address, default
  `localhost:8000`).
- Per-page front matter `hide:` is honored: `base.html` adds `hidden` to the primary sidebar
  when `navigation` is listed and to the TOC sidebar when `toc` is listed (also `path`,
  `footer`, `tags`, `feedback`). The modern stylesheet defines `.md-button`,
  `.md-button--primary` and `.md-typeset .grid.cards` (CSS grid,
  `repeat(auto-fit, minmax(min(100%, 16rem), 1fr))`, so seven cards wrap into uneven rows).
- The build state after commit 8c53f4b on `docs/site-theme`: the purple space theme and the new
  logo are in, the slate palette is listed first with no `media` (dark default), and
  `DocsSiteTest` has 3 tests. No page under `docs/` links to `index.md`.
- What shipped after that, on the same branch: d612c17 (deeper purple), 324f09d (landing and
  overview tests; `DocsSiteTest` has 5), 00189c0 (landing page and overview), e61f1bb (the
  user asked for a centered, dead simple, minimal landing page: steps block dropped, cards
  trimmed, terminal-style type, glyph legend), 5c5560b (the user picked the constellation logo
  from five options), then `docs(site): tidy the stylesheet and the glyph legend`. This design
  is revised to match that state.

## Goals / Non-Goals

**Goals:** left sidebar with collapsible groups; a tidy seven-group nav; a deep purple and
near-black space look restyled from one small CSS file; a constellation logo; terminal-style
headings; a centered, minimal landing page as the front door, with the old home text kept on its own page; strict build and links stay green.

**Non-Goals:** moving or renaming existing doc pages; rewriting other pages' content; custom
JavaScript, template overrides (`custom_dir`) or images besides the logo; a CI job that builds
the docs on PRs; deploying from `beta`.

## Decisions

1. **Collapsible groups: drop `navigation.tabs` and `navigation.sections`, do not add
   `navigation.expand` or `navigation.prune`.** That is the only combination where groups are
   collapsible and the current group opens itself. `expand` would open every group (the
   clutter again, in the sidebar); `prune` hides inactive groups' children, which suits huge
   sites, not 23 pages. `navigation.sections` alone gives tidy fixed headers but no collapse,
   which the user asked for.
2. **Keep the right-hand TOC (`toc.follow`), not `toc.integrate`.** The left sidebar is the
   nav; folding the page TOC into it makes it long. The theme already folds the TOC into the
   drawer on narrow screens.
3. **Features kept or added:** keep `navigation.instant`, `navigation.tracking`,
   `navigation.path` (breadcrumbs, useful once tabs are gone), `navigation.top`,
   `navigation.footer`, `toc.follow`, `search.highlight`, `content.code.copy`,
   `content.code.annotate`, `content.tabs.link`, `content.action.edit`; add
   `navigation.instant.progress` (thin load bar). Nothing else.
4. **Nav tree** (paths unchanged; order within groups is reading order):

   | Group | Pages |
   | --- | --- |
   | Home | `index.md` |
   | Getting started | `overview.md`, `getting-started.md`, `install.md` |
   | Concepts | `concepts/clients.md`, `concepts/lead-and-roles.md`, `concepts/workflow.md`, `concepts/notes-and-threads.md`, `concepts/blocked-owners.md`, `concepts/outward-guard.md` |
   | Guides | `switching.md`, `guides/connectors.md`, `guides/roles-and-models.md`, `guides/personality.md`, `guides/blocked-owners.md`, `guides/plugin.md`, `harness.md` |
   | Reference | `reference/commands.md`, `reference/settings.md`, `reference/files.md` |
   | Security and help | `security.md`, `faq.md` |
   | Project | `development.md`, `release.md` |

   Alternative: move `switching.md` and `harness.md` into `guides/`. Rejected here: it changes
   URLs and every link to them for no reader gain. `overview.md` is new (Decision 11), not a
   move.
5. **Theme = palette `custom` + one CSS file.** `extra.css` declares `--fct-*` variables
   (primary, accent, radius, width; dark overrides plus `--md-hue`) at the top, then maps them
   onto the theme's `--md-*` variables under `[data-md-color-primary="custom"]` /
   `[data-md-color-accent="custom"]`, and applies radius to code blocks, admonitions, details
   and plain tables and width to `.md-grid`. About 30 lines. Alternative: named palettes only
   (`primary = "teal"`): no CSS, but just 21 fixed colors and no radius or width control.
6. **Default look: deep purple and near-black space theme (user's choice, replaces the first
   indigo/teal draft).** Primary and accent are deep purples (today `#5b21b6` / `#7c3aed` in
   light, `#6d28d9` / `#8b5cf6` in dark), the dark background is near-black with a purple tint
   (`--fct-bg` `#0a0612`, `--md-hue: 265`), links in dark are a light lavender for contrast. No
   pink or magenta: every `--fct-primary` / `--fct-accent` value keeps an HSL hue between 250
   and 285 degrees (pink starts around 300). A faint starfield (four `radial-gradient` dots) on
   the dark header and page, pure CSS. Radius `0.5rem`, page width `72rem`, Inter and JetBrains
   Mono. Code highlighting and admonition colors stay the theme's own. Exact values are tuned
   in the stylesheet; the hue rule is what the test pins.
7. **Dark by default (user's choice, replaces "follow the system").** The slate palette is
   listed first and neither entry has `media`, so the first visit is dark; the toggle switches
   to light and the theme remembers the choice.
8. **Tests:** extend the existing `DocsSiteTest` in `tests/test_package.py` (which already has
   `nav_pages()` and `test_every_nav_entry_exists`) with `test_every_page_is_in_the_nav` and
   `test_theme_uses_sidebar_and_the_custom_stylesheet` (done). For the landing work add two
   tests, `test_home_is_a_landing_page` and `test_overview_opens_getting_started`, and add the
   dark-first and hue assertions to the existing theme test. `test_every_page_is_in_the_nav`
   then covers `overview.md` with no change. One test per behavior.
9. **Commits:** `test(docs): ...` for the failing tests, `docs(site): ...` for the config and
   stylesheet, `docs(development): ...` for the customize section. Recommend `docs(site)` over
   `feat(docs)`: `feat` would cut a minor release for a site restyle, while `docs` and `test`
   release nothing.

10. **Logo: the constellation (user's pick from five options; replaces the first draft's
    gradient planet with a tilted ring).** `docs/assets/logo.svg`, a 64x64 SVG on a rounded
    near-black purple tile: a bright near-white central star with a soft `#7c3aed` glow,
    linked by five thin straight `#a78bfa` lines to five small `#a78bfa` stars spaced around
    it. Deep purple to light violet, no pink: every color keeps an HSL hue between 250 and 285,
    the same rule as the theme. It is both `theme.logo` (top left of the header) and
    `theme.favicon`, and the hero image on the landing page. No raster copies. Read as "a
    lead and the roles it delegates to".
11. **Landing page and overview split.** `docs/index.md` becomes the landing page;
    its current text moves word for word to a new `docs/overview.md` under
    `# What is Factotum`. That page goes first in Getting started, so the landing page's
    footer "Next" link leads to it. The nav keeps `{ "Home" = "index.md" }`. The overview's
    "What you get" cards and "Where to go next" table become one plain `## Next steps` list
    (the same targets: Getting started, Concepts, Switching clients, Guides, Reference, FAQ).
    Alternative: keep the text on the home page under the hero. Rejected: the user asked for
    a front door, not a longer page.
12. **Landing page layout: centered, dead simple, minimal (user's call; replaces the first
    draft's hero + cards + "How it works" + snippet).** Front matter `hide: [navigation, toc]`;
    Markdown with `md_in_html` blocks, classes styled in `extra.css` under an `fct-` prefix or
    scoped with `.md-content__inner:has(.fct-hero)`, so no other page changes. Top to bottom:
    - Hero (`<div class="fct-hero" markdown>`): the logo image (`assets/logo.svg`, class
      `fct-logo`), `# Factotum`, the tagline "One command starts your AI lead agent, set up
      for the client you are working for.", and two buttons:
      `[Get started](getting-started.md){ .md-button .md-button--primary }` and
      `[Install](install.md){ .md-button }`.
    - The one demo: the three-line `sh` block (`brew install`, `factotum client --new acme`,
      `fct acme`), with the theme's copy button.
    - Four quiet cards (`<div class="grid cards fct-features" markdown>`), each an icon, a bold
      title, one terse line and one link: A client per folder (clients), One lead, seven roles
      (lead and roles), Nothing leaves unasked (outward guard), Plan, then build (workflow).
      Thin violet border, no shadow, smaller text. Four equal columns on wide screens, two
      below 60rem, one below 36rem; each card a full-height flex column with the link at the
      bottom, so heights match.
    - No steps block and nothing else. The other topics (notes and threads, blocked owners,
      harnesses) stay reachable from the overview's Next steps and the sidebar.
13. **Commits:** `test(docs): check the landing page and the overview page` (324f09d),
    `docs(site): add a landing page and a what-is-factotum overview` (00189c0),
    `docs(site): center the landing page and add the terminal-style type` (e61f1bb),
    `docs(site): use the constellation logo` (5c5560b),
    `docs(site): tidy the stylesheet and the glyph legend`. All release nothing.
14. **Centered single column.** The content block holding `.fct-hero` gets `max-width: 64rem`,
    auto side margins and centered text; `.fct-hero` itself caps at `40rem`; the snippet is a
    `28rem` block, centered, with its code left-aligned. The `:has()` selector keeps this to
    the landing page. Alternative: a template override for the home page. Rejected: no
    `custom_dir` (Non-Goals). Browsers without `:has()` fall back to a left-aligned page that
    still works.
15. **Terminal-style type.** h1 to h3 in `.md-typeset`, the nav title and links, and
    `.md-header__title` use `--fct-mono` (a system stack, `ui-monospace` first, then JetBrains
    Mono, ending in `monospace`) with `letter-spacing: -0.02em`; h1 to h3 also get
    `overflow-wrap: anywhere` so long monospace headings wrap on phones. Body text stays Inter.
    Alternative: monospace everywhere. Rejected: long prose in monospace is tiring to read.
16. **Connector-state glyph legend.** The connector guide's state table pairs `●` ok, `◐`
    reauth and `○` not connected, and says the glyphs are only a legend; `docs/harness.md`
    says the status line prints the words only and links to that guide. The status line
    itself is unchanged (`STATE_WORDS` in `factotum.py` prints words). Alternative: print the
    glyphs in the bar. Out of scope: this change touches docs only, no code.

## Risks / Trade-offs

- [The strict build does not catch nav mistakes] → the two unit tests cover both directions
  (entry without file, file without entry).
- [Fonts load from Google Fonts] → unchanged from today; `font = false` in the toml turns it
  off (documented in the customize section).
- [A user CSS edit breaks contrast] → the variables are few and commented; the dark block
  keeps its own values.
- [Pages only deploys from `main`] → preview locally with `zensical serve`; the live site
  changes at the next promotion.
- [PR #22 edited `docs/development.md` and `pages.yml`] → merged as c619a7e; branch from
  `beta` at or after it.
- [Theme internals (`.md-grid`, `--md-*`, `.grid.cards`) can change in a later Zensical] →
  the pin in `pages.yml` holds them; re-check the site when bumping the pin.
- [`:has()` is needed to center the landing page] → supported by current major browsers;
  without it the page is left-aligned but complete.
- [Monospace headings run wide] → `overflow-wrap: anywhere` on h1 to h3; the 390px manual check
  covers it.
- [`hide: [navigation]` might also empty the phone drawer on the landing page] → the theme
  sets `hidden` on the primary sidebar, which the drawer reuses; the 390px manual check opens
  the menu on the landing page. If it is empty, the header logo and title still lead home and
  the buttons lead in; restore the drawer with a media-scoped rule only if the check fails.
- [Old links or bookmarks to the home text] → the home URL still works and links straight
  to "What is Factotum".
- [Dark-only first visit is harder for readers who prefer light] → the toggle is one click
  and is remembered.

## Migration Plan

Config and CSS only. Rollback: revert the `docs(site)` commit.

## Open Questions

None that change the specs. Exact color values can be tuned in review within the hue rule:
that is what the stylesheet is for.
