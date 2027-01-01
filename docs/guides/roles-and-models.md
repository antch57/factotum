# roles and models

change which model each role group uses, override a built-in role, or add your
own.

## pick models

models are set with `model` (the lead) and `models` (one entry per role), in the
global file, a client file, or both. entries merge, and the client wins per
entry.

```sh
factotum client --edit acme settings
```

```json
{
  "model": "opus",
  "models": { "security": "opus", "docs": "haiku" }
}
```

```sh
factotum config acme      # confirm: models.security should say opus, source acme
```

built-in defaults: the lead `sonnet`; design `opus`; planner, build, review, research
and security `sonnet`; docs and triage `haiku`.

!!! note "claude code"
    values are the harness's model names or aliases, such as `opus`, `sonnet`
    and `haiku`. factotum passes them through unchanged.

## override a built-in role

role files live in `roles/<role>.md`. a client copy beats a global copy, which
beats the built-in one, and replaces it whole. to start from the built-in text,
copy it first. on a homebrew install it is in the formula's `libexec`:

```sh
mkdir -p ~/.factotum/clients/acme/roles
cp "$(brew --prefix factotum)/libexec/sub_agents/review.md" \
   ~/.factotum/clients/acme/roles/review.md
```

on a source clone, copy from `sub_agents/review.md` in the checkout. then edit
the new file.

## role file format

a role is markdown with an optional header between `---` lines of `key: value`
pairs, then the body:

```md
---
description: Drafts release notes from merged pull requests, read-only.
model: haiku
disallowedTools: Edit, Write
---
## Job

You write release notes. Read merged pull requests and summarize what changed,
why, and the user-visible impact. Never change files.
```

| header key | meaning |
|---|---|
| `description` | what the role is for. the lead sees it when choosing a group. defaults to the role's file name. |
| `model` | default model. the `models` setting overrides it. |
| `tools` | comma-separated tools the role may use. |
| `disallowedTools` | comma-separated tools the role may not use. |
| `skills` | comma-separated skill names, passed to claude code as written. what claude code does with them is not verified here. |
| `mcpServers` | comma-separated MCP server names, passed to claude code as written. what claude code does with them is not verified here. |

the built-in roles set neither `skills` nor `mcpServers`. factotum passes both
keys through unchanged, but it has not verified that claude code applies them to
a sub-agent. before you depend on either key, check it with a test launch.

every role's prompt is its body, then the shared sub-agent rules (`RULES.md`),
then the technical style. the personality is not added: it reaches only the
lead. a `{client}` placeholder in the shared files is replaced by the client's
name; the role's own body is not changed. the role's name comes from its file
name.

a custom role should end its report with the result footer described in
[the lead and its roles](../concepts/lead-and-roles.md#the-result-footer):
`RESULT: <done|failed|blocked|questions> {json}`. a role copied from an older
factotum still ends with a free-text `RESULT:` line. the lead asks for the
footer once and then treats the report as `failed`, so update the copy.

## add a role

save a new file under `roles/` with the role's name, for example
`~/.factotum/clients/acme/roles/release-notes.md`, or in `~/.factotum/roles/` to
offer it to every client. the next launch makes it available to the lead as a
sub-agent. the lead's built-in text lists the eight standard groups, so mention
the new role in `notes.md` so the lead knows when to use it:

```md
- For release notes, use the release-notes role.
```

a role named in `models` gets that model:

```json
{ "models": { "release-notes": "haiku" } }
```

!!! note "claude code"
    a role may mention a skill as `{skill:<plugin>:<skill>}`. at launch it
    becomes an instruction to read that skill's `SKILL.md` from your installed
    plugins, or a note that the skill is not available. the built-in design,
    build and review roles use this for their openspec, test-first and review
    skills (build reads its skills only for a non-trivial task). if those
    plugins are not installed, the sub-agent says so in its report and follows
    the rest of its brief. for superpowers and sharp-edges
    the note also says you can install them with `factotum setup`.

## pin a skill

a skill reference can carry a content pin, so the group reads only the bytes
you reviewed:

```md
{skill:sharp-edges:sharp-edges@sha256-<64 lowercase hex characters>}
```

at each launch factotum hashes the installed skill folder: every regular file
under `skills/<skill>/`, by path, length and bytes. then:

- the digest matches: the note is the usual "read `SKILL.md` and follow it".
- it differs: the note says the installed copy is not the reviewed version,
  shows the first 12 hex characters of the expected pin, and tells the group not
  to read or use it. the group reports that and carries on.
- no `SKILL.md` is installed: the usual "not available here" note. superpowers
  and sharp-edges add that you can install them with `factotum setup`.

a reference without `@sha256-` is checked for presence only. a client copy of a
role can carry its own pin. compute a pin from a reviewed installed folder with
the command in [security](../security.md#security-review-skills).
