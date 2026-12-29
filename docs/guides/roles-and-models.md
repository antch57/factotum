# Roles and models

Change which model each role group uses, override a built-in role, or add your
own.

## Pick models

Models are set with `model` (the lead) and `models` (one entry per role), in the
global file, a client file, or both. Entries merge, and the client wins per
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

Built-in defaults: the lead `sonnet`; design `opus`; build, review, research and
security `sonnet`; docs and triage `haiku`.

!!! note "Claude Code"
    Values are the harness's model names or aliases, such as `opus`, `sonnet`
    and `haiku`. Factotum passes them through unchanged.

## Override a built-in role

Role files live in `roles/<role>.md`. A client copy beats a global copy, which
beats the built-in one, and replaces it whole. To start from the built-in text,
copy it first. On a Homebrew install it is in the formula's `libexec`:

```sh
mkdir -p ~/.factotum/clients/acme/roles
cp "$(brew --prefix factotum)/libexec/sub_agents/review.md" \
   ~/.factotum/clients/acme/roles/review.md
```

On a source clone, copy from `sub_agents/review.md` in the checkout. Then edit
the new file.

## Role file format

A role is markdown with an optional header between `---` lines of `key: value`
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

| Header key | Meaning |
|---|---|
| `description` | What the role is for. The lead sees it when choosing a group. Defaults to the role's file name. |
| `model` | Default model. The `models` setting overrides it. |
| `tools` | Comma-separated tools the role may use. |
| `disallowedTools` | Comma-separated tools the role may not use. |

Every role also gets the shared sub-agent rules (`RULES.md`), the technical
style and the personality appended to its body, with `{client}` replaced by the
client's name. The role's name comes from its file name.

## Add a role

Save a new file under `roles/` with the role's name, for example
`~/.factotum/clients/acme/roles/release-notes.md`, or in `~/.factotum/roles/` to
offer it to every client. The next launch makes it available to the lead as a
sub-agent. The lead's built-in text lists the seven standard groups, so mention
the new role in `notes.md` so the lead knows when to use it:

```md
- For release notes, use the release-notes role.
```

A role named in `models` gets that model:

```json
{ "models": { "release-notes": "haiku" } }
```

!!! note "Claude Code"
    A role may mention a skill as `{skill:<plugin>:<skill>}`. At launch it
    becomes an instruction to read that skill's `SKILL.md` from your installed
    plugins, or a note that the skill is not available. The built-in design,
    build and review roles use this for their OpenSpec, test-first and review
    skills. If those plugins are not installed, the sub-agent says so in its
    report and follows the rest of its brief. For Superpowers and sharp-edges
    the note also says you can install them with `factotum setup`.

## Pin a skill

A skill reference can carry a content pin, so the group reads only the bytes
you reviewed:

```md
{skill:sharp-edges:sharp-edges@sha256-<64 lowercase hex characters>}
```

At each launch Factotum hashes the installed skill folder: every regular file
under `skills/<skill>/`, by path, length and bytes. Then:

- The digest matches: the note is the usual "read `SKILL.md` and follow it".
- It differs: the note says the installed copy is not the reviewed version,
  shows the first 12 hex characters of the expected pin, and tells the group not
  to read or use it. The group reports that and carries on.
- No `SKILL.md` is installed: the usual "not available here" note. Superpowers
  and sharp-edges add that you can install them with `factotum setup`.

A reference without `@sha256-` is checked for presence only. A client copy of a
role can carry its own pin. Compute a pin from a reviewed installed folder with
the command in [Security](../security.md#security-review-skills).
