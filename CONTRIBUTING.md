# Contributing

Thanks for helping. This is a short guide to getting a change in.

## Set up and run the tests

You need Python 3 and Git. The code uses only the standard library.

```sh
git clone https://github.com/antch57/factotum.git
cd factotum
python3 -m unittest discover -s tests
python3 scripts/package.py --check
```

Tests must not touch your real `~/.factotum` or `~/.claude`: point `HOME` at a
temporary folder, as the existing tests do. Keep tests lean: one per
behavior, not per branch or wording; merge near-duplicates among your own
new tests, and assert docs text only when it is a contract (a command, flag
or setting key).

## Preview the docs

The docs site is built with [Zensical](https://zensical.org) from `docs/` and
`zensical.toml`. A local preview is optional: in a throwaway virtual
environment, `pip install zensical` then `zensical serve`.

## Branches and commits

- Branch from the current `beta` and open your pull request against `beta`; it
  is merged by squash and released as a beta (`X.Y.Z-beta.N`). `main` takes
  only promotions from `beta` and hotfixes, both merged by merge commit, and
  `beta` is resynced from `main` automatically. Never work on `beta` or `main`
  directly. Name the branch with a type prefix and a short scope: `feat/`,
  `fix/`, `chore/`, `docs/`, `refactor/`, `test/`, `build/`, `ci/`, `perf/` or
  `revert/`.
- Write [Conventional Commits](https://www.conventionalcommits.org/):
  `type(scope): subject`, with an imperative, concise subject. semantic-release
  reads these titles to pick the next version, so the type matters: `feat`
  makes a minor release, `fix` a patch, and a `!` or a `BREAKING CHANGE:`
  footer a major one.
- One focused change per pull request. Do not amend commits that are already
  shared.
- Do not edit `VERSION` or the `version` fields in `.claude-plugin/`; the
  release tooling owns them.

## Pull request checklist

- [ ] The title follows the commit convention above.
- [ ] A test covers the change (write it first and see it fail).
- [ ] `python3 -m unittest discover -s tests` and `python3 scripts/package.py --check` pass.
- [ ] Docs and README are updated when behavior changes.
- [ ] No personal paths, account names or secrets in the diff.
- [ ] The description says what changed, why, the user-visible impact, the
      checks you ran, and any risks.

## Report an issue

Open an issue with what you ran, what you expected, what happened, and the
output of `factotum --version`. Leave out tokens and private paths.
