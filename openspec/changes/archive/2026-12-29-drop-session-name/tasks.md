# Tasks

Read `brief.md` first. Tests first: change the test, run it, see it fail for the right reason, then make it pass. One commit per task, message as given.

## 1. Groundwork

- [x] 1.1 Branch `fix/drop-session-name` from a freshly pulled `beta` (it must hold `openspec/specs/claude-look/spec.md`) and record the baseline in a git checkout with `python3 -m unittest discover -s tests` (261 tests, OK on `ed08433`). No commit.

## 2. Stop naming the session

- [x] 2.1 Tests first, in `LaunchTests` of `tests/test_core.py` (spec claude-look "The launch names no session", "One switch turns every look piece off"):
  - Rename `test_session_is_named_for_the_client_fresh_or_continued` to `test_session_is_not_named_fresh_or_continued`; keep the `--continue` assertion and replace the `--name` one with `assertNotIn("--name", argv)` and no argument starting `factotum:`.
  - In `test_look_is_off_with_visuals_false_or_no_color_and_on_otherwise` set `full = (list(self.PIECES), ["--plugin-dir"])`. Keep `look_pieces()` scanning for both `--plugin-dir` and `--name`, so every case asserts `--name` is absent; update its docstring.
  - Run `python3 -m unittest tests.test_core.LaunchTests`; both fail because `--name` is still passed. Then delete `argv += ["--name", "factotum:" + client]` in `claude_launch()` in `factotum.py`, leaving the `if visuals_on(client):` block with `--plugin-dir` only.
  - Verify: `grep -n '"--name"' factotum.py` finds nothing; `python3 -m unittest discover -s tests` passes. Commit `fix(launch): stop naming the session factotum:<client>`.

## 3. Verification

- [x] 3.1 Run `python3 -m unittest discover -s tests`, `python3 scripts/package.py --check` and `python3 scripts/lowercase_docs.py --check`; all pass with 261 tests (one renamed, none added or removed).
- [ ] 3.2 Manual check: run `fct <client>`; the prompt box shows no `factotum:<client>`, and the status line (badge, connectors, plan row) looks exactly as before. Record what you saw in the PR summary (no commit).

## 4. Docs

- [x] 4.1 Remove the `--name` mentions: `DESIGN.md` (line ~85, "and `--name factotum:<client>`"), `docs/supported-harnesses.md` (the launch line ~42 and the `--name` table row ~55), `docs/reference/commands.md` (~42) and `docs/reference/settings.md` (the `visuals` row ~31: "and the session name `factotum:<client>`" and "and name"). Leave every plan-row and progress-bar mention as it is. Run `python3 scripts/lowercase_docs.py`, then `--check`; `grep -rn -- "--name\|factotum:<client>\|session name" DESIGN.md README.md docs` finds nothing. Leave `CHANGELOG.md` alone. Commit `docs(launch): drop the session name from the launch docs`.

## Workflow follow-up

- Push and open the PR into `beta` only after the user's yes.
- The lead will run the local code review (`review` group) and security review (`security` group) in parallel, once, before the pull request opens; fix Critical and Important findings.
- After merge, with every box ticked, archive on its own `chore/archive-drop-session-name` branch and PR as one `chore(openspec): archive drop-session-name` commit.
