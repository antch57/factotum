# Design

## Context

See proposal.md (Why). Today:

- `Makefile` wraps `scripts/dev/sandbox`, which gives a throwaway `HOME` under
  `SANDBOX` (default `${TMPDIR:-/tmp}/factotum-dev`). It refuses the home folder, anything inside
  `~/.factotum` or `~/.claude`, and non-empty folders without its `.factotum-sandbox` marker.
- The real channel formulae (`factotum.rb`, `factotum-beta.rb`) live only in the `homebrew-tap`
  repository, not here. The release job rewrites them with `update_formula_text` and writes each
  `factotum@<version>.rb` with `versioned_formula_text` (both in `scripts/update_homebrew_formula.py`).
  It lays out `Formula/` and `Aliases/fct`, `Aliases/fct-beta`. Both functions always write a
  `https://github.com/<repo>/releases/download/v<v>/factotum-<v>.tar.gz` url.
- `scripts/package.py` `build()` tars the checkout's tracked files, read from disk (so uncommitted
  edits count), as `factotum-<VERSION>.tar.gz` plus a `.zip`.
- `version-switch` (in flight) adds `factotum use`. It installs from the hard-coded `antch57/tap` only
  when the target formula is missing. Otherwise it only runs `brew unlink` and `brew link`, by the
  plain formula name.
- On the user's machine, `antch57/tap` is tapped and `factotum-beta` is installed and linked from it.

## Goals / Non-Goals

**Goals:**
- Try `brew install`, the `fct` aliases, keg-only versions and every `factotum use` target against
  real Homebrew, from the working tree, offline from factotum's releases.
- Reuse the release code for the formula text, so the dev tap tests what ships.
- A teardown that removes exactly what the dev tap added.

**Non-Goals:**
- A separate Homebrew prefix. Bottles and dependencies (`python`) assume the real prefix. A fresh
  prefix would build from source and take far too long.
- Testing the release workflow or the tap pull request job (`--check-files`, `--verify`,
  `--superseded`).
- Changing `factotum use` to accept another tap. That would edit `factotum.py`, which
  `version-switch` owns.
- Stamping a distinct `VERSION` into each dev archive. `factotum --version` prints the checkout's
  `VERSION` for every dev formula. `factotum use` and `brew list --versions` show which one is linked.
- Setting aside or restoring the user's real factotum install automatically.

## Approaches

1. **A local tap in the sandbox folder, installed with the real brew (chosen).** Same formula names as
   the real tap, so `factotum use` finds every target already installed and never reaches
   `antch57/tap`. Cost: it shares the Homebrew prefix with the user's real install, hence the
   refusal and the receipt-based teardown.
2. **An isolated Homebrew prefix in the sandbox.** Fully isolated, but no bottles. `python` and `gh`
   would build from source, and it needs a full Homebrew clone. Too slow to be a dev loop.
3. **Renamed dev formulae (`factotum-dev`, ...).** No clash with the real install, but `factotum use`
   only knows `factotum`, `factotum-beta` and `factotum@<v>`, so the switch flow could not be tested.

## Decisions

- **Script.** `scripts/dev/tap`, executable Python with stdlib only, `[--dir DIR] [--clean]`. It loads
  `scripts/package.py` and `scripts/update_homebrew_formula.py` with `importlib` and edits neither.
  Python, not bash, because it calls those functions directly and reads JSON receipts. So no
  `bash -n` or CI change is needed, and `DevCiTest` stays as it is.
- **Folder guard.** The script first runs `scripts/dev/sandbox --dir DIR true`. That reuses the
  sandbox's guard and marker, and makes the sandbox if needed. On failure it exits with that code
  before any brew call. Everything it writes lives in `DIR/tap`: `repo/`, `releases/`, `dist/` and
  `cache/`.
- **Base formulae.** Two committed templates, `scripts/dev/formula/factotum.rb` and
  `factotum-beta.rb`, copied from the tap's channel formulae. Each has one `class`, `url`, `sha256`,
  `homepage` and one-line `conflicts_with`, which the release functions require, and a comment
  saying they mirror `homebrew-tap`. They are templates rather than a copy read from
  `$(brew --repository antch57/tap)`: that copy may be missing or stale (the user's has the old
  root layout).
- **Versions.** Fixed `0.0.1` (stable) and `0.0.2-beta.1` (beta). They cannot be confused with real
  releases, and they sort with beta above stable, as in the real tap.
- **Archive.** `package.build(DIR/tap/dist)` once. Copy the `.tar.gz` to
  `DIR/tap/releases/download/v<v>/factotum-<v>.tar.gz` for each version, and take its SHA-256.
  Homebrew strips the single top folder, so its `factotum-<VERSION>/` name does not matter.
- **Formula text.** `update_formula_text(template, v, sha, "factotum-dev/factotum")` for the channel
  formulae and `versioned_formula_text(...)` for `factotum@<v>.rb`. Then the single `url` line's
  `https://github.com/factotum-dev/factotum` prefix is replaced with `Path(DIR/tap).as_uri()`. The
  rewrite touches no other line; the homepage keeps the GitHub form.
- **Tap repo.** `git init`, then `git add -A` and one commit, with
  `-c user.name=factotum-dev -c user.email=dev@localhost -c commit.gpgsign=false`. It never uses the
  user's identity and never adds a remote. Then `brew tap factotum-dev/tap DIR/tap/repo`.
- **Brew environment.** Every call is an argv list to `shutil.which("brew")`, printed first. The
  script adds `HOMEBREW_NO_AUTO_UPDATE=1`, `HOMEBREW_NO_INSTALL_CLEANUP=1` and
  `HOMEBREW_CACHE=DIR/tap/cache`. The private cache avoids a stale checksum on reruns, because the
  same `file://` url gets a new archive. It goes away with `--clean`. If brew is missing, the script
  exits 1 naming Homebrew.
- **Install order.** `install factotum-dev/tap/factotum`, then `unlink factotum`, then
  `install factotum-dev/tap/factotum-beta`, then
  `install factotum-dev/tap/factotum@0.0.1 factotum-dev/tap/factotum@0.0.2-beta.1`. The channel
  formulae conflict, so stable is unlinked before beta installs, and beta ends linked, like the user's
  real setup. The script stops at the first failing brew call, exits 1, and says to run
  `make dev-tap-clean`.
- **Who owns a keg.** Read `$(brew --cellar)/<name>/*/INSTALL_RECEIPT.json` and its `source.tap`, for
  names that fully match `factotum`, `factotum-beta` or `factotum@<SEMVER>` (`SEMVER` comes from the
  imported formula module). A missing or unreadable receipt, or a null tap, counts as foreign. No brew
  output is parsed except `--cellar` and `tap`.
- **Refusal.** Any foreign keg means exit 1 with nothing changed. The script prints the keg names and
  `brew uninstall <names>` (it does not run it), and notes that the real formula installs again with
  `brew install antch57/tap/<name>`.
- **Clean.** For each dev-owned keg: `brew uninstall --force <name>`. Then `brew untap factotum-dev/tap`
  if `brew tap` lists it, then `rm -rf DIR/tap`, but only after the guard has passed. `make dev-tap`
  runs this first, so every build starts fresh.
- **Next steps.** On success, print: beta is linked, `factotum use`, `factotum use 0.0.1`,
  `factotum use stable`, `factotum use beta` (needs a checkout with `version-switch`),
  `factotum --version`, and `make dev-tap-clean`. Also: a `~/bin/factotum` earlier on `PATH` wins
  over brew's.
- **Make.** `dev-tap: scripts/dev/tap --dir "$(SANDBOX)"` and
  `dev-tap-clean: scripts/dev/tap --dir "$(SANDBOX)" --clean`, plus help lines and `.PHONY`.
- **Tests.** Three in `tests/test_dev.py` (`DevTapTest`), run with `sys.executable`. A `/bin/sh` brew
  stub first on `PATH` logs its argv and answers `--cellar` with a temp folder of fake receipts. It
  answers `tap` from a file and exits 0 otherwise. `HOME` is a temp folder.
  - Build: layout, keg-only, `file://` and sha, brew order.
  - Refusal: a foreign keg, plus a subTest where `--dir "$HOME"` is refused with an empty log.
  - Clean: only dev kegs, untap, folder gone.

  `MakefileTest` gains the two names in its help tuple and two `make -n` assertions.

## Risks / Trade-offs

- [Shares the real Homebrew prefix] → refusal while a foreign factotum keg exists. The teardown is
  driven by receipts, so only dev kegs are removed.
- [The user must uninstall their real brew factotum to test] → the refusal prints the exact uninstall
  and reinstall commands. Automatic set-aside is a non-goal; see the questions in the report.
- [Templates drift from `homebrew-tap`] → a comment in each template. The build test runs both
  release functions on them, so their structure stays valid. Content drift (dependencies, caveats)
  is accepted.
- [New untracked files are not in the archive] → `package.build` takes `git ls-files`, so a brand-new
  file shows up in the dev install only after `git add`. A deleted but unstaged tracked file makes
  the build fail. Covered in `docs/development.md`.
- [`make sandbox-reset` deletes the tap folder while brew still has it tapped] → the installed kegs
  keep working, and `make dev-tap-clean` still uninstalls and untaps, because the receipts and
  `brew tap` live in the prefix.
- [`factotum use <other version>` installs from the real `antch57/tap`] → the next-steps text names
  only the dev versions.
- **Assumptions about brew** (to confirm in the first manual run; the stub tests cannot):
  1. `brew tap <user>/<repo> <local path>` clones a local git repository.
  2. A formula `url` of `file:///...` downloads with the normal curl strategy, and checksums are
     checked.
  3. `conflicts_with` blocks an install only while the conflicting keg is linked, so installing beta
     after unlinking stable works.
  4. With `antch57/tap` and `factotum-dev/tap` both tapped, the plain-name `brew link`, `unlink` and
     `uninstall` act on the installed keg and do not fail as ambiguous.
  5. `INSTALL_RECEIPT.json` holds `source.tap` with the tap the keg came from.
  6. Installing by the full `factotum-dev/tap/<name>` resolves from the local tap even when the
     Homebrew API is on.

## Migration Plan

None. It adds dev-only tooling. Rolling back means reverting the `build(dev)` and `docs(dev)` commits;
run `make dev-tap-clean` first if a dev tap is installed.
