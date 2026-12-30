## 1. Set up and check the baseline

- [x] 1.1 In the build worktree (from `origin/beta`, with #43 and #44 merged in), check that `openspec/specs/docs-site/spec.md` and `openspec/specs/release-automation/spec.md` exist. Then copy `openspec/changes/retire-stale-specs/` from the main checkout into it, including `.openspec.yaml`. Verify: `cat openspec/changes/retire-stale-specs/.openspec.yaml` shows `retire_capabilities: true`, and `git status` lists only that folder.
- [x] 1.2 Validate first: run `openspec validate retire-stale-specs --strict` and `openspec validate --specs --strict`. Verify: the change is valid and all 18 specs pass.
- [x] 1.3 Record the unit baseline: `python3 -m unittest discover -s tests` and `python3 scripts/package.py --check`. Verify: 236 tests OK and "metadata is consistent". No code changes, so these numbers must not move.

## 2. Retire obsolete specs

- [x] 2.1 Stage the six removal deltas (`specs/{board-layout,group-usage,self-update,open-threads,subagent-pane,release-automation}/spec.md`) along with `.openspec.yaml` and `proposal.md`. Read each Reason against beta: no code path, command or test still uses the retired behaviour (for example, by reading `main` in `factotum.py`: `main` has no `self-update` or `thread` command; this was read from the code, not run live). Commit `chore(openspec): retire obsolete specs`.

## 3. Rewrite specs to match the code

- [x] 3.1 Stage the `settings`, `claude-harness` and `claude-settings` deltas. Spot-check them against beta: `factotum config <client>` lists the nine keys with sources, `factotum --harness copilot config <client>` prints "invalid harness copilot from --harness: expected claude" and exits 1, and `factotum harness acme` exits 2. These were verified by reading `main` in `factotum.py` (`load_settings`, `resolve`) and the tests in `tests/test_core.py`, plus the spot checks that did run; live scratch-`HOME` probes were blocked by the guard (see design.md Risks). Verify: `openspec validate retire-stale-specs --strict` passes. Commit `docs(openspec): rewrite settings and claude specs to match the code`.
- [x] 3.2 Stage the `docs-site` delta and `design.md`. Verify: `python3 -m unittest tests.test_package` passes (123 OK; `DocsSiteTest` already asserts the landing page described in the delta). Commit `docs(openspec): bring docs-site spec up to date`.
- [x] 3.3 Stage `tasks.md` and `brief.md` with the 3.2 commit, or in `chore(openspec): add retire-stale-specs plan` if 3.2 has already been committed.

## 4. Workflow follow-up: archive

- [x] 4.1 Run `openspec archive retire-stale-specs -y`. Verify: the output says "Retiring" for each of the six specs, and `ls openspec/specs` no longer shows board-layout, group-usage, self-update, open-threads, subagent-pane or release-automation (12 specs remain).
- [x] 4.2 In `openspec/specs/docs-site/spec.md`, replace the Purpose wording about "a three-line terminal snippet" with the three numbered landing sections (a delta cannot change Purpose). Verify: `grep -n "snippet" openspec/specs/docs-site/spec.md` finds nothing.
- [x] 4.3 Run `openspec validate --specs --strict`, the unit suite and `package.py --check`. Verify: 12 specs pass, 236 tests OK, and metadata is consistent. Commit `chore(openspec): archive retire-stale-specs`.
- [x] 4.4 No user docs change, so there is no `docs(...)` commit for user docs: `docs/` and `README.md` are not touched. Verify: `git diff origin/beta --stat -- docs README.md` is empty.
