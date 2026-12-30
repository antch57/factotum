# Spec Delta

## MODIFIED Requirements

### Requirement: Sidebar navigation without header tabs

The docs site SHALL present its navigation in the left sidebar only, as top-level groups that
collapse and expand. The header SHALL NOT show navigation tabs. The group that holds the page
being read SHALL be open when that page loads; the other groups SHALL start collapsed.

#### Scenario: No header tabs

- **WHEN** the site is built from `zensical.toml`
- **THEN** the theme features list contains neither `navigation.tabs` nor `navigation.sections`

#### Scenario: Current group opens, others collapse

- **WHEN** a reader opens a page inside the concepts group in the built site
- **THEN** the sidebar shows the concepts group expanded and every other group collapsed, each with a control to expand it

### Requirement: Grouped nav tree

The nav SHALL have exactly these top-level entries, in this order, in lowercase: home, getting
started, concepts, guides, reference, security and help, project.

#### Scenario: Top-level entries

- **WHEN** the top-level nav entries are read from `zensical.toml`
- **THEN** their titles are, in order, `home`, `getting started`, `concepts`, `guides`, `reference`, `security and help`, `project`

#### Scenario: Home is the landing page

- **WHEN** the nav in `zensical.toml` is read
- **THEN** the `home` entry points at `index.md`

### Requirement: Landing page front door

`docs/index.md` SHALL be a landing page with no left sidebar and no table of contents, opening
with a hero (the logo, the title `factotum` and the tagline "one command starts your AI lead
agent, set up for the client you are working for.") and two buttons in the theme's button
classes: "get started" (primary) to `getting-started.md` and "install" (secondary) to `install.md`.

#### Scenario: Landing page hides the sidebar and the TOC

- **WHEN** the front matter of `docs/index.md` is read
- **THEN** its `hide` list contains `navigation` and `toc`

#### Scenario: Both buttons are present and link correctly

- **WHEN** `docs/index.md` is read
- **THEN** it has a link to `getting-started.md` with classes `.md-button` and `.md-button--primary`, and a link to `install.md` with class `.md-button` and without `.md-button--primary`

#### Scenario: Hero shows the logo and the tagline

- **WHEN** `docs/index.md` is read
- **THEN** before the first button it shows the image `assets/logo.svg`, the heading `# factotum` and the exact tagline

### Requirement: Centered single-column landing layout

The landing page SHALL be one centered column: the content block that holds the hero no wider
than about 50rem, the hero itself no wider than about 34rem. The centering rules SHALL apply to
the landing page only.

#### Scenario: Width caps are set in the stylesheet

- **WHEN** `docs/stylesheets/extra.css` is read
- **THEN** `.fct-hero` has `max-width: 34rem` with auto side margins, and the content block that holds `.fct-hero` (selected with `:has(.fct-hero)`) has `max-width: 50rem`, auto side margins and centered text

#### Scenario: Landing content is centered on a wide screen

- **WHEN** the built landing page is opened at a width of at least 1280px
- **THEN** the logo, title, tagline, buttons and each landing section heading are horizontally centered in the window, and the code inside the install blocks is left-aligned

#### Scenario: Other pages are not centered

- **WHEN** a built docs page other than the landing page is opened, for example `install/`
- **THEN** its body text is left-aligned at the normal page width

### Requirement: What is Factotum page

`docs/overview.md` SHALL hold the former home text under the title "what is factotum": the
problem, the answer, "try it in 60 seconds" and the "what you need" tip. It SHALL be the first
page of the getting started group and SHALL end with a plain "next steps" list of links, with no
card grid.

#### Scenario: Overview opens Getting started

- **WHEN** the nav in `zensical.toml` is read
- **THEN** the first entry of the `getting started` group is `overview.md`

#### Scenario: Overview holds the former home text

- **WHEN** `docs/overview.md` is read
- **THEN** its first heading is `# what is factotum` and it has `## the problem`, `## the answer` and `## try it in 60 seconds` sections and a `!!! tip "what you need"` block

#### Scenario: Overview ends with Next steps, not cards

- **WHEN** `docs/overview.md` is read
- **THEN** its last level-2 heading is `## next steps`, followed by a list of links, and the file contains no `grid cards` block

### Requirement: Customizing is documented

`docs/development.md` SHALL have a "customize the docs" section that names
`docs/stylesheets/extra.css` and `zensical.toml` as the two files to edit and gives the command
to preview the site locally.

#### Scenario: Section names the files and the preview command

- **WHEN** `docs/development.md` is read
- **THEN** it has a `customize the docs` heading whose section mentions `docs/stylesheets/extra.css`, `zensical.toml` and `zensical serve`

## ADDED Requirements

### Requirement: Landing page sections

Below the hero, `docs/index.md` SHALL show three numbered sections in one `fct-land` block:
"01 / clients" (one card each for work, personal and side-project), "02 / plan first" (five
steps: plan, build, review, your yes, ship) and "03 / install" (stable and beta install blocks
and a row of three links). It SHALL use HTML, Markdown and `docs/stylesheets/extra.css` only.

#### Scenario: Three sections with their headings

- **WHEN** `docs/index.md` is read
- **THEN** after the hero it has exactly three `<section class="fct-sec">` blocks, tagged `01 / clients`, `02 / plan first` and `03 / install`, with the headings `one folder per client`, `the lead plans, the groups build` and `three commands`

#### Scenario: Client cards and plan steps

- **WHEN** `docs/index.md` is read
- **THEN** it has three `fct-cl` cards (classes `fct-kw`, `fct-kp`, `fct-ks`), five `fct-st` steps, and exactly one step marked `fct-y` (your yes)

#### Scenario: Install blocks and links

- **WHEN** `docs/index.md` is read
- **THEN** it has two `fct-term` blocks, one running `brew install antch57/tap/factotum` and one `brew install antch57/tap/factotum-beta`
- **AND** it has exactly three `<a href>` links: one to an existing docs page and two under `https://github.com/antch57/factotum`

#### Scenario: No scripts or extra images

- **WHEN** `docs/index.md` is read
- **THEN** it has no `<script>` tag and its only image is `assets/logo.svg`

#### Scenario: Landing page works on a phone

- **WHEN** the built landing page is opened at a width of 390px
- **THEN** the client cards, plan steps and install blocks stack in one column, both buttons are visible and tappable, nothing scrolls sideways, and the header still leads to the rest of the docs

## REMOVED Requirements

### Requirement: Minimal landing page content
**Reason**: The landing page no longer has a three-line snippet and four feature cards; it has three numbered sections.
**Migration**: See "Landing page sections".

### Requirement: Connector-state glyph legend
**Reason**: The status bar prints the words `ok`, `reauth` and `not connected` only, and the glyph legend was removed from the docs (antch57/factotum#44); `docs/harness.md` no longer exists.
**Migration**: None. The connector states are described in words in `docs/guides/connectors.md`.
