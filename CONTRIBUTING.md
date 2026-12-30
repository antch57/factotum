# contributing

thanks for helping. this is a short guide to getting a change in.

## set up and run the tests

you need python 3 and git. the code uses only the standard library.

```sh
git clone https://github.com/antch57/factotum.git
cd factotum
make check
```

`make check` runs the tests, `python3 scripts/package.py --check`, shell and json
checks and the lowercase docs check. run `make` to list the other targets, and see
[development](docs/development.md) for the local sandbox.

tests must not touch your real `~/.factotum` or `~/.claude`: point `HOME` at a
temporary folder, as the existing tests do. keep tests lean: one per
behavior, not per branch or wording; merge near-duplicates among your own
new tests, and assert docs text only when it is a contract (a command, flag
or setting key).

## preview the docs

the docs site is built with [zensical](https://zensical.org) from `docs/` and
`zensical.toml`. a local preview is optional: in a throwaway virtual
environment, `pip install zensical` then `zensical serve`.

docs and readme prose is lowercase. acronyms (CLI, PRs, JSON) and code keep their case,
and so do paths and file names such as `AGENTS.md`. put code in fences or code spans, and
wrap a case-sensitive literal, such as `Co-Authored-By`, in backticks. then run
`python3 scripts/lowercase_docs.py` to lowercase the prose. `python3 scripts/lowercase_docs.py --check`
lists each file that still needs it and exits 1. the script covers `README.md`,
`CONTRIBUTING.md`, `docs/` and `zensical.toml`. it skips fenced code, inline code, link
targets, urls, html tags and attribute lists, and it leaves other files, such as `AGENTS.md`
and `CHANGELOG.md`, alone. the unit test `test_docs_are_lowercase` runs the same check, so
the test suite fails until the docs are lowercase.

## branches and commits

- branch from the current `beta` and open your pull request against `beta`; it
  is merged by squash and released as a beta (`X.Y.Z-beta.N`). `main` takes
  only promotions from `beta` and hotfixes, both merged by merge commit, and
  `beta` is resynced from `main` automatically. never work on `beta` or `main`
  directly. name the branch with a type prefix and a short scope: `feat/`,
  `fix/`, `chore/`, `docs/`, `refactor/`, `test/`, `build/`, `ci/`, `perf/` or
  `revert/`.
- write [conventional commits](https://www.conventionalcommits.org/):
  `type(scope): subject`, with an imperative, concise subject. semantic-release
  reads these titles to pick the next version, so the type matters: `feat`
  makes a minor release, `fix` a patch, and a `!` or a `BREAKING CHANGE:`
  footer a major one.
- one focused change per pull request. do not amend commits that are already
  shared.
- do not edit `VERSION` or the `version` fields in `.claude-plugin/`; the
  release tooling owns them.

## pull request checklist

- [ ] the title follows the commit convention above.
- [ ] a test covers the change (write it first and see it fail).
- [ ] `make check` passes.
- [ ] docs and README are updated when behavior changes.
- [ ] `python3 scripts/lowercase_docs.py --check` passes.
- [ ] no personal paths, account names or secrets in the diff.
- [ ] the description says what changed, why, the user-visible impact, the
      checks you ran, and any risks.

## report an issue

open an issue with what you ran, what you expected, what happened, and the
output of `factotum --version`. leave out tokens and private paths.
