## Context

The tap `antch57/homebrew-tap` holds two channel formulae at its root: `factotum.rb` (stable, now v0.1.0) and `factotum-beta.rb` (beta, now v0.2.0-beta.6), plus `Aliases/fct` (a symlink to the stable formula) and `README.md`. Each release rewrites one channel formula in place, so only the latest version per channel can be installed. There are 23 published releases (v0.0.1, v0.1.0, v0.1.0-beta.1..11, v0.1.1-beta.1..4, v0.2.0-beta.1..6). The user wants every stable and beta version installable by name, the formulae in one folder of the tap, and `fct` available on beta.

This change builds on tap-auto-merge (merged into `beta` as `b684cd7`, #66; archived in `48298c2`, #67). That change makes the `homebrew` job in `.github/workflows/release.yml` open, verify and squash-merge one tap pull request per release, never move a channel formula back, and close superseded tap pull requests. This change reuses that job and `scripts/update_homebrew_formula.py` (`update_formula_text`, `verify_formula_text`, `check_tap_files`, `formula_targets`, `superseded_branches`).

The Homebrew facts below come from the Homebrew docs and from the Homebrew source as read by research. No real `brew install` of a versioned tap formula was run here; the research group is checking that separately.

- Versioned formulae are named `<name>@<version>` and are keg-only by convention: https://docs.brew.sh/Versions
- `deprecate!` and `disable!` (`because: :versioned_formula`) are the tools for retiring a formula; automatic removal applies only in homebrew/core: https://docs.brew.sh/Deprecating-Disabling-and-Removing
- Class names come from `Formulary.class_s`: `factotum@0.2.0` → `FactotumAT020`, `factotum@0.2.0-beta.6` → `FactotumAT020Beta6`. The Versions doc's "no patch, no prerelease" rule is homebrew/core policy, not a loader limit.
- `Tap#formula_dir` uses the first of `Formula/`, `HomebrewFormula/` or the tap root that exists. Once `Formula/` exists, root `.rb` files are not read.
- Homebrew's sibling-version regex `/@[\d.]+(?=-full$|$)/` does not match beta names, so `brew info factotum` does not list beta versioned formulae as related versions. This is cosmetic only.
- The FormulaAudit/Conflicts cop wants versioned formulae to use `keg_only :versioned_formula` instead of `conflicts_with`.

## Goals / Non-Goals

**Goals:**

- All tap formulae live in `Formula/`, moved there by the job itself, with `brew upgrade factotum` and `brew upgrade factotum-beta` still working.
- Every published release, stable and beta, has an installable `factotum@<version>` formula.
- Each new release adds its versioned formula in the same tap pull request that updates the channel formula, and missing versions are backfilled automatically.
- A versioned formula, once on the tap's `main`, is never rewritten.
- `fct` is reachable on beta: `brew install antch57/tap/fct-beta`.
- The tap pull request is still verified byte for byte before the merge, including moved and versioned files.

**Non-Goals:**

- Changing the content of `factotum.rb` or `factotum-beta.rb`, or their `conflicts_with`.
- Making `brew install fct` mean beta. One alias maps to one formula, and it stays stable.
- Pruning, deprecating or disabling old versions (possible later with `deprecate! because: :versioned_formula`).
- Per-version isolation of `~/.factotum` state.
- Bottles, homebrew/core submission, `brew info` grouping for beta names.
- Editing the tap `README.md`. The job's file check forbids it, so the user makes that edit, or a later change does.

## Decisions

### 1. One flat `Formula/` folder

Every formula sits directly in `Formula/`: `Formula/factotum.rb`, `Formula/factotum-beta.rb`, `Formula/factotum@0.2.0.rb`, and any future formula. Aliases stay in `Aliases/`, as Homebrew expects.

- Alternative: a subfolder such as `Formula/factotum/`. homebrew-core shards its formulae this way, so Homebrew probably reads subfolders, but that was not checked for third-party taps. A flat folder is the simplest layout Homebrew reads, and it still leaves room for other formulae.
- Alternative: keep the root layout. Rejected: the user asked for a folder.

### 2. The job moves the formulae itself, once

A new step, "Move the formulas into Formula/", runs right after the tap checkout and has no `if:`. It runs `mkdir -p Formula`, then `git mv` each root `factotum.rb` and `factotum-beta.rb` into `Formula/` (each move guarded by `[ -f ... ]`), then `ln -sfn ../Formula/factotum.rb Aliases/fct` and `ln -sfn ../Formula/factotum-beta.rb Aliases/fct-beta`. On a tap that is already moved, it changes nothing. It replaces "Add the fct alias when missing".

- Every later step reads `homebrew-tap/Formula/...`. Target names stay bare (`factotum.rb`) for `--targets` and `--superseded`, and the workflow adds the `Formula/` prefix.
- The move, the alias change and the first versioned files land in one tap pull request, so `main` is never left with `Formula/` holding versioned files while the channel formulae sit, hidden, at the root.
- `brew upgrade` keeps working: Homebrew identifies a tap formula by tap and name, not by path. After `brew update`, `factotum` resolves to `Formula/factotum.rb`.
- If the first run after merge selects nothing (both lists empty), every later step is skipped and the move waits for the next release. Nothing breaks in the meantime.
- Alternative: a one-off manual move in the tap. Rejected: the user wants no manual tap step, and the merge step would reject the pull request's extra files.

### 3. The pull request step rebuilds from `main`

Today the step switches onto an existing `factotum/v<version>` branch with `git switch --track` while the working tree holds the updated formulae. With staged renames and new files, that switch fails when the branch already has them. The step instead stays on the checkout of `origin/main`, writes the versioned files, runs `git add -A Formula Aliases` (the `git mv` already staged the root deletions), and, when the remote branch exists, runs `git reset --soft` onto it before committing. The commit then fast-forwards the remote branch to exactly the freshly built tree. There is no force push. The skip check becomes the whole-tree `git diff --quiet origin/main HEAD`.

- This also fixes a latent issue: a rerun with a changed channel formula on an existing branch.
- The build must fetch the remote branch ref before the reset.

### 4. Checks stay whole across the move

The merge step:

- reads each base from `origin/main:Formula/<name>` when that exists, otherwise from `origin/main:<name>` (the root layout, first run only).
- builds the `--check-files` list from the `Formula/` targets, `Formula/factotum@<version>.rb` for each versioned file, and `Aliases/fct-beta` (`Aliases/fct` is always allowed). While main still has the root layout, it adds the root and `Formula/` paths of both channel formulae, because `gh pr diff --name-only` may list a rename by either name.
- verifies each target with `--verify` as before, against the base it read.
- requires a moved channel formula that is not a target (for example `factotum.rb` on a beta release) to equal main's root copy, checked with `cmp`. So a move cannot sneak in a content change.
- keeps the versioned checks (decision 7).

`check_tap_files` does not change. It compares names exactly, so passing `Formula/` paths is enough.

### 5. `fct` on beta: a `fct-beta` alias

Both channel formulae already install the `fct` command (`bin.install_symlink libexec/"bin/factotum" => "fct"`), so a beta install already puts `fct` on the `PATH`. What was missing was a short install name for beta. The tap gains `Aliases/fct-beta` → `../Formula/factotum-beta.rb`, so `brew install antch57/tap/fct-beta` installs beta.

- What has to give: `brew install antch57/tap/fct` keeps installing stable, because one alias name points at one formula. The two channel formulae still conflict, as now.
- Versioned formulae keep the `fct` symlink inside their keg, unlinked like `factotum`.
- Alternative: point `Aliases/fct` at beta. Rejected: it would silently switch stable users who installed by alias.

### 6. The `@` concern

The earlier failure was `factotum@beta`: repo `ee69761` added that formula, and `4cae46f` (#4) renamed it to `factotum-beta` because "Homebrew maps factotum@beta to class Factotum@beta, so the formula never loaded". The tap followed with #20 and #23. `Formulary.class_s` turns `@` into `AT` only when a digit follows. Every versioned name here has a digit after `@` (`factotum@0.2.0`, `factotum@0.2.0-beta.6`), which is the documented form, so the risk is low. A unit test pins the class names to Homebrew's rule.

- Fallback, only if the research install fails: hyphenated names such as `factotum-0.2.0` (class `Factotum020`). These are not keg-only by convention and not grouped as versions. The change would rename the generated files and the check list, and the design would otherwise stay the same.

### 7. Versioned formulae: generated, keg-only, written once, backfilled

- **Generation.** `versioned_formula_text(base, version, sha256, repository)` runs `update_formula_text`, swaps the single `class \w+ < Formula` line for the `class_s` name, and replaces the first `conflicts_with` line with `  keg_only :versioned_formula`, dropping any others. The base is `factotum-beta.rb` for a beta and `factotum.rb` otherwise, read with `git show` from the tap's `origin/main`. A base without `conflicts_with` or without exactly one class line raises `ValueError`.
- **Keg-only.** A versioned formula installs beside the channel formulae. Run it with `$(brew --prefix antch57/tap/factotum@X)/bin/factotum`, or with `brew unlink factotum && brew link --force factotum@X`.
- **Written once.** Selection skips any version already present in `homebrew-tap/Formula`. The write is a no-op on identical content and fails otherwise. The merge step fails if `origin/main:Formula/factotum@<version>.rb` already exists.
- **Backfill.** "Select versioned formulas to add" (`id: versioned`) runs after the move and before "Select formulas to update". It lists releases with `gh api --paginate` and `github.token`, drops drafts, and pipes `<tag> <digest>` lines to `--missing-versions "$VERSION" "$SHA256" --tap homebrew-tap/Formula`. The current release comes first, with its computed checksum. A missing digest warns and skips that release. A failed listing warns and still adds the current release.
- **Conditions.** Steps after "Select formulas to update" run when `steps.targets.outputs.list != '' || steps.versioned.outputs.list != ''`. Cleanup keeps `steps.targets.outputs.list != ''`.
- **Superseded.** `superseded_branches` is unchanged. A closed older pull request loses nothing, because backfill re-adds its version.

## Risks / Trade-offs

- [First run moves 2 files, adds 1 alias and about 23 versioned files in one pull request] → Each is verified before the merge. A failure leaves the pull request open for a rerun.
- [`gh pr diff --name-only` lists renames by an unexpected name] → Both names are allowed on the moving run only. The build tests the list, and the first real run shows the result.
- [A Homebrew client that has not run `brew update` still looks for root files] → `brew update` runs automatically before `brew install` and `brew upgrade`.
- [Backfilled bodies use today's channel formula] → Only the url, checksum, class and `keg_only` differ from the base.
- [Old versions share `~/.factotum` state with newer ones] → Documented, not solved here.
- [Not tried against a real `brew install`] → The research group is checking. After the first tap run, the lead tries `brew install antch57/tap/factotum@<version>` and `brew install antch57/tap/fct-beta` once.

## Migration Plan

1. Branch from `origin/beta` at `48298c2` or later. Merge into `beta`.
2. The next beta release's tap pull request moves both formulae into `Formula/`, repoints `Aliases/fct`, adds `Aliases/fct-beta` and backfills every versioned file. The job verifies and merges it.
3. Users run `brew update` (implicit in `brew upgrade`), and `factotum` and `factotum-beta` resolve to `Formula/`.
4. The user edits the tap `README.md` to mention `fct-beta`, `factotum@<version>` and the folder.
5. Rollback: revert this change. The tap keeps `Formula/`, which the old job cannot write (its paths are at the root), so a rollback also needs a manual move back in the tap, or a forward fix. Merged versioned files stay installable.

## Open Questions

None blocking. The user's answers are folded in: betas included, every version kept, automatic backfill from recorded digests, full version names, no cap, a flat `Formula/` folder, and `fct-beta` for beta.
