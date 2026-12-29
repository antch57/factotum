# Personality and style

Two files shape the lead and every role group. Neither can change the lead's
rules, such as asking before a push.

| File | Controls | Built-in |
|---|---|---|
| `personality.md` | Voice and tone only | `personalities/default.md` |
| `style.md` | Technical conventions: branches, commits, trailers, pull requests | `styles/conventional.md` |

The lead puts the style in every build, review and design brief it writes, and
the personality colors every interaction. Both are also appended to each
sub-agent's role.

## Make a personality for one client

Answer `y` to "Copy the default personality and style" when you make a client,
or open the file; a missing one is created from the global or built-in copy:

```sh
factotum client --edit personal personality
```

Replace the text with the voice you want:

```md
# Casual personality

Friendly and relaxed, like a colleague you enjoy working with. Short sentences,
a little humor, no jargon unless I use it first. Facts, commands and commit ids
stay exact.
```

## Use a built-in voice

Three personalities ship with Factotum: `default` (relaxed and lightly playful),
`focused` (direct, no filler) and `playful` (warm and upbeat). To use one,
copy it over the client's file. On a Homebrew install:

```sh
cp "$(brew --prefix factotum)/libexec/personalities/focused.md" \
   ~/.factotum/clients/acme/personality.md
```

On a source clone, copy from `personalities/` in the checkout.

## Set one for every client

Put `personality.md` in `~/.factotum/` instead of a client folder. A client file
still wins over it.

## Change the technical style

Edit `style.md` the same way, per client or globally:

```sh
factotum client --edit acme style
```

The built-in style asks for Conventional Commit titles, semantic branch
prefixes, a repository's own formatter and linters, and clear pull request
summaries. Replace it with your client's rules, for example a different commit
format or a required ticket id in every branch name.

Changes reach the lead after `factotum <client> fresh`; see
[Notes and threads](../concepts/notes-and-threads.md).
