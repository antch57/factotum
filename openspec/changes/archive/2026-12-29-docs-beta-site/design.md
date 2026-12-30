# Design: docs-beta-site

## Context

Facts checked on 2026-12-29 against origin/beta 9502e06 and origin/main cd04e72 (git only;
environment facts from PR #28 and `docs/release.md`):

- Pages for `antch57/factotum` is workflow-built, URL `https://antch57.github.io/factotum/`. A
  repository has one Pages site, and each `actions/deploy-pages` deployment replaces the whole
  site with the uploaded artifact. Two workflows that each upload their own folder would wipe each
  other.
- `pages.yml` is identical on both branches. It runs on `push` to `main` and on
  `workflow_dispatch`, deploys through the `docs` environment (PR #28), uses `concurrency: pages`
  with `cancel-in-progress: false`, `sed` to fill `OWNER`/`REPO` in `zensical.toml` only, `pip
  install "zensical==0.1.8"` and `zensical build --clean --strict`.
- Environments: `docs` has branch policies `main` and `beta`; `beta` has `beta`; `stable` has
  `main`. `github-pages` was deleted. A Pages run from `beta` is already allowed to deploy.
- `main` is `beta` plus the v0.1.0 release commits, so both trees have the same docs today. They
  drift apart again as `beta` moves ahead, so pages can exist in one channel and not the other.
- `zensical.toml` keeps `OWNER`/`REPO` placeholders on purpose. The docs pages no longer hold
  `github.com/OWNER/REPO`. `docs/release.md` holds a literal `` `OWNER/REPO` `` that describes the
  formula seeds, so the pages must not be rewritten.
- Docs prose, including the text values in `zensical.toml`, is lowercase (`AGENTS.md`,
  `scripts/lowercase_docs.py`, `DocsStyleTest.test_docs_are_lowercase`). The site name is
  `factotum`. `docs-site-theme` (PR #24) and `lowercase-docs` (PR #27) have merged; neither sets a
  theme `custom_dir`. The theme enables `navigation.instant`, so page changes swap content without
  a full reload.
- A workflow runs from the file as it exists on the triggering ref. The new `pages.yml` therefore
  runs for `beta` pushes once merged, but `main` keeps running its current file until promotion.
- Zensical docs (zensical.org/docs/customization, /setup/header) document `[project.theme]
  custom_dir`, a `main.html` that extends `base.html`, and the `announce`, `extrahead` and
  `scripts` blocks. The release notes do not say which version added them, nor whether the
  Material-style `md-version` selector styles or the `document$` page-change observable exist in
  0.1.8. Task 1.1 confirms all of this before anything else.

## Goals / Non-Goals

**Goals:** stable at `/`, beta at `/beta/`, one deployment per run, a version switcher on every
page that keeps the reader on the same page when it exists, beta labelled and `noindex`, strict
builds kept, lowercase labels, no edit to tracked `zensical.toml` or docs pages, one small helper,
no new dependency.

**Non-Goals:** a mike/`versions.json` picker, per-release archived docs, more than two switcher
entries, a custom domain, changing the docs content or theme, PR preview sites, touching
`release.yml`, and creating or changing any environment or branch policy.

## Decisions

### 1. One site, one combined deployment, both refs rebuilt every run

Every run checks out `main` and `beta` by branch name, builds both and uploads one artifact
(`site/`, `site/beta/`). Rebuilding both takes about 30 seconds more and needs no state.
*Alternative: reuse the last stable build.* Pages artifacts are not retrievable for reuse across
runs without extra artifact-download plumbing and expiry handling. More moving parts for a 30s
saving: rejected. Checking out by branch name (not `github.sha`), with the existing serialized
`pages` concurrency group, means the last run to finish always deploys the newest of both.

### 2. Alternatives for hosting (rejected)

| Option | Trade-off |
|---|---|
| Separate repo `factotum-docs-beta` with its own Pages | Clean URL split, but a second repo, a cross-repo token secret, and docs living away from the code. More to maintain and secure. |
| `gh-pages` branch holding both folders (branch-source Pages) | Each channel could push only its own folder, but the Pages source must switch from workflow to branch, a writer token is needed, and generated HTML piles up in git history. |
| **One workflow, combined artifact (chosen)** | No new repo, secret, branch or setting. Costs rebuilding both channels per run. |

### 3. Channel preparation in one helper, `scripts/docs_site.py`

`python3 scripts/docs_site.py --channel {stable,beta} --tree <dir> --owner <o> --repo <r>`,
stdlib only (`argparse`, `re`, `pathlib`, `tomllib` to re-parse the result). On the checked-out
copy it:

1. Replaces `OWNER`/`REPO` in `zensical.toml` only, as the workflow's `sed` step does today. It
   never touches `docs/**/*.md`.
2. Rewrites the `site_url` line (beta: `.../<repo>/beta/`) and the `edit_uri` line
   (`edit/<branch>/docs/`). On beta it rewrites `site_name` to `factotum beta`.
3. Inserts `custom_dir = ".docs-channel"` under `[project.theme]` and writes
   `.docs-channel/main.html` (`{% extends "base.html" %}`) holding, for both channels, the
   version switcher (Decision 5), and for beta only the banner in `announce` and `<meta
   name="robots" content="noindex">` in `extrahead`.
4. Refuses, exit 1 with a message, a tree that already sets `custom_dir` or has `docs/beta/`. It
   re-parses the config with `tomllib` and fails on a parse error.

The two channel homes come from `--owner`/`--repo`, which the workflow fills from
`github.repository_owner` and `github.event.repository.name`. No owner is hard-coded, in line
with `test_a_real_owner_name_is_not_hard_coded`. All label text in the helper is lowercase.

### 4. Workflow shape

```yaml
on: { push: { branches: [main, beta] }, workflow_dispatch: }
# permissions, concurrency, environment docs: unchanged
steps:
  - configure-pages
  - checkout (triggering ref) path: tools        # source of scripts/docs_site.py
  - checkout ref: main  path: stable-src
  - checkout ref: beta  path: beta-src
  - setup-python; pip install "zensical==0.1.8"
  - docs_site.py --channel stable --tree stable-src ...; same for beta
  - (cd stable-src && zensical build --clean --strict); same for beta-src
  - mkdir site; cp -R stable-src/site/. site/; cp -R beta-src/site site/beta
  - upload-pages-artifact path: site; deploy-pages
```

The helper runs from the triggering ref, so the workflow and helper versions always match.

### 5. Version switcher: plain links, upgraded by a small script

Markup, written by the helper into both channels' `main.html`:

```html
<nav class="fct-version" aria-label="version">
  <a href="https://o.github.io/r/" data-channel="stable" aria-current="page">stable</a>
  <a href="https://o.github.io/r/beta/" data-channel="beta">beta</a>
</nav>
```

`aria-current="page"` (and a matching style) marks the channel being read. Without JavaScript
each entry goes to its channel's home, which is always correct.

The script (inline, about 30 lines, in the `scripts` block after `{{ super() }}`):

1. Places the switcher in `.md-header__inner`, before `.md-header__option`. The static `<nav
   class="fct-version">` is written into the `header` block of `main.html`, so it is in the page
   without JavaScript; the inline script only moves it. `.md-header__topic` was rejected in task
   1.1: its first topic fades out and loses pointer events on scroll. Zensical 0.1.8 has no
   `md-version` styles, so the switcher ships its own inline CSS in `extrahead`, using the
   theme's `--md-*` variables.
2. On click of the non-current entry: take the path of `location` relative to the current
   channel's home path (beta's prefix is checked first, since it extends stable's), append it to
   the other home's path on the same origin, send `fetch(target, {method: "HEAD"})`, and go to
   the target if it answers OK, else to the other home. A fetch error also falls back to home.
3. Re-runs placement after each instant-navigation page change (`document$.subscribe` if 0.1.8
   has it; otherwise the switcher lives outside the swapped content and needs no re-run).

Using the home *paths*, not the full URLs, keeps it working on a local preview served under
`/<repo>/` (task 2.3).

*Alternatives:* Zensical/Material's built-in `extra.version` (mike provider) reads
`../versions.json` relative to each version folder, which assumes sibling folders such as
`/stable/` and `/beta/`; stable at the root breaks it, and it adds mike to the build. A sitemap
lookup instead of `HEAD` needs the other channel's `sitemap.xml` fetched and parsed, for no gain.
Both rejected.

*Announce-bar fallback (not needed):* task 1.1 showed the `.md-header__inner` placement works, so
the switcher does not go into the `announce` block and stable gets no bar. The PR notes the
placement that was used.

### 6. Banner and label

Beta: the announcement bar reads "you are reading the beta docs, for unreleased changes. stable
docs →", plus the `factotum beta` site name. No dismiss button, so it cannot be lost. Its link
duplicates the switcher's `stable` entry; it stays because the banner is the warning, not
navigation, and costs nothing. Stable: no banner. The earlier footer `beta docs` social link is
dropped: the switcher covers it on every page, and dropping it removes the helper's TOML append.

### 7. No sequencing constraint

`docs-site-theme` and `lowercase-docs` have merged. The helper depends only on the `[project]`
lines `site_name`, `site_url`, `edit_uri` and the `[project.theme]` header, all present on
`beta` today. If a later change adds its own `custom_dir`, the helper fails loudly (Decision 3.4)
instead of silently dropping it.

## Risks / Trade-offs

- [Zensical 0.1.8 might not honour `custom_dir`, `announce` or `scripts`, or might lack
  `.md-header__topic`/`document$`] → Task 1.1 checks each with a throwaway local build. Header
  placement failing means the announce-bar fallback (Decision 5); template overrides failing
  altogether means stop and report.
- [The switcher's `HEAD` request costs one round trip per switch] → Same origin, small, only on
  click.
- [Before promotion, a push to `main` runs the current `pages.yml`, which deploys stable only,
  drops `/beta/` and the stable switcher] → Hotfixes on `main` are rare, and the release commit
  carries `[skip ci]`. Restore with **run workflow** on `beta` (documented). This ends at
  promotion.
- [`sync-beta.yml` pushes to `beta` with `RELEASE_TOKEN` or `GITHUB_TOKEN`; a `GITHUB_TOKEN`
  push starts no workflow, so beta docs may lag a sync] → The next feature merge or a manual run
  catches up. Documented.
- [Any `beta` push now redeploys the stable root too] → The stable part is always built from
  `main`, so content cannot leak. Only beta-branch code runs the build, and `beta` is
  maintainer-controlled.
- [Both builds per run double build time and failure surface: a broken `main` build blocks beta
  deploys] → Accepted. Strict builds on `main` already pass, and a red run keeps the last good site.
- [The announce bar hides on scroll (theme behaviour)] → The site name and the switcher still say
  beta on every page.

## Migration Plan

1. Merge the PR into `beta`. That push runs the new `pages.yml` from `beta`, which builds `main`
   and `beta` and deploys both through the `docs` environment. Check
   `https://antch57.github.io/factotum/beta/` and the switcher on both channels.
2. Until promotion, a push to `main` drops `/beta/` (see Risks). Re-run Pages on `beta` by hand.
3. At promotion, `main` gets the same workflow and the setup is complete.

Rollback: revert the workflow commit on `beta` and re-run Pages on `main`, which deploys stable
only. No setting needs undoing.
