# docs-site Specification

## Purpose

How the published Factotum docs site is entered, navigated and themed: a centered, minimal
landing page, a left sidebar of collapsible groups, a nav that lists every page, and a deep
purple space theme with terminal-style headings that the user restyles from one stylesheet.

## Requirements

### Requirement: Sidebar navigation without header tabs

The docs site SHALL present its navigation in the left sidebar only, as top-level groups that
collapse and expand. The header SHALL NOT show navigation tabs. The group that holds the page
being read SHALL be open when that page loads; the other groups SHALL start collapsed.

#### Scenario: No header tabs

- **WHEN** the site is built from `zensical.toml`
- **THEN** the theme features list contains neither `navigation.tabs` nor `navigation.sections`

#### Scenario: Current group opens, others collapse

- **WHEN** a reader opens a page inside the Concepts group in the built site
- **THEN** the sidebar shows the Concepts group expanded and every other group collapsed, each with a control to expand it

### Requirement: Every docs page is in the nav

Every Markdown page under `docs/` SHALL appear in the `zensical.toml` nav, and every nav entry
SHALL point at an existing page.

#### Scenario: A page missing from the nav fails the check

- **WHEN** a Markdown file exists under `docs/` that no nav entry lists
- **THEN** the docs site test fails and names that file

#### Scenario: A nav entry without a file fails the check

- **WHEN** a nav entry names a page that does not exist under `docs/`
- **THEN** the docs site test fails and names that entry

### Requirement: Grouped nav tree

The nav SHALL have exactly these top-level entries, in this order: Home, Getting started,
Concepts, Guides, Reference, Security and help, Project.

#### Scenario: Top-level entries

- **WHEN** the top-level nav entries are read from `zensical.toml`
- **THEN** their titles are, in order, Home, Getting started, Concepts, Guides, Reference, Security and help, Project

#### Scenario: Home is the landing page

- **WHEN** the nav in `zensical.toml` is read
- **THEN** the Home entry points at `index.md`

### Requirement: Theme restyled from one stylesheet

The site SHALL load `docs/stylesheets/extra.css`, and that file SHALL define the editable
theme variables: primary color, accent color, corner radius and page width, with separate
primary and accent values for the dark scheme. Both palettes SHALL use the custom primary and
accent so those variables take effect.

#### Scenario: Stylesheet is wired in and present

- **WHEN** `zensical.toml` is read
- **THEN** `extra_css` lists `stylesheets/extra.css`, the file `docs/stylesheets/extra.css` exists, and every palette entry sets `primary` and `accent` to `custom`

#### Scenario: Editing a variable restyles the site

- **WHEN** the primary color variable in `docs/stylesheets/extra.css` is changed and the site is rebuilt
- **THEN** the header and links in the built site use the new color

### Requirement: Dark by default with a light toggle

The site SHALL start in the dark scheme on a first visit, whatever the reader's system
preference, and SHALL offer a toggle to the light scheme.

#### Scenario: Dark palette comes first

- **WHEN** `zensical.toml` is read
- **THEN** it has two palette entries, the first with scheme `slate` and the second with scheme `default`, neither sets `media`, and each has a toggle

#### Scenario: First visit opens dark

- **WHEN** the built site is opened in a browser with no stored scheme choice and a light system preference
- **THEN** the page renders in the dark scheme

### Requirement: Deep purple space theme

The site's colors SHALL be deep purple on near-black in the dark scheme, with no pink or
magenta: the primary and accent color variables in `docs/stylesheets/extra.css` SHALL each have
an HSL hue between 250 and 285 degrees, in both schemes. The dark header and page SHALL show a
faint starfield drawn with CSS only.

#### Scenario: Color variables are purple, not pink

- **WHEN** every `--fct-primary` and `--fct-accent` value in `docs/stylesheets/extra.css` is converted to HSL
- **THEN** each hue is between 250 and 285 degrees

#### Scenario: Starfield without images or scripts

- **WHEN** `docs/stylesheets/extra.css` is read
- **THEN** the dark scheme's header and body backgrounds use `radial-gradient` dots, and the file references no image URL and the site loads no extra JavaScript

### Requirement: Constellation logo

The site SHALL use `docs/assets/logo.svg` as both the header logo (top left) and the favicon.
The logo SHALL be a constellation: one bright central star linked by thin straight lines to
five smaller stars, in deep purple to light violet, with no pink or magenta.

#### Scenario: Logo and favicon point at the constellation

- **WHEN** `zensical.toml` is read
- **THEN** `theme.logo` and `theme.favicon` are both `assets/logo.svg`, and that file exists and is an SVG

#### Scenario: Logo draws a central star linked to five stars

- **WHEN** `docs/assets/logo.svg` is read
- **THEN** it has five small star circles of equal radius, a larger central star, and five line segments that each run from the centre of the central star to the centre of one small star

#### Scenario: Logo colors are purple, not pink

- **WHEN** every hex color in `docs/assets/logo.svg` is converted to HSL
- **THEN** each hue is between 250 and 285 degrees

### Requirement: Landing page front door

`docs/index.md` SHALL be a landing page with no left sidebar and no table of contents, opening
with a hero (the logo, the title and the tagline "One command starts your AI lead agent, set
up for the client you are working for.") and two buttons in the theme's button classes:
"Get started" (primary) to `getting-started.md` and "Install" (secondary) to `install.md`.

#### Scenario: Landing page hides the sidebar and the TOC

- **WHEN** the front matter of `docs/index.md` is read
- **THEN** its `hide` list contains `navigation` and `toc`

#### Scenario: Both buttons are present and link correctly

- **WHEN** `docs/index.md` is read
- **THEN** it has a link to `getting-started.md` with classes `.md-button` and `.md-button--primary`, and a link to `install.md` with class `.md-button` and without `.md-button--primary`

#### Scenario: Hero shows the logo and the tagline

- **WHEN** `docs/index.md` is read
- **THEN** before the first button it shows the image `assets/logo.svg`, the heading "Factotum" and the exact tagline

### Requirement: Minimal landing page content

Below the hero, `docs/index.md` SHALL show only a three-line terminal snippet as its one demo,
then a row of four quiet feature cards, each an icon, a bold title, one terse line of text and
one link. It SHALL have no "How it works" steps block and no other section. It SHALL use
Markdown and `docs/stylesheets/extra.css` only: no JavaScript, no image but the logo.

#### Scenario: Snippet then four cards, nothing else

- **WHEN** `docs/index.md` is read
- **THEN** after the hero it contains exactly one `sh` code block of three lines, the last running `fct`, followed by exactly one `grid cards` block of four items, and no other heading, ordered list or code block

#### Scenario: No steps block

- **WHEN** `docs/index.md` is read
- **THEN** it has no "How it works" heading and no ordered list

#### Scenario: Each card is terse

- **WHEN** the four card items in `docs/index.md` are read
- **THEN** each has one icon, one bold title, one line of text and one link, and no card text runs past one sentence

#### Scenario: No scripts or extra images

- **WHEN** `docs/index.md` is read
- **THEN** it has no `<script>` tag and its only image is `assets/logo.svg`

#### Scenario: Feature cards are even on a wide screen

- **WHEN** the built landing page is opened at a width of at least 1280px
- **THEN** the four feature cards sit in one row with equal widths and equal heights

#### Scenario: Landing page works on a phone

- **WHEN** the built landing page is opened at a width of 390px
- **THEN** the cards stack in one column, both buttons are visible and tappable, nothing scrolls sideways, and the header still leads to the rest of the docs

### Requirement: Centered single-column landing layout

The landing page SHALL be one centered column: the hero text no wider than about 40rem, the
cards row no wider than about 64rem, the snippet a narrow block centered with its code
left-aligned. The centering rules SHALL apply to the landing page only.

#### Scenario: Width caps are set in the stylesheet

- **WHEN** `docs/stylesheets/extra.css` is read
- **THEN** `.fct-hero` has `max-width: 40rem` with auto side margins, and the content block that holds `.fct-hero` has `max-width: 64rem`, auto side margins and centered text

#### Scenario: Landing content is centered on a wide screen

- **WHEN** the built landing page is opened at a width of at least 1280px
- **THEN** the logo, title, tagline, buttons, snippet block and cards row are each horizontally centered in the window, and the code inside the snippet is left-aligned

#### Scenario: Other pages are not centered

- **WHEN** a built docs page other than the landing page is opened, for example `install/`
- **THEN** its body text is left-aligned at the normal page width

### Requirement: Terminal-style type

Headings h1 to h3, the sidebar nav and the header title SHALL use a system monospace font
stack with slightly tight letter spacing. Body text SHALL stay in the sans-serif text font.

#### Scenario: Headings, nav and header title are monospace

- **WHEN** `docs/stylesheets/extra.css` is read
- **THEN** one rule sets `.md-typeset h1`, `.md-typeset h2`, `.md-typeset h3`, the nav title and links and `.md-header__title` to a `font-family` stack that ends in `monospace`, with a negative `letter-spacing`

#### Scenario: Body text stays sans

- **WHEN** `zensical.toml` and `docs/stylesheets/extra.css` are read
- **THEN** `theme.font.text` is `Inter` and no rule in `extra.css` sets a monospace `font-family` on `body`, `.md-typeset` or `.md-typeset p`

#### Scenario: Long monospace headings wrap on a phone

- **WHEN** a built docs page with a long h1 is opened at a width of 390px
- **THEN** the heading wraps inside the page and nothing scrolls sideways

### Requirement: Connector-state glyph legend

The connector guide SHALL show a legend pairing `●` with `ok`, `◐` with `reauth` and `○` with
`not connected`, and SHALL say the status line prints the words only. The harness page SHALL
say the same and link to the connector guide.

#### Scenario: Connector guide holds the legend

- **WHEN** `docs/guides/connectors.md` is read
- **THEN** its state table pairs `●` with `ok`, `◐` with `reauth` and `○` with `not connected`, and the page says the glyphs are only a legend and the status line prints the words alone

#### Scenario: Harness page points at the legend

- **WHEN** `docs/harness.md` is read
- **THEN** it says the status line prints the words only, names the three glyphs as a legend, and links to `guides/connectors.md`

#### Scenario: Status line prints no glyphs

- **WHEN** the status line renders connector states `connected`, `needs-auth` and `failed`
- **THEN** its output shows `ok`, `reauth` and `not connected` and contains none of `●`, `◐`, `○`

### Requirement: What is Factotum page

`docs/overview.md` SHALL hold the former home text under the title "What is Factotum": the
problem, the answer, "Try it in 60 seconds" and the "What you need" tip. It SHALL be the first
page of the Getting started group and SHALL end with a plain "Next steps" list of links, with no
card grid.

#### Scenario: Overview opens Getting started

- **WHEN** the nav in `zensical.toml` is read
- **THEN** the first entry of the Getting started group is `overview.md`

#### Scenario: Overview holds the former home text

- **WHEN** `docs/overview.md` is read
- **THEN** its first heading is "What is Factotum" and it has "The problem", "The answer" and "Try it in 60 seconds" sections

#### Scenario: Overview ends with Next steps, not cards

- **WHEN** `docs/overview.md` is read
- **THEN** its last heading is "Next steps", followed by a list of links, and the file contains no `grid cards` block

### Requirement: Strict build stays green

The docs site SHALL build with `zensical build --clean --strict` at the version pinned in the
Pages workflow, using no plugin, package or script beyond that pin.

#### Scenario: Strict build passes

- **WHEN** `zensical build --clean --strict` runs with the pinned Zensical from the repository root
- **THEN** it exits 0 and reports no issues

#### Scenario: Links on the new pages are valid

- **WHEN** the strict build runs with `invalid_links` and `invalid_link_anchors` validation on
- **THEN** it reports no broken link or anchor in `docs/index.md` or `docs/overview.md`

### Requirement: Customizing is documented

`docs/development.md` SHALL have a "Customize the docs" section that names
`docs/stylesheets/extra.css` and `zensical.toml` as the two files to edit and gives the command
to preview the site locally.

#### Scenario: Section names the files and the preview command

- **WHEN** `docs/development.md` is read
- **THEN** it has a "Customize the docs" heading whose section mentions `docs/stylesheets/extra.css`, `zensical.toml` and `zensical serve`
