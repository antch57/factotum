# Design: beta-cleanup

## Context

See proposal.md for the why. The tap work happens in the `homebrew` job of
`.github/workflows/release.yml`:

- "Move the formulas into Formula/" creates the aliases with `ln -sfn`.
- "Open Homebrew formula pull request" commits and pushes the branch, and records `$HEAD_SHA`.
- "Verify and merge the Homebrew pull request" checks the pull request, then runs `gh pr merge`.

The merge step passes the changed file names to `--check-files`. That only checks names, so
nothing checks where an alias points. `tests/test_package.py` pins the text of these steps.
Every `::error::` line in the merge step must, on that one line, contain `pull request`,
`$url` (or `$BRANCH`) and `exit 1`. The step must contain one `gh pr merge` and no `git push`.

`check_tap_files()` always allows `Aliases/fct`. The workflow passes everything else it allows
as `TARGET` arguments: the `Formula/` targets, the `Formula/factotum@<version>.rb` files and
`Aliases/fct-beta`. So the code is right. Only the help text ("allow only TARGET... and
Aliases/fct") reads as if TARGET meant only a channel formula.

## Goals / Non-Goals

**Goals:**

- A tap pull request whose alias link is wrong is never merged.
- Every way the tap job can fail prints an `::error::` line.
- Help text, specs and docs say what the code does.

**Non-Goals:**

- Changing which files `--check-files` allows. Always allowing `Aliases/fct-beta`, the same
  way as `Aliases/fct`, would change behavior that a spec scenario pins.
- Wrapping markdown table rows (`docs/security.md` 102 to 105). Wrapping them breaks the
  table.
- Any file `version-switch` owns (listed under Impact in proposal.md).
- New tests. The user wants lean tests, and the existing workflow-text tests already pin the
  rules these edits must keep. A new test in `tests/test_package.py` could also conflict with
  `version-switch`.

## Decisions

1. **Check the aliases in git, right before the merge.** Put the block in the merge step just
   before `gh pr merge`, after the "moved formula" `cmp` loop. For each alias, read it from
   `$HEAD_SHA`. That commit was made in this job's tap clone, so the object is already there.
   `git ls-tree "$HEAD_SHA" Aliases/fct` must give mode `120000`, and
   `git cat-file -p "$HEAD_SHA:Aliases/fct"` must print exactly `../Formula/factotum.rb`. The
   same goes for `Aliases/fct-beta` and `../Formula/factotum-beta.rb`. Each failure is a single
   line in the neighbouring style:
   `echo "::error::Homebrew pull request $url: Aliases/fct does not link to ../Formula/factotum.rb; leaving it open."; exit 1`.
   Both aliases are checked on every run, even when the pull request does not change them.
   *Alternative:* reading the working tree would also pass a link that was never committed.
   Putting the block earlier, after `--check-files`, risks moving the "first `::error::` after X"
   anchors that the tests look for.
2. **Report commit and push failures.** In "Open Homebrew formula pull request", write
   `git commit` and `git push` as `if ! ...; then echo "::error::... $branch ..."; exit 1; fi`.
   The step already stops on either failure, because bash runs with `-e`. The change only adds
   a message. There is no pull request URL yet, so the message names `$branch`. The commit stays
   after `git add -A Formula Aliases`, and the pinned lines around it do not change.
3. **Help text only.** The new `--check-files` help names what is allowed: the paths given as
   TARGET (formulae, versioned formulae, aliases), plus `Aliases/fct`, which is always allowed.
   No test pins the help string, and the spec already describes the behavior.
4. **Fix the spec wording.** The research pass found no behavior drift in `release-channels` or
   `release-environments`. Two `release-channels` texts disagree with the code, so they are
   corrected in this change's delta:
   - The tap-token scenario claims every token from the tap checkout on is the tap token. In fact
     "Select versioned formulas to add" uses `github.token`, which another requirement asks for,
     and the existing test already allows it.
   - The stable-routing sentence does not mention the drop rules that later requirements add.
5. **Commit types.** Only `feat` (minor) and `fix` (patch) cut a release. `ci`, `docs`, `chore`,
   `test`, `build`, `refactor` and `perf` cut nothing, so this change releases nothing.
   - The help text fix is `chore(scripts)`. A `fix` would cut a beta release for a change no user
     sees. `chore(release)` is avoided because it is semantic-release's own bot scope.
   - The two workflow fixes stay as separate `ci(release)` commits, so each can be reverted on
     its own.
6. **Docs: one final commit.** The `AGENTS.md` alias note and the line wraps go in one closing
   `docs: ...` commit.
   - Wraps are line breaks only. The one exception is the run-on sentence at
     `docs/guides/connectors.md:68`, which is split in two.
   - `AGENTS.md` is outside the lowercase docs set and keeps its sentence case. The `docs/` files
     stay lowercase.
   - In `docs/index.md`, break only between HTML tags, or between words inside a `<p>`, an `<h2>`
     or a `<span>`. Never break inside `<pre>`, where a newline would show. Never start a line with
     four spaces.

## Risks / Trade-offs

- [The workflow cannot run locally] → The workflow-text tests are the only gate. Run the full
  suite after each `ci` commit. Read the new shell once for quoting.
- [A new `::error::` line fails the merge-step test] → Keep each message and its `exit 1` on one
  line, with `pull request` and `$url` in it.
- [A wrap splits a phrase a docs test looks for] → `test_home_is_a_landing_page` and
  `BetaChannelDocsTest` look for multi-word phrases. Never break inside one. Run `make check`.
- [The tap's main branch still has root-layout aliases] → "Move the formulas into Formula/"
  points both aliases at `../Formula/` on every run before the commit, so the head commit always
  has the new targets.
