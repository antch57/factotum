# development

commands and layout for working on factotum itself. branches, commit messages and
the pull request checklist are in [contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md); release
history is on the repository's releases page on github.

## developer commands

run these from the checkout:

```sh
python3 -m unittest discover -s tests      # run the test suite
python3 scripts/package.py --check         # validate release metadata
python3 scripts/lowercase_docs.py --check  # check the docs prose is lowercase
./install.sh --check                       # verify local prerequisites
bash uninstall.sh                          # remove the launcher link
```

docs and readme prose is lowercase, except acronyms and code. after you edit prose, run
`python3 scripts/lowercase_docs.py` to fix it, and `--check` before you commit. the rule
and what it skips are in `CONTRIBUTING.md`.

the launcher can also be run directly:

```sh
bin/factotum <client>
```

tests must not touch your real `~/.factotum` or `~/.claude`: point `HOME` at a
temporary folder, as the existing tests do. keep tests lean: one per
behavior, not per branch or wording; merge near-duplicates among your own
new tests, and assert docs text only when it is a contract (a command, flag
or setting key).

### customize the docs

the docs site is built by zensical from `zensical.toml` and the pages in `docs/`.
two files control how it looks:

- `docs/stylesheets/extra.css` sets the colors, corner radius and page width. under
  `:root`, `--fct-primary` colors the header and links, `--fct-accent` colors hover and
  highlights, `--fct-bg` is the dark page background, `--fct-radius` rounds code blocks,
  notes and tables, and `--fct-width` sets the page width. the
  `[data-md-color-scheme="slate"]` block holds the dark values: `--fct-primary`,
  `--fct-accent` and `--md-hue` (the tint of the dark background). radius and width have
  no dark override. the default look is a purple and black space theme.
- `zensical.toml` sets the rest. `nav` lists the sidebar groups and the page order.
  under `[project.theme]`, `logo` and `favicon` point at `assets/logo.svg`, and
  `font.text` and `font.code` name the fonts. the two `[[project.theme.palette]]`
  entries are the dark scheme (the default, listed first) and the light scheme; the
  toggle switches between them.

to try a color quickly, change one `--fct-primary` value in `:root` (for example `#b91c1c`),
save, and reload the preview page. keep `primary = "custom"` and `accent = "custom"` on both
palette entries: the `--fct-*` values apply only where those are `custom`, so naming a palette
such as `"teal"` stops them from taking effect.

to preview the site locally, run these from the checkout root yourself. keep the virtual
environment outside the checkout so it never lands in the repository:

```sh
python3 -m venv ~/.venvs/zensical
~/.venvs/zensical/bin/pip install "zensical==0.1.8"
~/.venvs/zensical/bin/zensical serve -o    # opens http://localhost:8000
```

the version is the one pinned in `.github/workflows/pages.yml`. the pages workflow runs
`zensical build --clean --strict` on push to `main`. that build does not catch a nav entry
without a file, or a page missing from the nav; the unit tests do.

## how it is organized

| path | purpose |
| --- | --- |
| `factotum.py` | core: settings, launch, client commands, the deny hook |
| `bin/factotum` | the launcher; `fct` is a link to it |
| `lead.md` | the built-in lead role |
| `sub_agents/` | `RULES.md` and one markdown file per role |
| `personalities/`, `styles/` | built-in personalities and technical style |
| `hooks/`, `skills/`, `.claude-plugin/` | plugin metadata, the hook entry and the skill |
| `factotum.rb`, `factotum-beta.rb` | the homebrew formula seeds for stable and beta (the tap holds the live copies) |
| `scripts/` | release and packaging scripts, and `lowercase_docs.py` for the docs prose rule |
| `.github/workflows/` | CI and release workflows |
| `openspec/` | factotum's own living specs and openspec changes |
| `docs/` | these guides |
| `tests/` | python test suite |
| `DESIGN.md` | architecture overview |
| `CONTRIBUTING.md` | branches, commits and the pull request checklist |

## where to start

- a new setting: `KEYS` and `resolve()` in `factotum.py`, and
  [settings](reference/settings.md).
- a new harness: the `HARNESSES` table; see [harnesses](harness.md).
- a new role: add `sub_agents/<role>.md`, and a default model in
  `DEFAULT_MODELS`.
- how releases ship: [releases](release.md).
