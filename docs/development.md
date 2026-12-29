# Development

Commands and layout for working on Factotum itself. Branches, commit messages and
the pull request checklist are in [Contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md); release
history is on the repository's Releases page on GitHub.

## Developer commands

Run these from the checkout:

```sh
python3 -m unittest discover -s tests      # run the test suite
python3 scripts/package.py --check         # validate release metadata
./install.sh --check                       # verify local prerequisites
bash uninstall.sh                          # remove the launcher link
```

The launcher can also be run directly:

```sh
bin/factotum <client>
```

Tests must not touch your real `~/.factotum` or `~/.claude`: point `HOME` at a
temporary folder, as the existing tests do. Keep tests lean: one per
behavior, not per branch or wording; merge near-duplicates among your own
new tests, and assert docs text only when it is a contract (a command, flag
or setting key).

### Customize the docs

The docs site is built by Zensical from `zensical.toml` and the pages in `docs/`.
Two files control how it looks:

- `docs/stylesheets/extra.css` sets the colors, corner radius and page width. Under
  `:root`, `--fct-primary` colors the header and links, `--fct-accent` colors hover and
  highlights, `--fct-bg` is the dark page background, `--fct-radius` rounds code blocks,
  notes and tables, and `--fct-width` sets the page width. The
  `[data-md-color-scheme="slate"]` block holds the dark values: `--fct-primary`,
  `--fct-accent` and `--md-hue` (the tint of the dark background). Radius and width have
  no dark override. The default look is a purple and black space theme.
- `zensical.toml` sets the rest. `nav` lists the sidebar groups and the page order.
  Under `[project.theme]`, `logo` and `favicon` point at `assets/logo.svg`, and
  `font.text` and `font.code` name the fonts. The two `[[project.theme.palette]]`
  entries are the dark scheme (the default, listed first) and the light scheme; the
  toggle switches between them.

To try a color quickly, change one `--fct-primary` value in `:root` (for example `#b91c1c`),
save, and reload the preview page. Keep `primary = "custom"` and `accent = "custom"` on both
palette entries: the `--fct-*` values apply only where those are `custom`, so naming a palette
such as `"teal"` stops them from taking effect.

To preview the site locally, run these from the checkout root yourself. Keep the virtual
environment outside the checkout so it never lands in the repository:

```sh
python3 -m venv ~/.venvs/zensical
~/.venvs/zensical/bin/pip install "zensical==0.1.8"
~/.venvs/zensical/bin/zensical serve -o    # opens http://localhost:8000
```

The version is the one pinned in `.github/workflows/pages.yml`. The Pages workflow runs
`zensical build --clean --strict` on push to `main`. That build does not catch a nav entry
without a file, or a page missing from the nav; the unit tests do.

## How it is organized

| Path | Purpose |
| --- | --- |
| `factotum.py` | Core: settings, launch, client commands, the deny hook |
| `bin/factotum` | The launcher; `fct` is a link to it |
| `lead.md` | The built-in lead role |
| `sub_agents/` | `RULES.md` and one markdown file per role |
| `personalities/`, `styles/` | Built-in personalities and technical style |
| `hooks/`, `skills/`, `.claude-plugin/` | Plugin metadata, the hook entry and the skill |
| `factotum.rb` | The Homebrew formula seed (the tap holds the live copy) |
| `scripts/` | Release and packaging scripts |
| `.github/workflows/` | CI and release workflows |
| `openspec/` | Factotum's own living specs and OpenSpec changes |
| `docs/` | These guides |
| `tests/` | Python test suite |
| `DESIGN.md` | Architecture overview |
| `CONTRIBUTING.md` | Branches, commits and the pull request checklist |

## Where to start

- A new setting: `KEYS` and `resolve()` in `factotum.py`, and
  [Settings](reference/settings.md).
- A new harness: the `HARNESSES` table; see [Harnesses](harness.md).
- A new role: add `sub_agents/<role>.md`, and a default model in
  `DEFAULT_MODELS`.
- How releases ship: [Releases](release.md).
