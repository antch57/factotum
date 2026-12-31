# Design

## Context

See proposal.md for why. On `origin/beta` the guard decides shell calls in `factotum.py`:

- `program_words` strips assignments, shell keywords and wrappers (`sudo`, `env`, ...) and returns the program's basename plus its arguments. Past a wrapper it only looks for names in `KNOWN_PROGRAMS`, which is built from every key of `OUTWARD_VERBS`.
- `call_reason` then checks, in order: shells, `eval`, `git`, `gh`/`glab`, `aws`, `curl`/`wget`, `python -m` (recurses on the module), migrators (`MIGRATORS`, which holds `python`/`python3`), then `first in OUTWARD_VERBS.get(program, ())`.
- `OUTWARD_VERBS` has `"factotum": {"upgrade"}` and `"fct": {"upgrade"}` only.

So `fct-beta upgrade` and `factotum-beta upgrade` miss the table, and `python3 factotum.py upgrade` is seen as program `python3` with first plain word `factotum.py`, which matches nothing. The planner confirmed on an `origin/beta` snapshot that `shell_reason` returns `None` for all three, and for `./factotum.py upgrade` and `sudo python3 factotum.py upgrade`.

Homebrew installs only `factotum` and `fct` executables for both channels (`scripts/dev/formula/factotum-beta.rb`); `fct-beta` and `factotum-beta` are formula names. They can still be on PATH as a user's own link, so the names are added defensively.

## Goals / Non-Goals

**Goals:**

- Deny sub-agents (and ask the lead) for `fct-beta upgrade`, `factotum-beta upgrade` and `python`/`python3 [options] <path>/factotum.py upgrade`, also behind wrappers such as `sudo` or `env`.

**Non-Goals:**

- Any `--harness` form (the flag is being removed separately).
- Versioned names such as `factotum@1.2.3`: those formulas install a `factotum` executable, already covered.
- Interpreters other than `python`/`python3`, such as `python3.12` or `uv run`.
- Python options that take a separate value (`-W ignore`, `-X dev`): `VALUED` does not list them, so their value is read as the script. See the open question.

## Decisions

1. **Add the beta names to the table.** `OUTWARD_VERBS` gains `"factotum-beta": {"upgrade"}` and `"fct-beta": {"upgrade"}`. This reuses the existing rule and puts both in `KNOWN_PROGRAMS`, so `sudo fct-beta upgrade` (and `npx fct-beta upgrade` through the `JS_TOOLS` recursion) is caught too. Alternative: strip a `-beta` suffix in `call_reason`; rejected as more code for two names.
2. **Treat `factotum.py` as a program, and unwrap `python`/`python3 <script>`.** `OUTWARD_VERBS` gains `"factotum.py": {"upgrade"}`, which covers `./factotum.py upgrade` through `program_words`. In `call_reason`, right after the `python -m` branch and before the migrators check: when the program is `python`/`python3` and the basename of the first plain word is `factotum.py`, return `call_reason(["factotum.py"] + args[args.index(first) + 1:])`. Slicing `args` (not `plain`) keeps option words, which `plain_words` drops again. The reason reads `factotum.py upgrade`. Alternative: match `upgrade` anywhere in a python call's plain words; rejected because it would flag other scripts.
3. **Branch before the migrators check, returning early.** Placing it first means `python3 factotum.py migrate`, today a false positive ("a database migration"), stops being reported. Factotum has no `migrate` verb, so this is a correct side effect.
4. **One assertion per new form in the existing test.** `OutwardGuardTests.test_factotum_upgrade_needs_a_yes` already holds the `fct`/`factotum` cases and the `fct --version` pass; three `deny` assertions join it (`python3 -u /opt/factotum/factotum.py upgrade` covers a path and an option in one). The lead's `ask` path and wrappers are already covered for the shared rule.

## Risks / Trade-offs

- [`python3 factotum.py hook <client>` must keep passing; `write_launch_settings` builds the hook command as `python3 <path>/factotum.py hook <client>`] → the recursion yields first word `hook`, not `upgrade`; the planner confirmed `hook` and `--version` return `None`.
- [`python3 -W ignore factotum.py upgrade` still slips past] → named as a non-goal; one-line fix in `VALUED` if the lead wants it.
- [A link with another name still slips past] → inherent to a name-based guard; the Claude Code permission layer remains.

## Open Questions

- Whether to also add `-W` and `-X` to `VALUED` in this change or a later one (asked of the lead).
