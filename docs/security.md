# Security

What Factotum does to keep your clients apart, what it cannot do, and how to
report a problem. Factotum is a launcher and a set of prompts. It is not a
sandbox.

## Secrets

- **Use `${VAR}` in `.mcp.json`.** Put a variable in the file and set its value
  in your environment before you launch. Never paste a token into a file under
  `~/.factotum`.
- **Do not commit or sync `~/.factotum`.** It holds your client names, notes and
  connector layout. Keep it out of dotfile repositories and cloud-synced
  folders, or exclude it explicitly.
- **Keep command-level denies in the harness.** Rules like "never run
  `terraform apply`" belong in the client's own harness settings, not in
  Factotum's. For Claude Code that is `permissions.deny` in
  `~/.factotum/clients/<client>/.claude/settings.json`.

## Blocked owners

[Blocked owners](concepts/blocked-owners.md) deny tool calls that name a listed
GitHub owner, and shell calls run in a repository whose remote names one. The
check fails closed. It covers what the harness runs. It does not cover a call
that never names the owner, anything outside the harness, or other kinds of
risk. Treat it as a seatbelt that catches mistakes, not a boundary that stops a
determined actor.

## The harness's permission prompts

Factotum does not replace the harness's own permission prompts. They are your
second line of defense: they ask before commands run or files change, and you
can tighten or loosen them per client in the harness's settings.

## The outward guard

The lead and the sub-agents are told not to push, deploy, migrate or change a real
external system without your yes. [The outward guard](concepts/outward-guard.md)
backs that up in the hook: such a call by a sub-agent is denied, and one by the lead
makes the harness ask you. It knows common commands and reads connector tool names,
so treat it as a seatbelt too, not as a boundary.

## What `client --delete` protects

`factotum client --delete` needs a terminal and the exact client name typed
back, with no way to skip it. That stops a stray script or an accidental call.
It is a guard against mistakes, not a lock: anything running as your user can
still remove the folder with `rm`.

## Settings are changed by you

Edit settings in your own terminal with `factotum client --edit <client>`, not
through the agent. The deny hook refuses tool calls that name
`factotum.settings.json`, or a client's `.claude/settings.json` or `.mcp.json`
under `~/.factotum`, and the launch settings deny the harness's edit and write
tools on the Factotum settings files. The launch also drops `disableAllHooks`
and a `bypassPermissions` default mode from the client's copied settings, so a
settings file cannot switch the guard off. Notes and threads stay editable by
the lead.

## What stops a determined actor

A text match cannot see everything an agent can do, as
[Blocked owners](concepts/blocked-owners.md) lists. The control that holds is
scoping credentials: give each client a fine-grained token, or its own
`GH_CONFIG_DIR`, limited to the owners that client may touch. See
[Scope credentials per client](guides/blocked-owners.md#scope-credentials-per-client).

Files Factotum writes (settings, notes, launch settings) are created readable by
you only (mode 0600, folders 0700).

## Security review skills

The security group may use two skills and two local scanners. Its role text
(`sub_agents/security.md`, section `Skills and scans`) caps the section at 150
words and names at most three skills, the built-in one included.

| Item | Source and maintainer | License | Runs | Network or secrets | When the group uses it |
|---|---|---|---|---|---|
| `security-review` (built-in) | Ships with Claude Code (2.1.295 or later). Upstream prompt by Anthropic in `anthropics/claude-code-security-review` | MIT (upstream) | Reads the branch diff | None extra | Pending changes on a branch |
| `sharp-edges` | Trail of Bits, `trailofbits/skills`, folder `plugins/sharp-edges/skills/sharp-edges/`, reviewed at commit `c8b8821` | CC-BY-SA-4.0 | Read, Grep and Glob only | None | Defaults, configuration, permissions or API design only |
| `gitleaks` (command) | Gitleaks project | MIT | Local scan with `--redact`, only if already on `PATH` | None | The brief touches secrets or credentials |
| `osv-scanner` (command) | Google | Apache-2.0 | Dependency scan, only if already on `PATH` | Sends package names and versions to the OSV service | Only when the brief allows network access |

Factotum never installs a scanner. A missing one is reported as not run, and the
report carries the summary only, never secret values.

**Context budget.** At launch the group's prompt holds its role text, the shared
rules and one line per pinned skill. Skill bodies and reference files load only
on demand: one skill per brief, two reference files at most. Reading every
candidate in full would add about 43k tokens to a run (a rough estimate: bytes
divided by 4, measured on the Trail of Bits files at the reviewed commit and on the
upstream `security-review` prompt), which is why the role is capped. The
`sharp-edges` folder is the largest, so its references are read by topic or
language only. The sizes come from the Measurements table in the
security-review-skills OpenSpec design.

**Why Superpowers is not pinned.** The `superpowers` entry in the
`claude-plugins-official` marketplace records one commit in its `source.sha`
field, and the installed copy matches it. A Factotum pin would break the design,
build and review flows whenever that marketplace entry moves, so `factotum setup`
shows the installed version and commit instead. `sharp-edges` comes from the
`trailofbits` marketplace entry, which has no commit pin, so it has a content pin.

**What the pin does and does not cover.** The pin covers the `sharp-edges`
skill folder only (`skills/sharp-edges/`). The check runs at launch, so it guards
against upstream or supply-chain drift. It does not guard against a local writer
who swaps files after launch, and a client role copy can carry a different pin.
A mismatch fails closed: the group is told not to use the copy.

**The notes you may see.**

- `not available here`: the skill is not installed. For Superpowers and
  `sharp-edges`, the note adds that `factotum setup` can install it. The group
  says so in its report and carries on without the skill.
- `installed copy is not the reviewed version`: the installed folder differs from
  the pinned bytes. The group does not read it. `factotum setup` prints the same
  message and the command to remove the copy, and exits 1.

**Maintainer review and pin bump.** Bump the pin only after reviewing the new
upstream version yourself:

1. Compare the new upstream commit with `c8b8821` for `plugins/sharp-edges/skills/sharp-edges/`
   (git log and diff in the local marketplace clone). Read every changed file for
   instructions that run code, fetch from the network, write files or reach other
   agents. Stop if you find any.
2. Install that exact version in your own terminal, then check that the installed
   folder is the one you reviewed.
3. From the Factotum checkout, compute the digest of the installed folder:

   ```sh
   python3 -c 'import importlib.util as u,sys;s=u.spec_from_file_location("f","factotum.py");m=u.module_from_spec(s);s.loader.exec_module(m);print(m.skill_digest(__import__("pathlib").Path(sys.argv[1])))' <install>/skills/sharp-edges
   ```

   `<install>` is the plugin's installed folder under `~/.claude/plugins/`.
4. Replace the hash in the `{skill:sharp-edges:sharp-edges@sha256-...}` reference
   in `sub_agents/security.md`, run the test suite, and check that
   `factotum setup` prints `sharp-edges: verified`.

Never take the digest from a fresh download. It must come from the reviewed
installed copy.

## Reporting a vulnerability

Please report it privately instead of opening a public issue. Use the
repository's **Security** tab on GitHub (Report a vulnerability) if it is
enabled, or contact the maintainers through the address on their GitHub
profile. Include what you ran, what you expected, what happened and the output
of `factotum --version`, and leave out tokens and private paths. If no private
channel is available, open an issue that asks for one, without technical
details.
