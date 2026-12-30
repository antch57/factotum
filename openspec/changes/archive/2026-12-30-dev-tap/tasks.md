# Tasks

Branch: `build/dev-tap` from `beta`, with the pull request into `beta`. Neither commit releases
anything (`build` and `docs`). Do not edit `factotum.py`, `tests/test_core.py`,
`tests/test_package.py`, `docs/install.md`, `docs/reference/commands.md`, `README.md`,
`.github/workflows/*` or `scripts/update_homebrew_formula.py`. Other changes own them.

## 1. The dev tap (`build(dev): add make dev-tap for a local homebrew tap`)

- [x] 1.1 Write the failing tests in `tests/test_dev.py`. Add a new `class DevTapTest(unittest.TestCase)`
  before `DevCiTest`, and add `TAP = ROOT / "scripts" / "dev" / "tap"` next to `SANDBOX`.
  - Helpers:
    - `setUp` makes a temp `self.tmp` with `home/`, `stub/`, `cellar/` and the sandbox folder `self.sb`.
    - `brew_stub()` writes a `/bin/sh` script `stub/brew`. It appends `"$*"` to `stub/log` and answers
      `--cellar` with the `cellar/` path. It answers `tap` (no other argument) by printing `stub/taps`
      if that exists. Otherwise it exits 0.
    - `keg(name, tap)` writes `cellar/<name>/1/INSTALL_RECEIPT.json` as `{"source": {"tap": tap}}`.
    - `run_tap(*args, directory=None)` runs `[sys.executable, str(TAP), "--dir", dir, *args]` with
      `env={"HOME": home, "PATH": "<stub>:<dirname of sys.executable>:/usr/bin:/bin"}`.
  - Tests (spec "dev-environment"):
    - `test_dev_tap_builds_the_tap_and_installs_it`: exit 0.
      - The layout and alias links match "The layout is written".
      - Both versioned files hold `keg_only :versioned_formula` and no `conflicts_with`.
      - Each `url` is `file://` with a matching SHA-256, using `urllib.parse.urlparse` and `hashlib`.
      - The log order matches "Brew is called in order", and no line holds `antch57/tap`.
    - `test_dev_tap_refuses_a_foreign_keg`: with `keg("factotum-beta", "antch57/tap")`, the exit is
      non-zero, stderr holds `factotum-beta` and `brew uninstall`, the log has no `tap `, `install` or
      `unlink` line, and `self.sb / "tap"` does not exist.
      - Add a subTest: `--dir` set to `home` holding one file exits non-zero, with an empty log and
        the same single file.
    - `test_dev_tap_clean_removes_only_its_kegs`: set up `keg("factotum@0.0.1", "factotum-dev/tap")`,
      `keg("factotum", "antch57/tap")`, `stub/taps` holding `factotum-dev/tap`, and a pre-made
      `self.sb/tap/` (after a first `scripts/dev/sandbox --dir` run so the marker exists).
      - `--clean` exits 0.
      - Exactly one log line starts with `uninstall`, and it names `factotum@0.0.1`.
      - The log has `untap factotum-dev/tap`, and `self.sb / "tap"` is gone.
  - In `MakefileTest`:
    - add `"dev-tap", "dev-tap-clean"` to the tuple in `test_bare_make_lists_the_targets`
    - in `test_make_drives_the_sandbox`, assert `make -n dev-tap SANDBOX=/tmp/sb` holds
      `scripts/dev/tap` and `--dir "/tmp/sb"`, and `make -n dev-tap-clean` holds `--clean`
  - Verify: `python3 -m unittest tests.test_dev` fails in the new tests and the two Makefile tests,
    because `scripts/dev/tap` and the targets are missing (not from a typo).
- [x] 1.2 Add `scripts/dev/formula/factotum.rb` and `scripts/dev/formula/factotum-beta.rb`
  (design.md "Base formulae").
  - Use the tap's channel formula text: class `Factotum` / `FactotumBeta`, each `conflicts_with` the
    other on one line, `depends_on "gh"`, `"git"`, `:macos`, `"python"`, and the `install`,
    `caveats` and `test` blocks.
  - Add a top comment saying they mirror `homebrew-tap` and are for `make dev-tap` only.
  - Verify: `python3 -c` loading `scripts/update_homebrew_formula.py` runs `update_formula_text` and
    `versioned_formula_text` on both without an error.
- [x] 1.3 Add the executable `scripts/dev/tap` (`chmod +x`, `#!/usr/bin/env python3`, stdlib only),
  following design.md "Decisions":
  - the guard through `scripts/dev/sandbox --dir DIR true`
  - foreign-keg refusal by install receipts
  - clean first
  - `package.build`, per-version copies and SHA-256
  - formula text from the imported release functions, then the `file://` url rewrite
  - the `Formula/` and `Aliases/` layout, and a throwaway git commit with fixed identity flags
  - brew calls as argv lists with `HOMEBREW_NO_AUTO_UPDATE=1`, `HOMEBREW_NO_INSTALL_CLEANUP=1`
    and `HOMEBREW_CACHE=DIR/tap/cache`, in the specified order
  - `--clean`, and the next-steps text
  - Missing `brew` exits 1 naming Homebrew.
  - Verify: `python3 -m unittest tests.test_dev.DevTapTest` passes.
- [x] 1.4 In `Makefile`:
  - add `dev-tap` and `dev-tap-clean` to `.PHONY`
  - add two help lines (`make dev-tap` builds and installs a local tap from the working tree;
    `make dev-tap-clean` removes it)
  - add the targets `dev-tap:` running `scripts/dev/tap --dir "$(SANDBOX)"` and `dev-tap-clean:`
    running `scripts/dev/tap --dir "$(SANDBOX)" --clean`
  - Verify: `make` lists both targets, and `python3 -m unittest tests.test_dev` passes.
- [x] 1.5 Run `make check`, then commit as `build(dev): add make dev-tap for a local homebrew tap`.
  Verify: `make check` passes, with 313 tests (the baseline 310 plus 3).

## 2. Docs (`docs(dev): document make dev-tap`)

This is the last commit of the change.

- [x] 2.1 Update `docs/development.md`:
  - add the two targets to the "developer commands" table
  - replace the sentence "a scratch tap (`make dev-tap`) ... is planned but does not exist yet." with a
    short "local tap" section that covers:
    - what `make dev-tap` builds: `factotum-dev/tap` in `$SANDBOX/tap`, versions `0.0.1` and
      `0.0.2-beta.1`, beta linked at the end
    - that it uses your real `brew`, and refuses while a factotum from another tap is installed (it
      prints the uninstall and reinstall commands)
    - the commands to try (`factotum use`, `factotum use 0.0.1`, `factotum use beta`; `use` needs
      `version-switch`)
    - that only tracked files are packaged (`git add` new files first)
    - `make dev-tap-clean`
  - update the "how it is organized" rows for `Makefile` and `scripts/dev/` to name the tap
  - Verify: spec scenario "The docs name the dev tap" holds:
    `grep -c "make dev-tap-clean\|factotum-dev/tap" docs/development.md` is non-zero, and
    `grep "planned but does not exist yet" docs/development.md` finds nothing.
- [x] 2.2 Run `python3 scripts/lowercase_docs.py`, then `python3 scripts/lowercase_docs.py --check` and
  `make check`, then commit as `docs(dev): document make dev-tap`. Verify: all pass.

## 3. Verify

- [x] 3.1 Check the branch:
  - `make check` passes in a git checkout, with 313 tests
  - `openspec validate dev-tap --strict` passes
  - `git log beta..HEAD --format=%s` shows exactly the two commit titles above
  - `git diff --name-only beta..HEAD` names only `Makefile`, `scripts/dev/tap`,
    `scripts/dev/formula/factotum.rb`, `scripts/dev/formula/factotum-beta.rb`, `tests/test_dev.py`
    and `docs/development.md`

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens, and
  fix the Critical and Important findings.
- Manual check by the user, not by agents (it changes the real Homebrew prefix):
  - `brew uninstall factotum factotum-beta` (the real ones)
  - `make dev-tap`, `factotum use`, `factotum use 0.0.1`, `factotum use beta`, `make dev-tap-clean`
  - `brew install antch57/tap/factotum-beta`
  - This confirms the brew assumptions in design.md. `factotum use` needs a checkout with
    `version-switch`.
- Push `build/dev-tap` and open the pull request into `beta`, titled
  `build(dev): add make dev-tap for a local homebrew tap`, only after the user's yes.
- After merge, with every task ticked, archive on `chore/archive-dev-tap` as one
  `chore(openspec): archive dev-tap` commit.
