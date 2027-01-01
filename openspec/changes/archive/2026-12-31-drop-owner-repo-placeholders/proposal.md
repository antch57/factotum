## Why

The repository is `antch57/factotum` and factotum is not a template. Yet the docs config holds
`OWNER`/`REPO` placeholders, the Pages helper takes `--owner`/`--repo` to fill them in, the
release workflow derives the tap owner at run time, the branch-protection script asks for
`<owner>/<repo>`, and the docs and specs tell readers to substitute their own names. This
indirection buys nothing, hides the real URLs and blocks a later docs-CI strict build, which should
build `zensical.toml` as tracked, with no owner/repo arguments. Factotum is pre-release, so the
arguments are simply removed, with no compatibility path.

## What Changes

- `zensical.toml` names the repository literally: `site_url`, `repo_url`, `repo_name` and the two
  GitHub social links use `antch57/factotum`; the "pages workflow replaces OWNER and REPO" comment
  goes.
- `scripts/docs_site.py` drops `--owner` and `--repo`, the owner/repo character check and the
  `OWNER|REPO` substitution. The channel homes are fixed at `https://antch57.github.io/factotum/` and
  `.../beta/`. Site name, site URL, edit links, the switcher, the banner and `noindex` still work as
  before. The helper is internal and factotum is pre-release, so this is not a breaking change:
  no `!` and no `BREAKING CHANGE` footer anywhere in this change.
- `.github/workflows/pages.yml` drops the `OWNER`/`REPO` env and the two flags.
- `.github/workflows/release.yml` names the tap `antch57/homebrew-tap` in place of
  `${{ github.repository_owner }}/homebrew-tap` (four places). GitHub's own run context for the
  repository that is running (`$GITHUB_REPOSITORY`, `github.repository`) stays.
- `scripts/branch-protection.sh` is deleted: it was a one-off ruleset setup that asked for
  `<owner>/<repo>`, and the repository holds only what factotum needs to work. Its `bash -n`
  entries in `ci.yml`, `release.yml` and `Makefile`, its nine tests and its section in
  `docs/release.md` go. The rulesets already on `antch57/factotum` stay as they are; the docs keep a
  short description of them and of `RELEASE_TOKEN`.
- `scripts/update_homebrew_formula.py` keeps `--repository` (the dev tap passes
  `factotum-dev/factotum`); only its help text stops saying `<owner>/<repo>`.
- Tests drop the "no real owner is hard-coded" guards, the owner/repo helper tests and the
  branch-protection tests, and their fixtures stop using `OWNER/REPO`.
- `docs/development.md` and `docs/release.md` show the real URLs and commands, with no
  placeholder and no "fill in" story.
- Living specs `docs-beta-site`, `release-environments`, `release-channels` and `docs-style` trade
  their `<owner>/<repo>`, `o`/`r` and `OWNER/REPO` wording for `antch57/factotum`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `docs-beta-site`: the channel URLs are `antch57/factotum`; the helper takes no owner/repo.
- `release-environments`: the release link and setup commands name `antch57/factotum`; the "names
  no owner" rule goes.
- `release-channels`: the formula-update scenario no longer speaks of an `OWNER` placeholder; the
  install-docs scenario names `antch57/tap/factotum-beta`; new rules that the workflow names the tap
  literally and that the repository carries no `scripts/branch-protection.sh`.
- `docs-style`: example fixtures use `antch57/factotum` in place of `OWNER/REPO`.

## Impact

- Code: `zensical.toml`, `scripts/docs_site.py`, `scripts/update_homebrew_formula.py` (help text),
  `.github/workflows/pages.yml`, `.github/workflows/release.yml`, `.github/workflows/ci.yml`,
  `Makefile`, `tests/test_package.py`; `scripts/branch-protection.sh` deleted.
- Docs: `docs/development.md`, `docs/release.md`.
- Ordering: lands before `docs-version-dropdown`, which rebases onto it (its brief and design
  decision 10 already say so).
- Transient: until the next `beta` -> `main` promotion, the stable docs built from `main` show
  `OWNER/REPO` in their header repository link and social links; site URL, switcher and edit links
  are correct, and the build still passes.
- Enables: the planned docs-CI strict build can run `zensical build --clean --strict` on the
  tracked tree with no arguments.
