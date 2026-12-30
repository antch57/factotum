# Design

## Context

See proposal.md, Why. Current state on `origin/beta` (77d98e8):

- `factotum.rb` (root) is the stable seed: `OWNER/REPO` placeholders, an all-zero sha256, and the same install, conflict, caveats and test lines as the tap copies.
- `.github/workflows/release.yml`, `homebrew` job, runs: "Select formulas to update" (`id: targets`), "Seed missing formulas" (`id: seed`), "Add the fct alias when missing" (`ln -s ../factotum.rb homebrew-tap/Aliases/fct`), "Update Homebrew formula" (loops `--formula "homebrew-tap/$target"`) and "Open Homebrew formula pull request" (`git add "${targets[@]}" Aliases/fct`). The last two read `TARGETS: ${{ steps.seed.outputs.list }}`.
- The seed step, per missing target: copies it from the repo if the repo has it; else a beta release prints `::error::` and exits 1; else (stable) prints `::warning::... skipping it` and leaves it out of `list`. Only `factotum.rb` exists in the repo, so in practice: missing `factotum.rb` is seeded, a missing beta formula fails a beta release and is skipped by a stable one.
- `antch57/homebrew-tap` `main` holds `factotum.rb`, `factotum-beta.rb` and `Aliases/fct` (a symlink, mode 120000). Its two formulas already have the `fct` link, `conflicts_with`, the caveats and the `fct --version` test.
- `scripts/package.py` has `ARCHIVE_EXCLUDED_TOP_LEVEL = {"Formula"}` and `ARCHIVE_EXCLUDED_FILES = {"factotum.rb"}`, both used only as filters in `tracked_files()`. No `Formula/` folder is tracked and no test names either constant.
- `tests/test_package.py` reads `ROOT / "factotum.rb"` in 13 places (listed in tasks.md).

## Verified: what happens on a missing tap formula without the seed step

Run against the `origin/beta` `scripts/update_homebrew_formula.py`:

1. `--formula <missing>/homebrew-tap/factotum.rb --version 0.2.1 --sha256 <64 hex> --repository acme/factotum` exits 1 with a Python traceback whose last line is `FileNotFoundError: [Errno 2] No such file or directory: '.../homebrew-tap/factotum.rb'`. It does not succeed silently, and the last line names the missing file. The "Update Homebrew formula" step runs under `bash -e`, so the job fails before the pull request step.
2. `--targets 0.2.1 --beta-formula <missing>` prints `factotum.rb` and `factotum-beta.rb`, exit 0. With the seed step gone, step 1 would then fail on the missing beta formula: a stable release would be blocked, which today's seed step prevents.
3. `--targets 0.2.1-beta.1 --beta-formula <missing>` prints `factotum-beta.rb`, exit 0; the update then fails as in 1.

Result: the update script already fails non-zero and names the file, so no guard is added for a missing formula (cases 1 and 3). The stable-release-skips-missing-beta rule exists today and would be lost (case 2), so it keeps the smallest guard (Decision 2).

## Goals / Non-Goals

**Goals:**
- No formula and no "seed" step or wording left in this repository, and no new workflow step in its place.
- A missing tap formula never succeeds silently, and a missing tap `factotum-beta.rb` still cannot block a stable release.
- The update script's behaviors stay tested, with the least new test code.

**Non-Goals:**
- Changing `formula_targets()`, the `--formula` update path, channel routing or the tap pull request step.
- Checking the live formulas' shape from this repository (no fetch of the tap in tests or CI).
- The `zensical.toml` `OWNER/REPO` values: a deliberate template that `scripts/docs_site.py` fills in.

## Decisions

### Decision 1: Remove the seed step outright

Delete the "Seed missing formulas" step. Change `steps.seed.outputs.list` to `steps.targets.outputs.list` in "Update Homebrew formula" and "Open Homebrew formula pull request". The "Select formulas to update" comment becomes `# Chosen once: a stable release leaves a newer beta formula alone.`

A missing formula then fails in "Update Homebrew formula" (Verified, 1 and 3). That message is a traceback, not a `::error::` annotation, but its last line names the file, which the lead set as the bar for adding nothing.

Alternatives:
- *Replace it with a check step.* Rejected: the user does not want a step like it, and the update already fails clearly.
- *A two-line `parser.error(f"{formula} does not exist")` in the `--formula` path.* Friendlier text, but not needed by the bar above; left out to keep the change minimal.

### Decision 2: Keep the stable skip, in the script

In `main()`, `--targets` path, after `formula_targets()`:

```python
targets = formula_targets(args.targets, beta_version)
if beta is not None and not beta.is_file() and "factotum.rb" in targets:
    targets.remove("factotum-beta.rb")
    print(f"{beta} is missing; skipping factotum-beta.rb", file=sys.stderr)
print("\n".join(targets))
```

(add `import sys`). `"factotum.rb" in targets` holds only for a stable version, so a beta release with a missing beta formula still targets it and fails in the update. The note goes to stderr because stdout is the target list; Actions shows it in the step log as plain text, not as a `::warning::` annotation (today it is one). `formula_targets()` is untouched, so its tests and the "A stable version targets both formulas" scenario stay true.

Alternatives:
- *Drop the skip.* Smallest diff, but a missing tap `factotum-beta.rb` would then block every stable release, a behavior change the user did not ask for.
- *Skip in the workflow (a `[ -f ]` filter in the targets step).* Puts shell logic back in the workflow, the thing being removed.

### Decision 3: Keep the `fct` alias step

`ln -s ../factotum.rb homebrew-tap/Aliases/fct` is a relative link inside the tap to the tap's own `factotum.rb`; it never read the seed. The tap already has the link, so the step is a no-op today and repairs it if deleted. The user asked to keep it. The `git add "${targets[@]}" Aliases/fct` line stays.

### Decision 4: Tests: one inline fixture, delete shape-only tests

Add one module constant `FORMULA` in `tests/test_package.py`: the minimal text `update_formula_text` and `formula_version` need, with placeholders so the existing asserts still mean something:

```python
FORMULA = """class Factotum < Formula
  homepage "https://github.com/OWNER/REPO"
  url "https://github.com/OWNER/REPO/releases/download/v0.0.0/factotum-0.0.0.tar.gz"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"
end
"""
```

It replaces `(ROOT / "factotum.rb").read_text()` in the four script tests. Per test:

| test | action | why |
|---|---|---|
| `test_store_readiness_metadata` | drop the `license "MIT"` line | `LICENSE` and `plugin.json` still checked |
| `test_build_contains_installable_source_files` | drop the `factotum.rb` assert | file no longer tracked |
| `test_homebrew_formula_is_a_valid_release_scaffold` | delete | seed shape only |
| `test_homebrew_formula_test_checks_the_version_output` | delete | seed shape only |
| `test_a_real_owner_name_is_not_hard_coded` | drop `factotum.rb` from the list | the other three files stay checked |
| `test_homebrew_formula_links_factotum_and_the_fct_alias` | delete | seed shape only |
| `test_the_beta_formula_lives_only_in_the_tap` | rename to `test_the_tap_owns_every_formula`; assert `sorted(ROOT.glob("*.rb")) == []` | a glob, so it also works on an exported tree |
| `test_seed_formula_links_both_commands` | delete | seed shape only |
| `test_seed_formula_declares_its_conflict` | delete | seed shape only |
| `test_seed_formula_test_compares_fct_with_factotum` | delete | seed shape only |
| `test_formula_names_load_in_homebrew` | drop the file read and the `factotum@beta.rb` check | the class-name rule stays |
| `test_homebrew_formula_update_rewrites_release_url_and_checksum`, `test_formula_version_reads_the_url`, `test_homebrew_formula_update_accepts_beta_versions` | use `FORMULA` | unchanged behavior |
| `test_formula_targets_cli_guards_the_beta_formula` | use `FORMULA`; the missing-file case expects `factotum.rb\n` and the skip note on stderr; add a beta version with a missing file expecting `factotum-beta.rb\n` | Decision 2 |
| new `test_formula_update_fails_on_a_missing_formula` | `--formula` on a missing path exits non-zero and stderr contains the path | pins Verified 1, which Decision 1 relies on |
| `test_homebrew_job_routes_formulas_by_channel` | drop the `cp "$target"` assert; assert no `cp "$target"`, no `seed` (any case), and `TARGETS: ${{ steps.targets.outputs.list }}` twice after the alias step | Decision 1 |
| `test_seed_step_requires_a_tap_copy_or_a_seed` | delete | the step is gone |

Dropped on purpose: the formula's deps, install links, `conflicts_with`, caveats and test block. They live only in the tap; a repo test of a copy would recreate the seed.

Net: 254 tests become 248 (7 deleted, 1 added).

Alternative: a `tests/fixtures/factotum.rb` file. Rejected: it is the placeholder again, under another path.

### Decision 5: Commit types and order

`chore` for the file removal (tests change with it, as the archived `move-beta-formula-to-tap` change did) and for the `package.py` cleanup; `ci` for the script guard and the workflow, the guard first so no commit loses the stable skip; `docs` last. No `fix` or `feat`, so nothing is released.

## Risks / Trade-offs

- [A missing formula now fails with a traceback, not an `::error::` annotation] → accepted; the last line names the file. Decision 1 notes the two-line alternative.
- [The stable skip note is a plain log line, not a `::warning::` annotation] → assumed acceptable; it is visible in the "Select formulas to update" log.
- [Someone deletes `factotum.rb` from the tap] → the job fails instead of quietly restoring a placeholder. Restore it in the tap by hand.
- [Formula shape is no longer unit-tested in this repo] → accepted. The tap's own `test do` block runs under `brew test`.

## Migration Plan

Nothing to migrate: the tap already holds both formulas and the alias. Rollback is a revert of the change's commits.

## Open Questions

(none; the user approved the scope)
