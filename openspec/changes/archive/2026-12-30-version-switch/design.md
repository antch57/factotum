# Design

## Context

See proposal.md (Why). Today `bin/factotum` execs `factotum.py`. In `factotum.py`, `main` routes the
subcommands (`setup`, `config`, `client`, ...) and launches any name not in `RESERVED` as a client. The
tap holds two channel formulae, `factotum` and `factotum-beta`, which are linked and conflict with each
other. It also holds one `factotum@<version>` per release with `keg_only :versioned_formula`. Those are
written by `versioned_formula_text` in `scripts/update_homebrew_formula.py` and never rewritten.
`docs/install.md` ("a specific version") already documents the manual `brew unlink` and
`brew link --force` steps.

## Goals / Non-Goals

**Goals:**
- One command that puts a chosen factotum formula on `PATH`, whether it is installed yet or not.
- One command that shows which formula is on `PATH`.
- A safe way back.

**Non-Goals:**
- Changing the formulae or the release workflow. Keg-only formulae cannot auto-link, and published ones
  are never rewritten.
- Remembering the previous formula in a state file. `stable` and `beta` are the named way back, so
  nothing is written anywhere: not under `~/.factotum`, not under `~/.claude`.
- Source-clone installs. `use` only drives Homebrew. A `~/bin/factotum` link earlier on `PATH` still
  wins; the docs say so.
- Uninstalling old versions or upgrading channel formulae.

## Approaches

1. **`factotum use` in `factotum.py` (chosen).**
   - For: small; testable with the repo's stub-on-`PATH` pattern (`LaunchTests.stub`); ships in the next
     release; `fct use` comes free.
   - Against: it runs from whichever formula is linked, and versions published before this change have no
     `use`.
   - Mitigation: print the exact brew commands back before every switch, and explain it in the docs.
2. **A tap external command (`brew factotum-use`, in the tap's `cmd/`).**
   - For: works whatever version is linked, because it lives in the tap, not in a formula.
   - Against: the release job's `--check-files` lets tap pull requests change only release files. So this
     needs a hand-made tap change, tested outside this repo.
   - Worth revisiting if the old-version gap bites.
3. **Docs only.** No code, but users keep typing two brew commands each way, which is what this change
   is meant to script.

## Decisions

- **Find the linked formula by the `bin/factotum` symlink.**
  - Take `os.path.realpath` of `$(brew --prefix)/bin/factotum`, find the `Cellar` segment by name, and
    take the segment after it.
  - Keep the result only if it is a factotum formula name from the installed list. Otherwise nothing is
    linked.
  - This works under both `/opt/homebrew` and `/usr/local`, with no parsing of `brew info`.
- **Installed formulae.**
  - Capture `brew list --formula` and split it on whitespace (it prints columns on a terminal).
  - Strip any tap prefix up to the last `/`.
  - Keep only names that fully match `factotum`, `factotum-beta` or `factotum@<SEMVER>`.
- **Version check.**
  - Copy the `SEMVER` pattern from `scripts/release_version.py` into `factotum.py` as a constant. The
    launcher does not import from `scripts/`.
  - Use `fullmatch` only. The formula name is built from the validated string.
- **Order for a version.**
  1. Install, if the formula is missing. A failure here changes nothing.
  2. Unlink the formula that is linked.
  3. `link --force` the target.
- **Order for `stable` and `beta`.**
  1. Unlink first. Installing or linking a channel formula while another factotum formula is linked hits
     `conflicts_with`.
  2. Then `link` the target, or `install` it, which also links it.
- **Rollback.**
  - If the target's link (or the channel install) fails after an unlink, link the previous formula again,
    with `--force` when it is versioned, and exit 1.
  - If the rollback fails too, print the manual brew command and stop. No retry loop.
- **Go-back hint.** Print it before the unlink, as `to go back: brew unlink <target> && brew link
  [--force] <previous>`. Unlinking removes the running launcher's path; the Python already loaded keeps
  running.
- **Calls.**
  - Run `subprocess.run([brew, ...])` with the absolute path from `shutil.which("brew")`, never through a
    shell.
  - Print each command first as `brew ...`.
  - The read-only calls (`--prefix`, `list --formula`) are captured with a short timeout.
  - `install`, `unlink` and `link` stream to the terminal, with no timeout.
- **Listing.** Print one name per line, with `* ` before the linked one and two spaces before the others.
  No colors.
- **Exit codes.** These follow `docs/reference/commands.md` "exit codes":
  - 0: done, or nothing to do.
  - 1: brew is missing, or a brew step failed.
  - 2: usage error (a bad target or extra arguments).
- **Routing.** Add `use` to `RESERVED`. `main` routes `args[0] == "use"` with at most one more argument
  next to the `setup` branch, before the client launch. The usage text names `use`.

## Risks / Trade-offs

- [Old versions lack `use`] → the go-back hint is printed before every switch, and the docs explain the
  manual commands.
- [A client folder already named `use`] → `factotum use` now runs the command instead of launching it.
  `setup` set this precedent. The folder is untouched. Covered by a docs note only.
- [brew is slow, runs `brew update`, or needs the network] → brew's own output streams through and there
  is no timeout.
- [Homebrew output changes] → only `--prefix` and `list --formula` are parsed, and both are parsed
  defensively. The tests use a stub `brew`, so the lead or the user should try one real switch after merge.

## Migration Plan

None. This adds a subcommand. Rolling back means reverting the `feat` commit. Users on old versions keep
the manual steps.
