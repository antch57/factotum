# Design: lowercase-docs

## Context

See proposal.md (Why). Facts that shape the approach, measured on `origin/beta` b387277 and on
branch `docs/site-theme`:

- The docs set is 25 Markdown files plus `zensical.toml`. Its prose uses headings, tables
  (about 220 rows), 14 admonitions (`!!! note "Claude Code"`), 2 content tabs
  (`=== "Homebrew"`), grid cards with `:material-...:{ .lg .middle }`, one image with an
  attribute list, raw HTML placeholders such as `<client>` and `<div class="grid cards"
  markdown>`, and 4-space indented admonition and card bodies. There is no front matter yet;
  the `docs/site-theme` landing page adds `hide: [navigation, toc]`. There are no indented code
  blocks, abbreviation definitions, footnotes or reference-style links.
- All-caps words in prose today: CLI, JSON, MCP, CI, MIT, FAQ, README, URL(s), PATH, QA, IDs,
  HTTP, POST/PUT/DELETE, AI, API, OSV, MAJOR/MINOR/PATCH, SHA-256, CC-BY-SA-4.0. None of them is
  shouting emphasis. Mixed-case words: GitHub (28), OpenSpec (13), macOS (4), AgentDeck (1).
- A throwaway spike of the rules below, run over a `beta` export, changed about 1,071 lines in
  25 files. A second run changed nothing. `zensical build --clean --strict` still printed "No
  issues found". Only one existing test failed:
  `BetaChannelDocsTest.test_release_docs_describe_the_environments` (`## Environments`).
- The Markdown `toc` slugify already lowercases heading ids, so anchors and every
  `#section` link stay the same.
- PRs into `beta` are squash merged. The PR title becomes the one commit on `beta`, so the
  separate commits below help review only. A `docs:` title releases nothing.
- CI (`.github/workflows/ci.yml`) runs `python3 -m unittest discover -s tests -p 'test_*.py'`,
  so a unit test is already a CI guard.

## Goals / Non-Goals

**Goals:** one deterministic rule that a script applies and checks; code and markup are never
touched; anchors are unchanged; a guard against drift.

**Non-Goals:** a Markdown parser or any new dependency; lowercasing code, CLI output, agent
prompts, `AGENTS.md`/`DESIGN.md` prose, `CHANGELOG.md`, manifests or formula text; restyling
the site with CSS; rewording the docs beyond case. **Anti-goal:** a broken command, path,
anchor or acronym anywhere in the docs. That would be a failure even if everything else is
lowercase.

## Approaches

1. **Script plus guard (chosen).** A stdlib script rewrites the source once, and a unit test
   keeps it lowercase. The README on GitHub and the site both read lowercase, acronyms survive,
   and the result is reviewable as a diff.
2. **CSS `text-transform: lowercase` on the site.** No source change, but it lowercases
   acronyms (CLI becomes cli) and code labels, and does nothing for the README on GitHub.
   Rejected.
3. **Hand edit, no script.** Gives the same first result with more review risk, and nothing
   stops drift; every later docs change would need a reviewer to spot capitals. Rejected.

## Decisions

1. **Word rule.** A word is a run of letters and digits, with inner `' _ . + - / ~ \`.
   - Keep it as is if it has 2 or more capitals and no lowercase letter except one trailing
     `s`. This covers CLI, PRs, URLs, IDs, SHA-256, `RELEASE_TOKEN`, OWNER/REPO, X.Y.Z and
     MAJOR.MINOR.PATCH.
   - Keep it as is if it contains `/`, `~` or `\`, or ends in `.md .py .rb .sh .json .toml
     .yml .yaml .txt .svg .css .html`. This covers paths and file names written without
     backticks, such as `Aliases/fct` or `AGENTS.md`.
   - Otherwise lowercase it: sentence starts, "I", single capitals, brand and product names,
     titles of external works, and mixed-case words (GitHub, macOS, OpenSpec, Claude Code,
     Zensical).
   - Two override sets live at the top of the script, both empty by default: `KEEP` (exact
     words kept as written) and `LOWER` (all-caps words lowercased anyway, for shouted
     emphasis). Neither is needed today. Recommended default: no brand keep-list. Every name a
     reader types or searches is either case-insensitive (GitHub search, `brew`) or already in
     code.
   - Case-sensitive literals in prose, such as a quoted UI label or a `Co-Authored-By`
     trailer, are not special-cased. If their case matters, they belong in a code span. Before
     the rewrite, the builder greps for them and wraps any found (none today). A bold UI label
     like **Run workflow** becomes **run workflow**.
2. **Skip zones (Markdown).** Processed line by line with a small state machine:
   - Fenced blocks (```` ``` ```` or `~~~`, at any indent, closing on a matching fence) are
     copied verbatim.
   - Front matter (a leading `---` ... `---` block) is copied verbatim. It holds `hide:` keys
     today and no titles.
   - Content of `<script>`, `<style>`, `<pre>`, `<code>` and `<svg>` elements is copied
     verbatim, across lines.
   - Within a prose line, these are copied verbatim: inline code (backtick runs of any
     length), link and image targets `](...)`, autolinks and bare `http(s)://` URLs, HTML tags
     and comments `<...>`, brace groups `{...}` (attribute lists and `{skill:...}`), emoji
     shortcodes `:name:`, footnote labels `[^x]`, reference definitions `[id]: target` and
     abbreviation definitions `*[ABBR]: ...` (the key only). Everything between them is prose.
   - Admonition and tab lines (`!!! type "Title"`, `??? type "Title"`, `???+`, `=== "Title"`):
     the marker and type stay, and only the quoted title is prose.
   - Indentation is not treated as code. The docs indent admonition and card bodies by four
     spaces, so indented text is prose. Code must be fenced; the rule in CONTRIBUTING says so.
3. **Skip zones (`zensical.toml`).** Line based, with no TOML writer (stdlib has none). The
   script changes only the string values of `site_name`, `site_description`, `site_author`,
   `copyright` and `toggle.name`, plus `name` inside `[[project.extra.social]]`, and the
   quoted key of each nav inline table (`{ "Title" = ...`). Nav page paths, URLs,
   `repo_name`, fonts and every other key stay. The check parses the result with `tomllib`,
   so a broken file fails loudly.
4. **Script shape.** `scripts/lowercase_docs.py`, stdlib only, in the style of
   `scripts/release_config.py` (`ROOT = Path(__file__).resolve().parents[1]`, argparse, a
   `main(argv=None) -> int`). Functions: `lowercase_markdown(text)`, `lowercase_zensical(text)`,
   `docs_files(root)`, `check(root) -> list[str]` (relative paths that would change) and
   `rewrite(root) -> list[str]`. With no flag it rewrites and prints the changed paths (exit
   0). `--check` prints the paths and exits 1 if there are any. `--root` defaults to the repo,
   for tests.
5. **Tests (lean: 5 new, in `tests/test_package.py`, class `DocsStyleTest`).** The script is
   loaded with `importlib` inside the class (not at module top), so a missing script fails
   these tests instead of breaking the whole module.
   - `test_lowercases_prose_and_keeps_acronyms`: a subTest table of input and expected lines
     (heading, sentence, link text, alt text, admonition title, tab title, CLI/PRs/SHA-256/
     `RELEASE_TOKEN`, GitHub to github, I to i).
   - `test_keeps_code_links_and_markup`: a subTest table (fence, inline code, link target,
     URL, `<div ...>`, `{ .lg }`, `:material-x:`, front matter, `Aliases/fct`).
   - `test_rewrite_is_idempotent_and_check_reports_files`: in a temp root, a capitalized page
     makes `main(["--check", "--root", tmp])` return 1 and name the page, with the file
     unchanged. A rewrite fixes it. A second `rewrite` returns `[]`, and `--check` returns 0.
   - `test_zensical_text_values_are_lowercased`: a small TOML sample. Text values and nav keys
     are lowercased; `repo_url`, page paths and keys are unchanged; `tomllib` parses it.
   - `test_docs_are_lowercase` (the guard): `check(ROOT) == []`, with the message listing the
     files.
6. **Existing tests that assert capitalized docs text** switch to the exact new lowercase text,
   not a case-insensitive match. The guard already enforces case, so exact text is the honest
   assertion. On `beta`:
   - `BetaChannelDocsTest.test_release_docs_describe_the_environments`: `"## Environments"`
     becomes `"## environments"`.
   - `BetaChannelDocsTest.test_release_docs_make_branch_protection_optional`:
     `assertNotIn("The rest of this step", ...)` would pass for nothing after the rewrite, so
     it becomes `"the rest of this step"`.

   After `docs/site-theme` merges (that branch's tests in `DocsSiteTest`):
   - `test_theme_uses_sidebar_and_the_custom_stylesheet`: the nav title list becomes
     lowercase.
   - `test_home_is_a_landing_page`: the exact tagline becomes lowercase.
   - `test_overview_opens_getting_started`: `# What is Factotum` becomes `# what is factotum`,
     and `## Next steps` becomes `## next steps`.

   The builder re-greps `tests/` for any other capitalized docs needle when the branch is
   cut. Needles that are code (`` `beta` ``, `RELEASE_TOKEN`, `does not trigger CI`, the
   `--version` output `Factotum`) stay.
7. **CI guard: the unit test only.** No `ci.yml` step, because CI already runs the suite, and
   `pages.yml` is not touched. The guard fails any PR that adds capitalized docs prose and
   names the file; the fix is to run the script.
8. **Commits (branch `docs/lowercase-docs` from `beta`; PR into `beta`, squash merged).**
   - `test(docs): pin the lowercase docs rules`: the 5 new tests. All fail because the script
     is missing.
   - `chore(docs): add a script that lowercases docs prose`: the script. The 4 unit tests pass;
     the guard still fails.
   - `test(docs): expect lowercase docs headings and nav titles`: the Decision 6 updates. They
     fail until the rewrite.
   - `docs: lowercase the docs and readme`: run the script with no hand edits mixed in, except
     wrapping any case-sensitive literal in backticks first. Everything passes.
   - `docs(style): add the lowercase docs rule`: `AGENTS.md`, `CONTRIBUTING.md` (written
     lowercase, so the guard stays green) and `docs/development.md` (the command, and the
     `scripts/` row).

   PR title `docs: lowercase the docs and readme`. Every type releases nothing.
9. **Sequencing.** This branch is cut from `beta` after `docs/site-theme` (with its landing
   and overview pages) merges, because the rewrite touches nearly every file that branch
   edits. It lands before `docs-beta-site`. That change's draft must use lowercase labels
   ("factotum beta", "beta docs") and test for `run workflow` in `docs/release.md`. Its new
   docs text will otherwise fail the guard, which is the intended signal.

## Risks / Trade-offs

- [Review noise: one commit of about 1,100 mechanical lines] → The rewrite commit holds only
  script output. The reviewer checks the script and its table tests, then skims the diff with
  `git diff --word-diff`, confirming each change is case-only. A case-only check:
  `git diff --word-diff=porcelain` lines where removed and added words differ only in case.
- [An acronym written in mixed case (iOS, OAuth, IPv6) gets lowercased] → Acceptable under the
  vibe. Add the word to `KEEP` if the user objects. None appear today.
- [A case-sensitive literal in prose without backticks] → Grep before the rewrite (Decision 1)
  and the manual site check. The rule tells writers to use code spans.
- [Indented code blocks would be lowercased] → None exist. The rule says to fence code, and the
  table tests pin that indented text is prose.
- [Conflicts with in-flight docs branches] → Land right after `docs/site-theme`. Any branch
  cut earlier reruns the script after rebasing; the guard tells it to.
- [CLI output and formula text still say "Factotum"] → Out of scope by the user's "no code".
  Noted as a follow-up for the user to decide.

## Migration Plan

Merge to `beta` (docs only, no release). The site picks it up at the next `beta` to `main`
promotion, or at the next `beta` docs build once `docs-beta-site` lands. Rollback is a revert
of the squash commit, which brings back the capitals, the script and the guard together.
