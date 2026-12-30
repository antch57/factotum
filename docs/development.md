# development

commands and layout for working on factotum itself. branches, commit messages and
the pull request checklist are in [contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md); release
history is on the repository's releases page on github.

## developer commands

run these from the checkout. a `Makefile` wraps the common ones; run `make` to list them:

| command | what it does |
| --- | --- |
| `make check` | run every ci check locally: release metadata, the tests, shell syntax, json validity and the lowercase docs check |
| `make test` | run the tests; `make test T=tests.test_core` runs one module |
| `make lowercase` | lowercase the docs prose |
| `make docs` | preview the docs site with zensical; prints the install steps if it is missing |
| `make sandbox` | open a shell in the fake-claude sandbox; `CMD=...` runs one command instead |
| `make preview` | run `fct CLIENT` (default `demo`) in the test harness, where a fake claude prints the launch arguments instead of starting claude |
| `make sandbox-reset` | rebuild the sandbox from scratch |
| `make dev-tap` | build a local homebrew tap from the working tree and install it with your real `brew` |
| `make dev-tap-clean` | remove the dev tap and the kegs it installed |

the raw commands, which `make` runs for you, are:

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
`zensical build --clean --strict` for each channel on push to `main` and `beta`. that build does not catch a nav entry
without a file, or a page missing from the nav; the unit tests do.

the site has two channels in one pages site: stable at `https://<owner>.github.io/<repo>/` (from
`main`) and beta under `/beta/` (from `beta`). the version switcher in the header and the beta
banner are not in `zensical.toml`. `scripts/docs_site.py` writes them into a build copy of each
channel (`.docs-channel/main.html`), and it also fills in the owner, the repository and the site
name, url and edit links there. edit the switcher or the banner in `scripts/docs_site.py`, not in
the tracked `zensical.toml`. the tracked files keep their `OWNER` and `REPO` placeholders.

to preview both channels locally under the same paths as the site, use a scratch folder outside the
checkout. replace `o` and `r` with any owner and repository names; they only appear in the links:

```sh
scratch="$(mktemp -d)"
mkdir -p "$scratch/stable" "$scratch/beta"
git archive origin/main | tar -x -C "$scratch/stable"
git archive origin/beta | tar -x -C "$scratch/beta"
python3 scripts/docs_site.py --channel stable --tree "$scratch/stable" --owner o --repo r
python3 scripts/docs_site.py --channel beta --tree "$scratch/beta" --owner o --repo r
(cd "$scratch/stable" && ~/.venvs/zensical/bin/zensical build --clean --strict)
(cd "$scratch/beta" && ~/.venvs/zensical/bin/zensical build --clean --strict)
mkdir -p "$scratch/preview/r"
cp -R "$scratch/stable/site/." "$scratch/preview/r/"
cp -R "$scratch/beta/site" "$scratch/preview/r/beta"
python3 -m http.server -d "$scratch/preview" 8000
```

then open `http://localhost:8000/r/` for stable and `http://localhost:8000/r/beta/` for beta.
the switcher works from these paths, because it reads the home paths from its own links.
the light or dark choice carries over between the channels, because the switcher copies it between the two storage keys.
the local preview runs the helper from your checkout, so it shows the helper's current output for
both channels.

## local sandbox

`make sandbox` opens a shell with a throwaway `HOME` and a fake `claude` first on
`PATH`, so you can try the launcher without touching your real `~/.factotum` or
`~/.claude`. the sandbox lives in `${TMPDIR:-/tmp}/factotum-dev` by default; set
`SANDBOX=` to use another folder. it links `factotum` and `fct` from your checkout,
creates a `demo` client on first use, and refuses your home or a folder containing it, a folder
inside `~/.factotum` or `~/.claude`, and a folder that is not empty and was not made by the sandbox.

```sh
make sandbox                              # an interactive shell inside the sandbox
make sandbox CMD="fct demo"               # run one command there
make sandbox CMD="fct config demo"        # quote a command that has spaces or flags
make sandbox SANDBOX=~/scratch/fct-dev    # use another folder
make preview                              # same as CMD="fct demo": shows the launch
make preview CLIENT=work                  # preview another client (it must exist there)
make sandbox-reset                        # wipe the sandbox and rebuild it
```

the sandbox never runs the real claude. `scripts/dev/fake-claude` answers `--version`
and, when launched, prints the arguments it received and the contents of the settings
file passed with `--settings`. two variables tune it:

- `FAKE_CLAUDE_VERSION` sets the version it reports (default `2.1.999`).
- `FAKE_CLAUDE_LOG` names a file; the fake writes the launch arguments there as json.

`fct config demo` inside the sandbox shows what would be launched, without launching
anything.

## local tap

`make dev-tap` builds a homebrew tap named `factotum-dev/tap` in `$SANDBOX/tap` from
your working tree and installs it with your real `brew`, so you can try the version
switching flow end to end. it packages the tracked files, writes two versions, `0.0.1`
(stable) and `0.0.2-beta.1` (beta), each as a `factotum@<version>` formula, and installs
both. `factotum` and `factotum-beta` are installed too, with beta linked at the end.

it refuses to run while a factotum from another tap is installed, and prints the
`brew uninstall` command to free it and the `brew install antch57/tap/<name>` command to
reinstall the real one afterwards. it only removes kegs that came from `factotum-dev/tap`.

the private brew cache lives in `$SANDBOX/tap/cache`, and the first run downloads brew's dependencies into it. after a partial failure, `make dev-tap-clean` cleans up.

```sh
make dev-tap                # build the tap and install it
factotum use                # show the installed versions
factotum use 0.0.1          # switch to the dev stable
factotum use beta           # switch back to the dev beta
make dev-tap-clean          # uninstall its kegs, untap it and delete $SANDBOX/tap
```

`factotum upgrade` and `factotum upgrade --beta` work against the dev tap too, because they
call `brew upgrade` with the bare formula name, which brew resolves to whichever tap installed it.

a source-clone `~/bin/factotum` earlier on `PATH` shadows brew's `factotum`. to see which one runs,
use `command -v factotum`.
only tracked files are packaged, so `git add` new files before `make dev-tap`.

## how it is organized

| path | purpose |
| --- | --- |
| `factotum.py` | core: settings, launch, client commands, the deny hook |
| `bin/factotum` | the launcher; `fct` is a link to it |
| `lead.md` | the built-in lead role |
| `sub_agents/` | `RULES.md` and one markdown file per role |
| `personalities/`, `styles/` | built-in personalities and technical style |
| `hooks/`, `skills/`, `.claude-plugin/` | plugin metadata, the hook entry and the skill |
| `install.sh`, `uninstall.sh` | the source-clone installer (macos, needs homebrew) and the launcher-link remover |
| `Makefile` | `make` targets for the checks, the docs preview, the sandbox and the dev tap |
| `scripts/dev/` | `sandbox` and `fake-claude`, the local sandbox, and `tap` with its `formula/` files, the local dev tap |
| `scripts/` | release and packaging scripts, `lowercase_docs.py` for the docs prose rule, and `docs_site.py` to prepare each docs channel |
| `.github/workflows/` | CI and release workflows |
| `openspec/` | factotum's own living specs and openspec changes |
| `docs/` | these guides |
| `tests/` | python test suite |
| `DESIGN.md` | architecture overview |
| `CONTRIBUTING.md` | branches, commits and the pull request checklist |

## where to start

- a new setting: `KEYS` and `resolve()` in `factotum.py`, and
  [settings](reference/settings.md).
- a new role: add `sub_agents/<role>.md`, and a default model in
  `DEFAULT_MODELS`.
- how releases ship: [releases](release.md).
