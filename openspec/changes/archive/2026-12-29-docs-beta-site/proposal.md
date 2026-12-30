# Proposal: docs-beta-site

## Why

The docs site (`https://antch57.github.io/factotum/`) is built only from `main`, while every
change lands on `beta` first. Between promotions, people trying a beta release have no
published docs that match it. The user asked for the beta docs as a separate web page, and for
a version switcher on every page to move between the two.

## What Changes

- One GitHub Pages site holds both channels: the stable docs at the root (built from `main`)
  and the beta docs under `/beta/` (built from `beta`), at
  `https://antch57.github.io/factotum/beta/`.
- `.github/workflows/pages.yml` runs on a push to `main` or `beta` (and by hand). Every run
  checks out the latest `main` and the latest `beta` by branch name, builds both with the
  pinned Zensical in strict mode, puts them together as `site/` and `site/beta/`, and uploads
  **one** artifact for one deployment through the existing `docs` environment. Neither
  channel can overwrite the other, whichever branch triggered the run.
- Every page of both channels gets a **version switcher** in the header with two entries,
  `stable` and `beta`, the current one marked. Choosing the other channel opens the same page
  there when it exists, and that channel's home when it does not. The entries are plain links
  to each home, so the switcher still works without JavaScript. It is plain HTML, CSS and a
  few lines of JavaScript in a generated template override: no new dependency, no mike, no
  `versions.json`.
- Every beta page also gets a lowercase banner linking to the stable docs, the site name
  `factotum beta` and a `noindex` robots tag. The stable footer `beta docs` link from the
  earlier draft is dropped; the switcher replaces it.
- A new stdlib-only helper, `scripts/docs_site.py`, prepares a checked-out tree's
  `zensical.toml` for its channel at build time. It fills the `OWNER`/`REPO` placeholders
  (replacing the workflow's `sed` step), sets the channel's `site_url` and edit links, and
  writes the template override with the switcher, banner and robots tag. The tracked
  `zensical.toml` and the docs pages are not edited.
- `docs/release.md` and `docs/development.md` describe the two docs channels, the switcher,
  the URLs and how the first deployment works. All new docs text is lowercase per the docs
  prose rule.

## Capabilities

### New Capabilities

- `docs-beta-site`: publishing the stable and beta docs as one Pages site, with stable at the
  root and beta under `/beta/`, a version switcher on every page, beta labelled and kept out
  of search indexes.

### Modified Capabilities

None. `release-environments` covers only the `beta` and `stable` release environments and
the Release workflow. The `docs` environment and `pages.yml` are outside it.

## Impact

- Files: `.github/workflows/pages.yml`, new `scripts/docs_site.py`, `tests/test_package.py`
  (`DocsWorkflowTest`, `BetaChannelDocsTest`), `docs/release.md`, `docs/development.md`.
- GitHub settings: none. The `docs` environment already allows `main` and `beta` (PR #28,
  documented in `docs/release.md` "## environments").
- The new workflow first runs from `beta`. `main` keeps its current `pages.yml` until the
  next promotion, and a push to `main` before then redeploys the stable docs only, which
  drops `/beta/` (and the stable switcher) until the next `beta` push or a manual run on
  `beta` (design.md, Migration Plan).
- Releases nothing: `test(pages)`, `ci(pages)` and `docs(site)` commits.
