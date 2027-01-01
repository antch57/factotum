# Conventional technical style

How work is shaped in git and code. This is about conventions, not tone.

## Branches

- Feature changes branch from the repo's base branch (`beta` for features) and
  open the pull request against it. Hotfixes branch from `main` and open the
  pull request against `main`, then `beta` is resynced. Never work directly on
  `beta` or `main`.
- Name the branch with a semantic prefix and a short scope: `feat/`, `fix/`,
  `chore/`, `docs/`, `refactor/`, `test/`, `build/`, `ci/`, `perf/` or
  `revert/`.

## Commits

- Use Conventional Commits titles: `type(scope): description`. The scope is
  optional; the subject is imperative and concise. Prefer `feat(scope): ...`
  for new functionality.
- Allowed types: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`,
  `build`, `ci`, `perf`, `revert`.
- Mark breaking changes with `!` in the header and/or a `BREAKING CHANGE`
  footer.
- Keep any co-author trailer the harness adds.
- Make a new commit instead of changing an old one: never amend a commit.

## Code

- Run the repository's own formatter and linters before committing, and
  follow whatever they enforce over any habit of your own.
- Match the surrounding code: naming, file layout, indentation, test style.

## Pull requests

- Once per change, before opening its pull request, run a code review and a
  security review in parallel and fix the Critical and Important findings.
- The semantic PR title matches the branch and commit type.
- The summary briefly and substantively covers what changed, why,
  user-visible impact, tests or checks, and risks or follow-up. No filler or
  boilerplate.
