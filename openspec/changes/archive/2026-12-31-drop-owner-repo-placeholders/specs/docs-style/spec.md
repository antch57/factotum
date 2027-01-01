## MODIFIED Requirements

### Requirement: The docs set

The lowercase rule SHALL apply to the docs set only: `README.md`, `CONTRIBUTING.md`, every
Markdown file under `docs/`, and the reader-facing text values in `zensical.toml`. Those values
are the site name, site description, site author, copyright, nav titles, palette toggle labels
and social link names. Every other file SHALL be left byte for byte as it is.

#### Scenario: A file outside the set is untouched

- **WHEN** the docs rewrite runs on the repository
- **THEN** `AGENTS.md`, `CHANGELOG.md`, `lead.md`, every file under `personalities/` and `.claude-plugin/plugin.json` are byte for byte unchanged

#### Scenario: Only text values change in the site config

- **WHEN** the docs rewrite runs on a `zensical.toml` holding `site_name = "Factotum"`, a nav entry `{ "Getting started" = [...] }` and `repo_url = "https://github.com/antch57/Factotum"`
- **THEN** the file holds `site_name = "factotum"` and `{ "getting started" = [...] }`, and the `repo_url` line, every key and every other line are unchanged

### Requirement: Code and markup are never changed

The rewrite SHALL leave these exactly as written: fenced code blocks, inline code spans, link
and image targets, bare URLs and autolinks, HTML tags with their attributes, attribute lists in
braces, emoji shortcodes, front matter, admonition type markers, and words that contain `/` or
`~` or end in a file extension.

#### Scenario: Code stays

- **WHEN** a docs page holds a fenced block with `Factotum 0.3.0`, and a prose line "Run" followed by the inline code `factotum --version`
- **THEN** after the rewrite the fenced block is unchanged, "Run" reads "run", and the inline code is unchanged

#### Scenario: Targets, HTML and attributes stay

- **WHEN** a docs page holds `[Docs](https://github.com/antch57/Factotum/Docs)`, `<div class="grid cards" markdown>` and `:material-folder:{ .lg .middle } **A Client**`
- **THEN** after the rewrite they read `[docs](https://github.com/antch57/Factotum/Docs)`, `<div class="grid cards" markdown>` and `:material-folder:{ .lg .middle } **a client**`

#### Scenario: Front matter and paths stay

- **WHEN** a docs page starts with front matter `hide: [navigation, toc]` and holds the prose word `Aliases/fct`
- **THEN** after the rewrite the front matter and `Aliases/fct` are unchanged
