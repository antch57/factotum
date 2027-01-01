# security

what factotum does to keep your clients apart, what it cannot do, and how to
report a problem. factotum is a launcher and a set of prompts. it is not a
sandbox.

## secrets

- **use `${VAR}` in `.mcp.json`.** put a variable in the file and set its value
  in your environment before you launch. never paste a token into a file in the
  factotum home folder.
- **do not commit or sync the factotum home folder.** it holds your client names,
  notes and connector layout. keep it out of dotfile repositories and cloud-synced
  folders, or exclude it explicitly.
- **keep command-level denies in the harness.** rules like "never run
  `terraform apply`" belong in the client's own harness settings, not in
  factotum's. for claude code that is `permissions.deny` in the client's
  `.claude/settings.json`, inside the client folder in the factotum home folder.

## blocked owners

[blocked owners](concepts/blocked-owners.md) deny tool calls that name a listed
github owner, and shell calls run in a repository whose remote names one. the
check fails closed. it covers what the harness runs. it does not cover a call
that never names the owner, anything outside the harness, or other kinds of
risk. treat it as a seatbelt that catches mistakes, not a boundary that stops a
determined actor.

## the harness's permission prompts

factotum does not replace the harness's own permission prompts. they are your
second line of defense: they ask before commands run or files change, and you
can tighten or loosen them per client in the harness's settings.

## the outward guard

the lead and the sub-agents are told not to push, deploy, migrate or change a real
external system without your yes. [the outward guard](concepts/outward-guard.md)
backs that up in the hook: such a call by a sub-agent is denied, and one by the lead
makes the harness ask you. it knows common commands and reads connector tool names,
so treat it as a seatbelt too, not as a boundary. the review marker it asks for
before a push is a discipline aid for the lead, and your yes at the push ask is the
real gate.

## the security review before a pull request

once per change, before the lead opens its pull request, it sends the
`security` group and the `review` group in parallel, on every change, whether
or not the change looks security-relevant. nothing on the change's branch is
pushed, for a pull request or otherwise, before both reviews are clear. `security` reviews the branch's pending changes against its
base, using its own review skills (see security review skills below) and
local scans. it ranks each finding as critical, important or minor.

the lead sends any critical or important finding to a build member as a fix, and
the group that raised it checks the fix. the pull request waits until both groups
end with no critical or important finding left. minor findings are listed for
you and do not block. the pull request summary names both reviews and their
results.

once the pull request is open, later pushes of fixes that address review or ci
findings and stay within the reviewed files and behavior do not run the reviews
again. anything beyond that, or any change touching secrets, trust boundaries,
command execution, dependencies or ci config, runs `security` and `review`
again on the new changes before the push is offered.

## what `client --delete` protects

`factotum client --delete` needs a terminal and the exact client name typed
back, with no way to skip it. that stops a stray script or an accidental call.
it is a guard against mistakes, not a lock: anything running as your user can
still remove the folder with `rm`.

## settings are changed by you

edit settings in your own terminal with `factotum client --edit <client>`, not
through the agent. the deny hook refuses tool calls that reach a factotum
settings file, or a client's claude settings and connector files, by where the
path resolves (see [the outward guard](concepts/outward-guard.md#settings-files-are-checked-by-path)).
text that only mentions those files is not refused. the launch settings deny the
harness's edit and write tools on the factotum settings files. the launch also
drops `disableAllHooks` and a `bypassPermissions` default mode from the client's
copied settings, so a settings file cannot switch the guard off. notes and threads
stay editable by the lead.

## what stops a determined actor

a text match cannot see everything an agent can do, as
[blocked owners](concepts/blocked-owners.md) lists. the control that holds is
scoping credentials: give each client a fine-grained token, or its own
`GH_CONFIG_DIR`, limited to the owners that client may touch. see
[scope credentials per client](guides/blocked-owners.md#scope-credentials-per-client).

files factotum writes (settings, notes, launch settings) are created readable by
you only (mode 0600, folders 0700).

## security review skills

the security group may use two skills and two local scanners. its role text
(`sub_agents/security.md`, section `Skills and scans`) tells the group to pick
the one skill a brief needs, two at most, and to scan only with tools already
on `PATH`.

| item | source and maintainer | license | runs | network or secrets | when the group uses it |
|---|---|---|---|---|---|
| `security-review` (built-in) | ships with claude code (2.1.295 or later). upstream prompt by anthropic in `anthropics/claude-code-security-review` | MIT (upstream) | reads the branch diff | none extra | pending changes on a branch |
| `sharp-edges` | trail of bits, `trailofbits/skills`, folder `plugins/sharp-edges/skills/sharp-edges/`, reviewed at commit `c8b8821` | CC-BY-SA-4.0 | read, grep and glob only | none | defaults, configuration, permissions or API design only |
| `gitleaks` (command) | gitleaks project | MIT | local scan with `--redact`, only if already on `PATH` | none | the brief touches secrets or credentials |
| `osv-scanner` (command) | google | apache-2.0 | dependency scan, only if already on `PATH` | sends package names and versions to the OSV service | only when the brief allows network access |

factotum never installs a scanner. a missing one is reported as not run, and the
report carries the summary only, never secret values.

**context budget.** at launch the group's prompt holds its role text, the shared
rules and one line per pinned skill. skill bodies and reference files load only
on demand: the group picks the one skill the brief needs, two at most, and opens
reference files only for the topic or language at hand. reading every
candidate in full would add about 43k tokens to a run (a rough estimate: bytes
divided by 4, measured on the trail of bits files at the reviewed commit and on the
upstream `security-review` prompt), which is why the role is capped. the
`sharp-edges` folder is the largest, so its references are read by topic or
language only. the sizes come from the measurements table in the
security-review-skills openspec design.

**why superpowers is not pinned.** the `superpowers` entry in the
`claude-plugins-official` marketplace records one commit in its `source.sha`
field, and the installed copy matches it. a factotum pin would break the design,
build and review flows whenever that marketplace entry moves, so `factotum setup`
shows the installed version and commit instead. `sharp-edges` comes from the
`trailofbits` marketplace entry, which has no commit pin, so it has a content pin.

**what the pin does and does not cover.** the pin covers the `sharp-edges`
skill folder only (`skills/sharp-edges/`). the check runs at launch, so it guards
against upstream or supply-chain drift. it does not guard against a local writer
who swaps files after launch, and a client role copy can carry a different pin.
a mismatch fails closed: the group is told not to use the copy.

**the notes you may see.**

- `not available here`: the skill is not installed. for superpowers and
  `sharp-edges`, the note adds that `factotum setup` can install it. the group
  says so in its report and carries on without the skill.
- `installed copy is not the reviewed version`: the installed folder differs from
  the pinned bytes. the group does not read it. `factotum setup` prints the same
  message and the command to remove the copy, and exits 1.

**maintainer review and pin bump.** bump the pin only after reviewing the new
upstream version yourself:

1. compare the new upstream commit with `c8b8821` for `plugins/sharp-edges/skills/sharp-edges/`
   (git log and diff in the local marketplace clone). read every changed file for
   instructions that run code, fetch from the network, write files or reach other
   agents. stop if you find any.
2. install that exact version in your own terminal, then check that the installed
   folder is the one you reviewed.
3. from the factotum checkout, compute the digest of the installed folder:

   ```sh
   python3 -c 'import importlib.util as u,sys;s=u.spec_from_file_location("f","factotum.py");m=u.module_from_spec(s);s.loader.exec_module(m);print(m.skill_digest(__import__("pathlib").Path(sys.argv[1])))' <install>/skills/sharp-edges
   ```

   `<install>` is the plugin's installed folder under `~/.claude/plugins/`.
4. replace the hash in the `{skill:sharp-edges:sharp-edges@sha256-...}` reference
   in `sub_agents/security.md`, run the test suite, and check that
   `factotum setup` prints `sharp-edges: verified`.

never take the digest from a fresh download. it must come from the reviewed
installed copy.

## reporting a vulnerability

please report it privately instead of opening a public issue. use the
repository's **security** tab on github (report a vulnerability) if it is
enabled, or contact the maintainers through the address on their github
profile. include what you ran, what you expected, what happened and the output
of `factotum --version`, and leave out tokens and private paths. if no private
channel is available, open an issue that asks for one, without technical
details.
