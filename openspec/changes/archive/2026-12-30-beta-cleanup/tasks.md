# Tasks: beta-cleanup

Branch `chore/beta-cleanup` from current `beta`. Open the pull request into `beta`. Make one commit
per task, and keep the harness's co-author trailer. None of these commits cuts a release. Read
`brief.md` first.

## 1. Release script help text

- [x] 1.1 `chore(scripts): clarify the --check-files help text`. In `scripts/update_homebrew_formula.py` `main()`, reword the `--check-files` help so it says the option allows the paths given as TARGET (formulae, versioned formulae, aliases) plus `Aliases/fct`, which is always allowed. `check_tap_files()` does not change. No new test: no test pins the help text. Verify: `python3 scripts/update_homebrew_formula.py --help` shows the new text, and `python3 -m unittest tests.test_package` passes.

## 2. Tap job error reporting

- [x] 2.1 `ci(release): report a clear error when the tap commit or push fails`. In the "Open Homebrew formula pull request" step of `.github/workflows/release.yml`, wrap `git commit -m "factotum $VERSION"` and `git push --set-upstream origin "$branch"` each in `if ! ...; then echo "::error::...$branch..."; exit 1; fi`. Leave `git add -A Formula Aliases` and every other line as is. No new test. Verify: `python3 -m unittest tests.test_package` passes, and `make check` passes.

## 3. Tap alias check

- [x] 3.1 `ci(release): check the alias symlink targets before the tap merge`. In the "Verify and merge the Homebrew pull request" step, just before `gh pr merge` (after the moved-formula `cmp` loop), check `Aliases/fct` and `Aliases/fct-beta` in `$HEAD_SHA`. Each needs mode `120000` from `git ls-tree "$HEAD_SHA" <alias>`, and a target from `git cat-file -p "$HEAD_SHA:<alias>"` equal to `../Formula/factotum.rb` or `../Formula/factotum-beta.rb`. On a failure, print one line, `echo "::error::Homebrew pull request $url: <alias> ...; leaving it open."; exit 1`. No new test. Verify: `python3 -m unittest tests.test_package` passes, including `test_homebrew_job_verifies_then_merges_the_tap_pr`, `test_homebrew_merge_step_verifies_a_moved_formula` and `test_homebrew_job_verifies_versioned_files_before_merge`. Also check that `grep -n "::error::" .github/workflows/release.yml` shows each new line with `pull request`, `$url` and `exit 1`.

## 4. Docs

- [x] 4.1 `docs: explain the fct aliases and wrap long lines`, the last commit. It covers four things:
  - In `AGENTS.md` (Releases section, the tap formulas bullet), say that `fct` and `fct-beta` are symlinks in the tap's `Aliases/` folder to the channel formulae. `fct` points at `Formula/factotum.rb` (stable only) and `fct-beta` at `Formula/factotum-beta.rb`. Keep sentence case.
  - Wrap the `AGENTS.md` lines over 100 columns (29, 36 and 37 today) to the file's width of about 100 columns.
  - Wrap `docs/index.md` lines 31, 37, 52 and 55 at tag boundaries or between words. Never break inside `<pre>`. Wrap `docs/release.md` lines 3 and 258 at about 100 columns.
  - Split the run-on sentence at `docs/guides/connectors.md:68` ("...not claude.ai or plugin connectors; a client factotum does not know shows one row.") into two sentences, in lowercase.
  - Leave the `docs/security.md` table rows alone.
  - Verify: `python3 scripts/lowercase_docs.py --check` prints nothing, `make check` passes, and `ls -l CLAUDE.md` still shows `CLAUDE.md -> AGENTS.md`.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge, with every task ticked, archive on `chore/archive-beta-cleanup` as one `chore(openspec): archive beta-cleanup` commit and pull request.
