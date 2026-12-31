# Design

## Context

See proposal.md - Why. On `origin/beta` (ef35a4c), `call_reason` in `factotum.py` computes `plain = plain_words(args)` once for every program, using the shared `VALUED` table (options of git, gh, aws, kubectl and others). Its Python branch is:

- `is_python = re.fullmatch(r"python(3(\.\d+)?)?", program)`;
- `-m` anywhere in the arguments: recurse on the words after the first `-m`;
- `first.rsplit("/", 1)[-1] == "factotum.py"`: recurse on `["factotum.py"] + args[args.index(first) + 1:]`.

Checked on ef35a4c with `shell_reason`: `python3 -W ignore factotum.py upgrade`, `python3 -X dev ...`, `python3 -R ...`, `python3 -BW ignore ...`, `python3 --check-hash-based-pycs always ...`, `python3.13t factotum.py upgrade` and `python3 -X factotum.py factotum.py upgrade` all return `None`. Already caught today: `python3 -Wignore factotum.py upgrade`, `python3 -c 'print(1)' factotum.py upgrade` (a false deny), and `env python3.13t -W ignore factotum.py upgrade` (the wrapper scan in `program_words` jumps to the first known program, `factotum.py`). `yarn -W add left-pad` gives `yarn add`.

Python 3.12 accepts `-BW ignore` and `-BX dev`: in a cluster, the first letter that takes a value takes the rest of the word, or the next word if nothing is attached (CPython getopt string `bBc:dEhiIJm:OPqRsStuvVW:xX:`).

## Goals / Non-Goals

**Goals:**

- Find the script of an interpreter call by Python's option rules and slice by position.
- Recognize `python3t` and `python3.Nt`.

**Non-Goals:**

- Any change to `VALUED`, `plain_words`, `program_words`, `git_reason` (which has the same `args.index(sub)` pattern) or other programs.
- Changing the `python -m` branch (so `-mfoo` attached stays as today).
- Inspecting `-c` code strings.
- Any `--harness` form (being removed separately).
- New test methods; assertions go in the existing test.

## Decisions

1. **A Python-only option walk, not `-W`/`-X` in `VALUED`.** `VALUED` is shared by every program. `yarn -W` is a boolean (ignore workspace root check), so a global `-W` would make `yarn -W add left-pad` read `left-pad` as the subcommand and pass. Python's `-R` is a boolean, but `VALUED` lists `-R` for another tool, which is why `python3 -R factotum.py upgrade` slips today. A Python-specific walk fixes both without touching other programs.
2. **The walk.** A small helper next to `plain_words` (suggested name `python_script(args)`) returns the index of the script word, or `None`:
   - a short option word (`-` then letters) is scanned letter by letter; the first of `c`, `m`, `W`, `X` takes the rest of the word if any (`-Wignore`), otherwise the next word (`-W ignore`, `-BW ignore`);
   - `--check-hash-based-pycs` takes the next word; any other `--name` takes nothing; a bare `--` ends the options and the next word is the script; a bare `-` (stdin) means no script;
   - the first other word is the script.
   `-c` is treated as valued, not as a terminator, so `python3 -c CODE factotum.py upgrade` stays denied as today: the walk never loosens a case denied now. The existing `-m` branch still runs first, unchanged.
3. **Slice by position.** The `factotum.py` branch becomes `call_reason(["factotum.py"] + args[i + 1:])` with `i` from the walk, replacing `args.index(first)`. A script that is not `factotum.py` falls through to the `MIGRATORS` check as now (so `python manage.py migrate` stays a migration).
4. **Interpreter regex** becomes `python(3(\.\d+)?t?)?`: matches `python`, `python3`, `python3.13`, `python3t`, `python3.13t`; not `pythont`.

Alternatives considered: adding `-W`/`-X` to `VALUED` (smallest diff, but regresses `yarn -W` and leaves `-R` and the slicing broken); also rewriting the `-m` branch positionally (more correct, but it would stop denying `python3 script.py -m pip install x`, denied today, and grows the change).

## Risks / Trade-offs

- [A future Python option that takes a value] → the walk would read its value as the script; the option list sits in one place.
- [`python3 -c CODE factotum.py upgrade` stays a false deny] → kept on purpose; harmless.
- [`python3.13t manage.py migrate` is still not a migration, since `MIGRATORS` lists only `python` and `python3`; and a wrapper before `python3.12` running a non-factotum script is not unwrapped] → out of scope; noted for the lead.

## Migration Plan

None: guard logic only, shipped with the next beta. Rollback is reverting the commit.
