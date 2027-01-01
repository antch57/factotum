# personality and style

two files shape the lead. neither can change the lead's rules, such as asking
before a push.

| file | controls | built-in | reaches |
|---|---|---|---|
| `personality.md` | voice, tone and sub-agent names | `personalities/default.md` | the lead only |
| `style.md` | technical conventions: branches, commits, trailers, pull requests | `styles/conventional.md` | the lead, and every sub-agent |

the lead puts the style in every build, review and design brief it writes, and
the personality colors every interaction with you and names the sub-agents. the
style is also appended to each sub-agent's prompt. the personality is not: sub-agents
never talk to you, so their prompts carry no voice and no names table. the
personality never changes a rule, a `subagent_type`, a branch name or a tool
argument.

## make a personality for one client

answer `y` to "copy the default personality and style" when you make a client,
or open the file; a missing one is created from the global or built-in copy:

```sh
factotum client --edit personal personality
```

replace the text with the voice you want. keep the `## Sub-agent names` section
too if you want to rename the sub-agents (see below); without it, the default
names are used:

```md
# Casual personality

Friendly and relaxed, like a colleague you enjoy working with. Short sentences,
a little humor, no jargon unless I use it first. Facts, commands and commit ids
stay exact.
```

## use a built-in voice

three built-in voices ship with factotum: `default` (plain, calm, brief),
`focused` (calm, direct, no filler) and `playful` (warm, upbeat, lightly
playful). the built-in `default` is the one factotum uses when a client has no
personality of its own. only `default` has a `## Sub-agent names` section;
`focused` and `playful` keep the default names. to use one, copy it over the
client's file. on a homebrew install:

```sh
cp "$(brew --prefix factotum)/libexec/personalities/focused.md" \
   ~/.factotum/clients/acme/personality.md
```

on a source clone, copy from `personalities/` in the checkout.

## rename the sub-agents

the sub-agent names (alpha to india), their nicknames and styles, each group's
members and the extras (papa, quebec, romeo) come from a `## Sub-agent names`
section in the personality. the lead uses them for its own bookkeeping and for
the header line of each brief. they are never the identifiers: a `subagent_type`,
a branch and a tool argument stay as they are, and the lead never passes a
`name` to the agent tool.

to rename or regroup them, copy the whole section from `personalities/default.md`
into your personality, then edit it. the section starts at a line that is
exactly `## Sub-agent names` and runs to the next `## ` heading or the end of
the file:

```md
## Sub-agent names

| Group (`subagent_type`) | Members |
|---|---|
| `design` | peter |
| `build` | ... |
```

keep all eight group rows (`design`, `planner`, `build`, `review`, `research`,
`security`, `docs`, `triage`) in the members table. a personality's section
replaces the default names whole, so a section that names only some groups
leaves the others with no members.

what the sub-agents see:

- **the lead** gets your personality. if it has no `## Sub-agent names` section,
  the lead also gets the default section after it, so `focused`, `playful` and
  older custom personalities keep the default names with no edit.
- **each sub-agent** gets no personality at all, and no names table. it gets
  the sub-agent rules and the style, as described in
  [the lead and its roles](../concepts/lead-and-roles.md#what-a-sub-agent-is-sent).

## set one for every client

put `personality.md` in `~/.factotum/` instead of a client folder. a client file
still wins over it.

## change the technical style

edit `style.md` the same way, per client or globally:

```sh
factotum client --edit acme style
```

the built-in style asks for conventional commit titles, semantic branch
prefixes, a repository's own formatter and linters, and clear pull request
summaries. replace it with your client's rules, for example a different commit
format or a required ticket id in every branch name.

changes reach the lead after `factotum <client> fresh`; see
[notes and threads](../concepts/notes-and-threads.md).
