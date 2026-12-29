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
