# personality and style

two files shape the lead and every role group. neither can change the lead's
rules, such as asking before a push.

| file | controls | built-in |
|---|---|---|
| `personality.md` | voice and tone only | `personalities/default.md` |
| `style.md` | technical conventions: branches, commits, trailers, pull requests | `styles/conventional.md` |

the lead puts the style in every build, review and design brief it writes, and
the personality colors every interaction. both are also appended to each
sub-agent's role.

## make a personality for one client

answer `y` to "copy the default personality and style" when you make a client,
or open the file; a missing one is created from the global or built-in copy:

```sh
factotum client --edit personal personality
```

replace the text with the voice you want:

```md
# Casual personality

Friendly and relaxed, like a colleague you enjoy working with. Short sentences,
a little humor, no jargon unless I use it first. Facts, commands and commit ids
stay exact.
```

## use a built-in voice

three personalities ship with factotum: `default` (relaxed and lightly playful),
`focused` (direct, no filler) and `playful` (warm and upbeat). to use one,
copy it over the client's file. on a homebrew install:

```sh
cp "$(brew --prefix factotum)/libexec/personalities/focused.md" \
   ~/.factotum/clients/acme/personality.md
```

on a source clone, copy from `personalities/` in the checkout.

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
