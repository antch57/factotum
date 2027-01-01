## MODIFIED Requirements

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
