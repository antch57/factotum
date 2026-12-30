# Proposal

## Why

The sub-agent role system is how every piece of Factotum work gets done, yet no OpenSpec capability describes it. How role files are found and layered, which model each role gets, what the shared `RULES.md` adds (including the `{client}` placeholder and the three-helper cap), and how the lead maps groups to member names are known only from `factotum.py`, `lead.md`, `sub_agents/` and three docs pages. Nothing stops those docs drifting from the role files, so the next change that touches roles has no contract to plan against.

## What Changes

- Add a `sub-agents` capability whose requirements describe what the code does today (read from `origin/beta` at `961b4fd`): role discovery across the built-in, global and client layers; whole-file precedence; the role file header; model selection; the shared text appended to every role and its `{client}` substitution; the seven built-in roles and their tool limits; the built-in rules (helper cap, no pushing, the `RESULT:` line); and the lead's group-to-member-name table.
- Add one cheap unit test that fails when the user docs' role table or default models drift from the built-in role files and the built-in model defaults.
- Recheck the three role docs pages against the new spec and fix any drift found (none was found while scoping; see design.md).
- No change to launch behavior, role text or settings. No **BREAKING** change.

## Capabilities

### New Capabilities

- `sub-agents`: how Factotum turns role files into the sub-agents the lead can dispatch: discovery, layering, header keys, model choice, shared rules and their substitution, the built-in role set, and the lead's group roster.

### Modified Capabilities

None. Skill references and content pins in role files stay in `security-review-skills`; the guard's treatment of sub-agents stays in `outward-guard`.

## Impact

- `openspec/specs/sub-agents/spec.md` (new, at archive).
- `tests/test_core.py`: one new test in `AgentsJsonTests`.
- Docs checked, edited only if drift appears: `docs/concepts/lead-and-roles.md`, `docs/guides/roles-and-models.md`, `docs/concepts/clients.md`, `docs/reference/settings.md`, `docs/reference/files.md`.
- No change to `factotum.py`, `lead.md` or `sub_agents/`.
