# Tasks

Start only after `docs/site-theme` (with its landing and overview pages) has merged into
`beta`. Branch `docs/lowercase-docs` from that `beta`; PR into `beta` only, squash merged.
See brief.md for commands and design.md for the rules. Every commit ends with the harness's
`Co-Authored-By:` trailer.

## 1. Failing tests for the script and the guard

- [x] 1.1 In `tests/test_package.py`, add class `DocsStyleTest` with the five tests from
  design.md Decision 5: `test_lowercases_prose_and_keeps_acronyms`,
  `test_keeps_code_links_and_markup`, `test_rewrite_is_idempotent_and_check_reports_files`,
  `test_zensical_text_values_are_lowercased` and `test_docs_are_lowercase`. Load
  `scripts/lowercase_docs.py` with `importlib.util.spec_from_file_location` inside a class
  helper (`setUpClass`), not at module top, so a missing file fails only these tests. Use the
  spec's scenarios as the table rows, and temp dirs for the rewrite and check test. Verify
  `python3 -m unittest tests.test_package.DocsStyleTest` fails all five for the right reason
  (script missing), while `python3 -m unittest tests.test_package` has no other new failure.
  Commit `test(docs): pin the lowercase docs rules`.

## 2. The script

- [x] 2.1 Create `scripts/lowercase_docs.py` (stdlib only, mode 100755 like
  `scripts/package.py` and `scripts/release_config.py`, module docstring, `ROOT`, argparse, `main(argv=None) -> int`) as design.md Decisions 1-4
  describe: the word rule with empty `KEEP`/`LOWER` sets, the Markdown skip zones, the
  line-based `zensical.toml` text values, `docs_files`, `check`, `rewrite`, `--check` and
  `--root`. Verify the four unit tests in `DocsStyleTest` pass and only `test_docs_are_lowercase`
  fails, listing the docs files. Also verify that `python3 scripts/lowercase_docs.py --check`
  exits 1 on the current tree and writes nothing (`git status` clean apart from the script).
  Commit `chore(docs): add a script that lowercases docs prose`.

## 3. The rewrite

- [x] 3.1 Update the existing docs assertions listed in design.md Decision 6 to the exact
  lowercase text. On `beta`: `BetaChannelDocsTest.test_release_docs_describe_the_environments`
  and `test_release_docs_make_branch_protection_optional`. From `docs/site-theme`, in
  `DocsSiteTest`: `test_theme_uses_sidebar_and_the_custom_stylesheet`,
  `test_home_is_a_landing_page` and `test_overview_opens_getting_started`. Then grep `tests/`
  for any other docs needle with a capital letter that is prose, not code, and update it the
  same way. Verify those tests now fail only because the docs are still capitalized. Commit
  `test(docs): expect lowercase docs headings and nav titles`.
- [x] 3.2 Before running the script, grep the docs set for case-sensitive literals written in
  prose without backticks (quoted UI labels, trailer names such as `Co-Authored-By`, mixed-case
  identifiers that a reader must type exactly). Wrap any real one in a code span; expect none.
  Then run `python3 scripts/lowercase_docs.py`. Verify: a second run prints nothing;
  `python3 scripts/lowercase_docs.py --check` exits 0; files outside the docs set are unchanged
  (`git diff --name-only` lists only `README.md`, `CONTRIBUTING.md`, `docs/**/*.md` and
  `zensical.toml`); `git diff --word-diff` shows case-only changes; the full suite passes;
  `zensical build --clean --strict` prints "No issues found". Commit
  `docs: lowercase the docs and readme`, holding script output only (plus any 3.2 backtick
  wraps).

## 4. The written rule

- [x] 4.1 Add the rule: in `AGENTS.md` under "Docs and OpenSpec", one bullet ("Docs and README
  prose is lowercase, acronyms and code keep their case; run `python3 scripts/lowercase_docs.py`
  and check with `--check`"). In `CONTRIBUTING.md`, written lowercase, a short note under "preview
  the docs" (lowercase except acronyms and code; fence code, wrap case-sensitive literals in
  backticks; run the script) and a checklist line `python3 scripts/lowercase_docs.py --check`
  passes. In `docs/development.md`, add `python3 scripts/lowercase_docs.py --check` to the
  "developer commands" block and the docs script to the `scripts/` row of the layout table.
  Verify the spec's "Contributors can find the rule" scenario by grepping both files for
  `scripts/lowercase_docs.py` and `--check`, then confirm `--check` exits 0 and the full suite
  passes. Commit `docs(style): add the lowercase docs rule`.

## 5. Manual check (user)

- [ ] 5.1 Serve the site (`~/.venvs/zensical/bin/zensical serve -o`) and the README on the
  branch, and have the user skim them. Check that headings, nav groups and titles, the landing
  hero and cards, admonition and tab titles, and the site name read lowercase. Acronyms (CLI,
  MCP, JSON, PRs, SHA-256) and every code block, command and path must look as before.
  Clicking a few `#section` links and the content tabs should still work. Report what was seen
  and any word the user wants kept in `KEEP`.

## 6. Integration

- [ ] 6.1 Run the full suite, `python3 scripts/package.py --check`,
  `python3 scripts/lowercase_docs.py --check` and `zensical build --clean --strict`; all must be
  green. Run `superpowers:requesting-code-review` and fix the Critical and Important findings.
  Then, after the user's yes, push and open the PR into `beta` titled
  `docs: lowercase the docs and readme`. Its summary must name the sequencing note for
  `docs-beta-site`. Verify the PR's CI is green.

## Workflow follow-up

- Tell the `docs-beta-site` owner to switch its labels to "factotum beta" and "beta docs" and
  its `docs/release.md` needle to `run workflow` before that branch is built.
- After merge, archive this change with a `chore(openspec)` commit.
