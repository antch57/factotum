# Tasks

Branch: `fix/guard-python-valued-options` from a fetched `beta`; the pull request targets `beta` and is squash merged.

## 1. Read python calls by Python's option rules

- [x] 1.1 Test first: in `tests/test_core.py`, add assertions to `OutwardGuardTests.test_factotum_upgrade_needs_a_yes` (sub-agent, the default of `decide`): `deny` for `python3 -W ignore /opt/factotum/factotum.py upgrade`, `python3 -X dev /opt/factotum/factotum.py upgrade`, `python3 -BW ignore /opt/factotum/factotum.py upgrade`, `python3 -R /opt/factotum/factotum.py upgrade`, `python3.13t /opt/factotum/factotum.py upgrade` and `python3 -X factotum.py factotum.py upgrade`; `assertIsNone` for `python3 -W ignore /opt/factotum/factotum.py --version`. Verify `python3 -m unittest tests.test_core.OutwardGuardTests.test_factotum_upgrade_needs_a_yes` fails on the first new assertion with `None != 'deny'`.
- [x] 1.2 In `factotum.py`, add the helper next to `plain_words` (design.md, Decision 2) and in `call_reason` widen the interpreter regex to `python(3(\.\d+)?t?)?` and replace `args[args.index(first) + 1:]` in the `factotum.py` branch with the slice after the helper's index; leave the `-m` branch, `VALUED` and `plain_words` unchanged. Verify the test from 1.1 passes and `make check` passes with 337 tests.
- [x] 1.3 Commit as `fix(guard): read python options before the factotum.py script`. Verify `git log -1 --format=%s` shows that title and `git status --short` shows no `openspec/` file staged.

No docs task: `docs/concepts/outward-guard.md` and `docs/reference/commands.md` name only `fct upgrade` style forms and stay true.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge, with every task ticked, archive on its own `chore/archive-guard-python-valued-options` branch and pull request, as one `chore(openspec): archive guard-python-valued-options` commit.
