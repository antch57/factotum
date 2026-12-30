# Tasks

Branch `build/local-dev-env` from `origin/beta` (9506f7e or later); PR into `beta`, titled `build(dev): add a make-driven local dev environment`. One commit per section, tests first, never amend.

## 1. Fake claude (`build(dev): add a fake claude for launch previews`)

- [x] 1.1 Create `tests/test_dev.py` with a `FakeClaudeTest` class and write failing tests: `test_fake_claude_passes_the_version_check` (first `X.Y.Z` of `--version` is at least `MIN_CLAUDE`, loaded from `factotum.py` with `importlib.util.spec_from_file_location`; `FAKE_CLAUDE_VERSION=1.0.0` prints `1.0.0`), `test_fake_claude_prints_argv_and_settings` (`fake claude:`, `--model=sonnet` and the `--settings` file's `{"k": 1}`, exit 0), `test_fake_claude_logs_argv_as_json` (`FAKE_CLAUDE_LOG` file holds `["a", "b c"]`). Run the stub as `[sys.executable, path]`. Verify: `python3 -m unittest tests.test_dev` fails because `scripts/dev/fake-claude` is missing.
- [x] 1.2 Add `scripts/dev/fake-claude` (Python 3 stdlib, `#!/usr/bin/env python3`, mode 100755) per design.md, plus an `os.access(..., os.X_OK)` assert in the same class. Verify: `python3 -m unittest tests.test_dev` passes and `git ls-files -s scripts/dev/fake-claude` shows `100755` after staging; then commit.

## 2. Sandbox script (`build(dev): add a sandbox for trying fct without the real home`)

- [x] 2.1 Write failing tests in a `DevSandboxTest` class in `tests/test_dev.py`, each with fresh temp dirs, running `["bash", script, "--dir", sb, ...]` with `HOME` set to a temp "real home" and always a command (never a bare shell): `test_sandbox_leaves_the_real_home_alone`, `test_sandbox_creates_demo_once` (two runs of `true`), `test_sandbox_launch_reaches_the_fake_claude` (`fct demo`: exit 0, `fake claude:`, `--settings` path under `sb` compared with `os.path.realpath`), `test_sandbox_refuses_the_real_home`, `test_reset_refuses_a_foreign_folder`, `test_reset_rebuilds_a_sandbox`. Test `PATH`: the folder of `shutil.which("python3")` plus `/usr/bin:/bin`. Verify: they fail because `scripts/dev/sandbox` is missing.
- [x] 2.2 Add `scripts/dev/sandbox` (bash, `set -euo pipefail`, mode 100755) per design.md: marker, physical-path safety checks, `bin/` symlinks (fake `claude` always), `.zshrc`, `demo` via `factotum client --new demo </dev/null`, `exec env HOME=... PATH=...`. No `--real-claude`, no `readlink -f`/`realpath`. Add the `X_OK` assert. Verify: `python3 -m unittest tests.test_dev` passes, and by hand `bash scripts/dev/sandbox --dir "$(mktemp -d)/sb" fct demo` prints the fake argv; then commit.

## 3. CI syntax check (`ci(dev): syntax-check the dev sandbox script`)

- [x] 3.1 In `tests/test_package.py` `test_old_release_flow_is_gone`, append ` scripts/dev/sandbox` to the expected `bash -n` line (before `\n`), and add a `DevCiTest` test in `tests/test_dev.py` asserting the `ci.yml` `bash -n` line names `scripts/dev/sandbox`. Verify: both fail.
- [x] 3.2 Append ` scripts/dev/sandbox` to the `bash -n` line in `.github/workflows/ci.yml`. Verify: `python3 -m unittest discover -s tests` passes and `ruby -ryaml -e 'YAML.load_file(".github/workflows/ci.yml")'` exits 0; then commit.

## 4. Makefile front door (`build(dev): add a Makefile as the local dev front door`)

- [x] 4.1 Write failing tests in a `MakefileTest` class, all with `cwd=ROOT` and never a real `make check`, `make test` or sandbox target: `test_bare_make_lists_the_targets` (`make` names `check`, `test`, `lowercase`, `docs`, `sandbox`, `preview`, `sandbox-reset`; exit 0), `test_make_check_runs_every_ci_check` (each single-line `run:` command from `ci.yml` is in `make -n check`; the multi-line JSON step is matched by `json.loads`; `python3 scripts/lowercase_docs.py --check` too), `test_make_test_runs_one_module` (`make -n test T=tests.test_dev` has `python3 -m unittest tests.test_dev` and no `discover`), `test_make_drives_the_sandbox` (`make -n sandbox SANDBOX=/tmp/sb CMD="fct config demo"` has `scripts/dev/sandbox`, `--dir /tmp/sb` and `fct config demo`; `make -n preview` has `fct demo`; `make -n sandbox-reset` has `--reset`). Verify: they fail because there is no `Makefile`.
- [x] 4.2 Add the `Makefile` per the design.md target table (tabs, GNU make 3.81, `help` first, `.PHONY`, no `$(MAKE)` in `check`, `SANDBOX`/`CMD`/`CLIENT`/`T` variables, `docs` prints the `python3 -m venv ~/.venvs/zensical` / `pip install "zensical==0.1.8"` hint and exits 1 when `~/.venvs/zensical/bin/zensical` is missing). Verify: `python3 -m unittest tests.test_dev` passes, and by hand `make check` exits 0 in a git checkout and `make preview` prints the fake argv; then commit.

## 5. Docs (`docs(development): lead the dev docs with make targets`)

- [x] 5.1 In `docs/development.md`, open "developer commands" with the `make` targets table (before the raw commands, which stay as what `make` runs), and add a "local sandbox" section: `make sandbox`, `CMD=` quoting examples, `make preview`, `make sandbox-reset`, `SANDBOX=`, the fake claude with `FAKE_CLAUDE_VERSION`/`FAKE_CLAUDE_LOG`, that the sandbox never runs the real claude, `fct config demo` as the no-launch view, and a line that a scratch tap (`make dev-tap`) is planned. Add `Makefile` and `scripts/dev/` rows to the "how it is organized" table. In `CONTRIBUTING.md`, lead "set up and run the tests" and the checklist with `make check`. Verify: `python3 scripts/lowercase_docs.py` then `--check` exits 0; in `docs/development.md` `make check` appears before `python3 -m unittest`, and it contains `make sandbox`, `make preview` and `scripts/dev/fake-claude`; `CONTRIBUTING.md` contains `make check`; `python3 -m unittest discover -s tests` passes; then commit last.

## Workflow follow-up

- The lead will run the code review (`review` group) and the security review (`security` group) in parallel, once, before the pull request opens; Critical and Important findings are fixed first.
- Push, open the PR into `beta` and merge only with the user's yes.
- After merge, with every task ticked, archive on `chore/archive-local-dev-env` as one `chore(openspec): archive local-dev-env` commit and PR.
- Follow-up change, after `versioned-formulae` lands: `make dev-tap`, a scratch tap using the `Formula/` layout, backed by a script under `scripts/dev/`.
