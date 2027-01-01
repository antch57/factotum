## Context

On `origin/beta` (f218e78) the repository name reaches its files through placeholders:

- `zensical.toml` holds `OWNER`/`REPO` in `site_url`, `repo_url`, `repo_name` and two social links,
  plus a comment saying the pages workflow replaces them.
- `scripts/docs_site.py` `prepare(channel, tree, owner, repo)` checks both names against
  `[A-Za-z0-9._-]+`, builds `stable_home = f"https://{owner}.github.io/{repo}/"` and replaces
  `OWNER|REPO` in one pass. `main()` requires `--owner` and `--repo`.
- `.github/workflows/pages.yml` passes `github.repository_owner` and
  `github.event.repository.name` as those flags.
- `.github/workflows/release.yml` uses `${{ github.repository_owner }}/homebrew-tap` four times.
- `scripts/branch-protection.sh`, a one-off ruleset setup never run by CI, requires `<owner>/<repo>`
  as `$1`; `ci.yml`, `release.yml` and `Makefile` syntax-check it with `bash -n`.
- `PackageTest.test_a_real_owner_name_is_not_hard_coded` and an `assertNotIn("antch57", ...)` in
  `test_sync_beta_workflow_runs_after_main_release_runs_only` forbid the real name.
- `docs/development.md` and `docs/release.md` show `<owner>/<repo>` and `o`/`r` examples.

The owner said factotum is `antch57/factotum`, not a template, and it is pre-release: remove the
fill-in, no compatibility, and keep only code factotum needs to work: one-off setup for a repo
goes.

## Goals / Non-Goals

**Goals:**

- Every tracked file that stands for this repository names `antch57/factotum` (or
  `antch57/homebrew-tap`) literally.
- `zensical build --clean --strict` works on the tracked tree with no preparation step, for the
  later docs-CI change.
- The two Pages channels keep their URLs, switcher, banner, `noindex` and edit links.

**Non-Goals:**

- Workspace path placeholders such as `<repo>` in `lead.md`, `factotum.py` and
  `docs/concepts/lead-and-roles.md`; they stand for the user's repos, not this one.
- The dev tap's `factotum-dev/factotum` repository and the `--repository` flag it uses.
- GitHub's run context for the running repository (`$GITHUB_REPOSITORY`, `github.repository`) in
  `release.yml`; it is not a placeholder, nothing fills it in, and it already resolves to
  `antch57/factotum`.
- The docs version dropdown, old tags' configs and the docs-CI build itself.

## Decisions

### 1. Literal values, no fill-in

`zensical.toml` gets `site_url = "https://antch57.github.io/factotum/"`,
`repo_url = "https://github.com/antch57/factotum"`, `repo_name = "antch57/factotum"` and the two
social links; the comment goes. `docs_site.py` gets one module constant
`STABLE_HOME = "https://antch57.github.io/factotum/"` (beta is `STABLE_HOME + "beta/"`), and
`prepare(channel, tree)` drops the owner/repo check and the substitution but keeps `set_value()` for
`site_name`, `site_url` and `edit_uri`, the `custom_dir` and `docs/beta` refusals, and the
template. Alternative considered: keep the flags with defaults. Rejected: the owner asked for the
arguments to be gone, and a default is still a template.

### 2. `--owner`/`--repo` are removed, not deprecated

argparse then rejects them (exit 2). Only `pages.yml` calls the helper, and it changes in the same
commit. No `!` in the commit title: the helper is an internal build script, and `refactor`
releases nothing; the owner confirmed no breaking-change marker while pre-release.

### 3. Release workflow: the tap only

`${{ github.repository_owner }}/homebrew-tap` becomes `antch57/homebrew-tap`. `$GITHUB_REPOSITORY`
and `github.repository` stay (non-goal above). `update_homebrew_formula.py` keeps `--repository`
because `scripts/dev/tap` passes `factotum-dev/factotum`; its help text changes from
`<owner>/<repo> of the release` to `GitHub repository of the release, such as antch57/factotum`.

### 4. `branch-protection.sh` is deleted

The owner's call: the repo holds only what factotum needs to work. The script set up rulesets once;
they are live on `antch57/factotum` and stay untouched. The deletion removes the script, its
`bash -n` entries in `ci.yml`, `release.yml` and `Makefile`, the `_branch_protection` helper and
the nine `test_branch_protection_*` tests, and the `## branch protection (optional)` section of
`docs/release.md`. What remains in the docs is a short `## branch rulesets` section: the four live
rulesets (`main`, `beta`, and the two deletion rulesets), the admin bypass, and `RELEASE_TOKEN`,
managed in the repository settings. Alternative considered: keep the script with a hard-coded
repo. Rejected by the owner. Archived changes that mention the script are history and stay.

### 5. Tests

Fewer tests, one per behavior:

- `DocsWorkflowTest.test_docs_site_prepares_each_channel` now expects the `antch57` URLs; this is
  the failing test that drives task 1. Its page fixture uses a non-placeholder text.
- `DocsWorkflowTest.test_pages_workflow_deploys_both_channels_in_one_artifact` asserts
  `pages.yml` has no `--owner`/`--repo`, and `zensical.toml` has no `OWNER`/`REPO`.
- One new check: `main(["--channel", "stable", "--tree", t, "--owner", "o", "--repo", "r"])`
  raises `SystemExit` with a non-zero code.
- Deleted: `test_docs_site_substitutes_owner_and_repo_in_one_pass`,
  `test_docs_site_refuses_unsafe_owner_or_repo`, `test_a_real_owner_name_is_not_hard_coded` and
  the sync-beta `assertNotIn("antch57", workflow)`.
- `PackageTest.test_old_release_flow_is_gone` adds `scripts/branch-protection.sh` to its
  must-not-exist list and its `ci.yml` `bash -n` needle drops the script;
  `test_release_docs_describe_promotion_resync_and_rulesets` drops its `branch-protection.sh`
  needle; `test_release_docs_make_branch_protection_optional` becomes
  `test_release_docs_describe_the_branch_rulesets` without the script and "never run
  automatically" needles.
- Fixtures: `FORMULA`/`VERSIONED_BASE` use `https://github.com/old/factotum` and the test that
  asserted no `OWNER` asserts no `old/factotum`; `DocsStyleTest` fixtures use
  `antch57/Factotum` (a capital kept on purpose so the "targets keep their case" check still
  means something).

### 6. Ordering with `docs-version-dropdown`

This change lands in `beta` first. `docs-version-dropdown` already plans to rebase onto it (its
`brief.md`, and design decision 10), and it adds no owner/repo arguments. Both deltas touch the
`docs-beta-site` spec (this one MODIFIES six requirements; the dropdown one MODIFIES or REMOVES
overlapping ones); whichever change archives second re-bases its delta on the updated living spec.
The `v0.1.0` tag's `OWNER`/`REPO` config is the dropdown change's concern (its decision 9), because
only that change builds old tags.

### 7. Commits

Four commits on `refactor/drop-owner-repo-placeholders` from `origin/beta`, tests-first within each:
`refactor(docs-site): ...`, `chore(repo): ...` (the deletion), `ci(release): ...`, then
`docs(release): ...`. None cuts a release, and none carries `!` or a `BREAKING CHANGE` footer.

## Risks / Trade-offs

- [The stable channel is built from `main`, which keeps `OWNER`/`REPO` until the next promotion]
  -> After this merges, a Pages run uses the new helper on `main`'s tree, so the stable header's
  repository link and the two social links read `https://github.com/OWNER/REPO` until `beta` is
  promoted. Site URL, switcher, banner and edit links come from the helper and are correct; the
  strict build passes. Accepted by the owner until the next promotion. A push to `main` before promotion
  runs `main`'s old helper with its flags, which still works on the `beta` tree (nothing to
  replace).
- [A fork would point its docs at `antch57`] -> Accepted: factotum is not templated.
- [Merge conflicts with `docs-version-dropdown`] -> Ordering in decision 6.
