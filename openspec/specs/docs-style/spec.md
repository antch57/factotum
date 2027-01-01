# docs-style Specification

## Purpose

Keeps the project's documentation (README, contributing guide, docs pages and docs site labels)
in lowercase prose, with acronyms and code left exactly as written, and keeps it that way.

## Requirements

### Requirement: The docs set

The lowercase rule SHALL apply to the docs set only: `README.md`, `CONTRIBUTING.md`, every
Markdown file under `docs/`, and the reader-facing text values in `zensical.toml`. Those values
are the site name, site description, site author, copyright, nav titles, palette toggle labels
and social link names. Every other file SHALL be left byte for byte as it is.

#### Scenario: A file outside the set is untouched

- **WHEN** the docs rewrite runs on the repository
- **THEN** `AGENTS.md`, `CHANGELOG.md`, `lead.md`, `flow.md`, every file under `personalities/` and `look/.claude-plugin/plugin.json` are byte for byte unchanged

#### Scenario: Only text values change in the site config

- **WHEN** the docs rewrite runs on a `zensical.toml` holding `site_name = "Factotum"`, a nav entry `{ "Getting started" = [...] }` and `repo_url = "https://github.com/antch57/Factotum"`
- **THEN** the file holds `site_name = "factotum"` and `{ "getting started" = [...] }`, and the `repo_url` line, every key and every other line are unchanged

### Requirement: Prose is lowercase

In the docs set, every prose word SHALL be lowercase. Prose means headings, sentences, list
items, table cells, link text, image alt text, admonition titles, content tab titles and
emphasis. Product and brand names and the pronoun "I" count as prose.

#### Scenario: Heading and sentence

- **WHEN** a docs page holds `## Quick start` and the line `Factotum runs on macOS.`
- **THEN** after the rewrite they read `## quick start` and `factotum runs on macos.`

#### Scenario: Link text and alt text

- **WHEN** a docs page holds `[Install and update](install.md)` and `![Factotum logo](assets/logo.svg)`
- **THEN** after the rewrite they read `[install and update](install.md)` and `![factotum logo](assets/logo.svg)`

#### Scenario: Admonition and tab titles

- **WHEN** a docs page holds `!!! note "Claude Code"` and `=== "From a checkout"`
- **THEN** after the rewrite they read `!!! note "claude code"` and `=== "from a checkout"`

### Requirement: Acronyms keep their capitals

A word with two or more capital letters and no lowercase letter, except one trailing plural
`s`, SHALL stay as written. Such a word may also hold digits, `_`, `.`, `+` or `-`. A word with
mixed case (two or more capitals plus lowercase letters, not a plural) SHALL be lowercased.

#### Scenario: Acronyms and constants stay

- **WHEN** a docs page holds the words `CLI`, `PRs`, `SHA-256`, `RELEASE_TOKEN` and `MAJOR.MINOR.PATCH` in prose
- **THEN** after the rewrite each of them is unchanged

#### Scenario: Mixed-case names are lowercased

- **WHEN** a docs page holds the words `GitHub`, `OpenSpec` and `I` in prose
- **THEN** after the rewrite they read `github`, `openspec` and `i`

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

### Requirement: The rewrite is stable

A second run of the rewrite SHALL change nothing. Heading anchors SHALL keep the same ids, so
links into pages keep working.

#### Scenario: Second run is a no-op

- **WHEN** the rewrite runs twice on the same docs set
- **THEN** the second run reports no changed files and leaves every file byte for byte as the first run left it

#### Scenario: The strict site build stays clean

- **WHEN** `zensical build --clean --strict` runs after the rewrite
- **THEN** it reports "No issues found"

### Requirement: Check mode

The script SHALL have a check mode that writes nothing. It SHALL list each docs file the rewrite
would change, and exit non-zero when there is at least one and zero when there are none.

#### Scenario: Capitalized prose is reported

- **WHEN** the check runs on a docs set where one page holds `## Quick Start`
- **THEN** it prints that page's path, exits non-zero, and the page is unchanged

#### Scenario: Clean docs pass

- **WHEN** the check runs on a docs set that is already lowercase
- **THEN** it prints nothing and exits zero

### Requirement: The test suite guards the rule

The test suite SHALL fail when any file in the repository's docs set has prose the rewrite would
change. The failure message SHALL name the file.

#### Scenario: A capitalized docs page fails the suite

- **WHEN** a commit adds `## New Section` to a page under `docs/`
- **THEN** `python3 -m unittest discover -s tests` fails, naming that page

### Requirement: The rule is written down

`CONTRIBUTING.md` and `AGENTS.md` SHALL state the rule: docs and README prose is lowercase except
acronyms and code. Each SHALL name `python3 scripts/lowercase_docs.py` and its `--check` mode.

#### Scenario: Contributors can find the rule

- **WHEN** a reader opens `CONTRIBUTING.md` or `AGENTS.md`
- **THEN** each names `scripts/lowercase_docs.py` and `--check` and says acronyms and code keep their case
