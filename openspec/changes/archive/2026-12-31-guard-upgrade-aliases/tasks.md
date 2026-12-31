# Tasks

Branch: `fix/guard-upgrade-aliases` from `beta`; the pull request targets `beta` and is squash merged.

## 1. Guard the upgrade aliases

- [x] 1.1 Test first: in `tests/test_core.py`, add three `deny` assertions to `OutwardGuardTests.test_factotum_upgrade_needs_a_yes` for `fct-beta upgrade`, `factotum-beta upgrade` and `python3 -u /opt/factotum/factotum.py upgrade` (sub-agent, the default of `decide`). Verify `python3 -m unittest tests.test_core.OutwardGuardTests.test_factotum_upgrade_needs_a_yes` fails on the first new assertion with `None != 'deny'`.
- [x] 1.2 In `factotum.py`, add `"factotum-beta"`, `"fct-beta"` and `"factotum.py"` with `{"upgrade"}` to `OUTWARD_VERBS`, and in `call_reason`, right after the `python -m` branch and before the `MIGRATORS` check, return `call_reason(["factotum.py"] + args[args.index(first) + 1:])` when the program is `python`/`python3` and `first.rsplit("/", 1)[-1] == "factotum.py"`. Verify the test from 1.1 passes and `make check` passes with 337 tests.
- [x] 1.3 Commit as `fix(guard): deny upgrade through beta names and factotum.py`. Verify `git log -1 --format=%s` shows that title and `git status --short` shows no `openspec/` file staged.

No docs task: `docs/reference/commands.md` says the guard "asks for the common forms" of an upgrade and `docs/concepts/outward-guard.md` lists `fct upgrade` as an example; both stay true.
- [x] 1.4 Security finding: `call_reason` matches interpreters with `re.fullmatch(r"python(3(\.\d+)?)?", program)` so `python3.12 .../factotum.py upgrade` and `python3.11 -m factotum upgrade` are denied; two assertions added to `test_factotum_upgrade_needs_a_yes`. Committed as `fix(guard): match versioned python interpreters`.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge, with every task ticked, archive on its own `chore/archive-guard-upgrade-aliases` branch and pull request, as one `chore(openspec): archive guard-upgrade-aliases` commit.
