# Design

## Context

See proposal.md for why. Today `factotum.py` has `use_command(args)`, built on `brew_read` (read-only
calls, stdout or None) and `brew_run` (prints `brew <args>`, runs an argv list, returns the exit code).
`use_command` reads `brew --prefix` and `brew list --formula`, keeps `factotum`, `factotum-beta` and
`factotum@<semver>` (tap prefixes stripped with `rpartition("/")`), finds the linked one, then installs,
unlinks and links. `main` dispatches `use` before the client-launch branch; `RESERVED` keeps those words
from being client names. The outward guard decides shell calls through `OUTWARD_VERBS` (program to first
plain word), which already lists `brew upgrade`.

The dev tap (`make dev-tap`, merged in #78 and archived in #80) installs the same formula names from
`factotum-dev/tap`.

## Goals / Non-Goals

**Goals:**

- One command for "get the latest" of one channel, Homebrew-only: stable by default, beta with `--beta`.

**Non-Goals:**

- No upgrade-and-switch command: switching stays with `factotum use`.
- No `--stable` flag (no flag already means stable), no upgrade of both channels at once.
- No `brew update` call of our own, no upgrade of pinned `factotum@<version>` formulae, no source-clone
  (`git pull`) or plugin upgrade path.
- No change to `factotum use` behavior, and no guard entry for `factotum use` (it can also install; that
  existing gap is a follow-up, see Open Questions).

## Decisions

**Verb `upgrade`, not `update`.** Homebrew uses `update` for refreshing taps and `upgrade` for moving a
formula to a newer version; `fct upgrade` runs `brew upgrade`, so the words match and nobody wonders
whether it only refreshes metadata.

**One channel per call: stable by default, `--beta` for beta.** The user asked for exactly this. No flag
means stable, the same as `use stable` and the `fct` alias. Upgrading only the named formula never
touches the other channel or the links. Checked against the installed Homebrew source (7.0.24):
`Upgrade` sets `link_keg = keg.linked?` (`upgrade/installer.rb`) and `FormulaInstaller#check_conflicts`
returns early when `link_keg` is false (`formula_installer.rb`), so upgrading the unlinked channel formula
neither trips `conflicts_with` nor links it; a linked one stays linked.

**A missing formula is reported, not installed.** Installing is `factotum use`'s job (or
`brew install`); `upgrade` exits 1 with the `brew install antch57/tap/<formula>` hint, matching `use`.

**Bare formula names.** `brew upgrade factotum-beta`, not `antch57/tap/factotum-beta`.
`Formulary.resolve` (`formulary/resolve.rb`) loads a bare name from its installed rack, so the formula
upgrades from whichever tap installed it: the real tap or the dev tap.

**Share the installed-formula read.** Extract the `brew list --formula` read and channel filter from
`use_command` into one helper that `use_command` and `upgrade_command` both call. The existing `UseTests`
guard the extraction; the switch steps stay where they are.

**Guard by program name.** Add `"factotum"` and `"fct"` keys to `OUTWARD_VERBS` with `{"upgrade"}`.
`KNOWN_PROGRAMS` is built from those keys, so wrapped forms such as `sudo fct upgrade` are caught as well.
`python3 factotum.py upgrade` is not caught (the guard does not resolve script paths); that matches how
other script-path calls are treated today.

## Risks / Trade-offs

- [`HOMEBREW_NO_AUTO_UPDATE` is set, so brew does not refresh the tap and reports nothing to upgrade] →
  the docs say to run `brew update` first in that case; the command passes brew's exit code through.
- [Tests use the `UseTests` brew stub, which checks calls only, not real Homebrew output] → the Homebrew
  behavior above was read from source; a manual check is a follow-up.
- [`brew upgrade` can also upgrade dependencies (`gh`, `git`, `python`) and take a while; `brew_run` has
  no timeout] → accepted, same as `use`'s install, and the output streams to the terminal.
- [A client folder named `upgrade` becomes unreachable by name] → none exists on the user's machine today
  (`mech`, `personal`); the commands reference notes the reserved word.
- [Versions released before this change have no `upgrade`] → the plain `brew upgrade` lines stay in
  `docs/install.md` as the fallback.

## Migration Plan

Ships in a beta prerelease from `beta` (one `feat(cli)` commit plus the guard and docs), then reaches
`main` with the next promotion. Rollback is reverting the commits; nothing is stored or migrated.

## Open Questions

- Should `factotum use <version>` / `use beta` also go through the guard, since they can run
  `brew install`? Deferrable: it does not change this change's specs or tasks.
