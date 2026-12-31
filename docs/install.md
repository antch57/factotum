# install and update

ways to install factotum, keep it current, and remove it.

## prerequisites

- [claude code](https://claude.com/claude-code) 2.1.295 or later, the harness
  factotum starts.
- openspec, the `openspec` CLI, on node 22.20 or later:
  `npm install -g @fission-ai/openspec@latest`. factotum is tested with openspec 2.x.
  only the design group needs it, and it stops and reports when it is missing.
- python 3 and git.

factotum never runs `npm` itself. install openspec yourself, then run
`factotum setup` (see [commands](reference/commands.md#setup)).

## choose an installation mode

| mode | install with | you get |
|---|---|---|
| homebrew (recommended) | `brew install antch57/tap/factotum` | `factotum` and the short alias `fct`, from the latest release; update with `factotum upgrade` |
| homebrew beta | `brew install antch57/tap/fct-beta` (or `factotum-beta`) | the same two commands, from the latest beta prerelease; update with `factotum upgrade --beta` |
| homebrew, a specific version | `brew install antch57/tap/factotum@<version>` | that release, keg-only; switch to it with `factotum use <version>` (see [a specific version](#a-specific-version)) |
| source clone | clone the repository and run `./install.sh` | `factotum` linked into `~/bin` (no `fct`) |
| plugin | through the harness's plugin system (see [the plugin guide](guides/plugin.md)) | the skill and the blocked-owners hook only; no launcher |

## homebrew

```sh
brew install antch57/tap/factotum
factotum upgrade                      # later, to move to a new release
```

older versions have no `upgrade` command; use `brew upgrade antch57/tap/factotum` there.

the formula installs the released archive and links `factotum` and `fct` onto
your `PATH`. it depends on `gh`, `git` and `python`, and on macos. once the tap
is tapped, `brew install fct` also works, because the tap carries an alias.

after installing, run the setup check once:

```sh
factotum setup
```

it reports the two relied-on plugins (superpowers and sharp-edges) and the
`openspec` CLI. if a plugin is missing, it prints the exact `claude plugin`
commands and asks before running them. it needs a terminal to ask.

the harness CLI is a separate install. after an upgrade, relaunch your sessions.

### beta channel

betas are prereleases (`X.Y.Z-beta.N`) published from the `beta` branch before a
change reaches a stable release. they have their own formula:

```sh
brew unlink factotum                    # only if the stable formula is installed
brew install antch57/tap/factotum-beta
factotum upgrade --beta                 # later, to move to a new beta
```

older versions have no `upgrade` command; use `brew upgrade antch57/tap/factotum-beta` there.

`factotum` and `fct` come from one formula at a time, so the two formulas
conflict and homebrew refuses to link both. switch with unlink and link; both
stay installed:

```sh
brew unlink factotum && brew link factotum-beta     # stable -> beta
brew unlink factotum-beta && brew link factotum     # beta -> stable
```

or let `factotum use` do it: `factotum use beta` and `factotum use stable` (see
[a specific version](#a-specific-version)). after `factotum use beta` the command is
still `factotum` (and `fct`); only the formula behind it changes.

each formula links `factotum` and `fct` to the same launcher, so `fct --version`
always prints what `factotum --version` prints, and the formula's own test checks
it. a stable release also updates `factotum-beta` when it is newer than the beta
formula's version, so the beta formula is never older than stable (and a
hotfix cannot roll it back). `brew install fct` always installs the stable formula;
`brew install fct-beta` is the matching alias for the beta formula.

### a specific version

every release also has its own formula, `factotum@<version>` (for example
`factotum@0.3.0` or `factotum@0.4.0-beta.2`). install one to pin an older release:

```sh
brew install antch57/tap/factotum@<version>
```

these formulas are keg-only: homebrew installs them but never links them, now or
later, so `factotum` and `fct` stay on the channel formula you already use and
nothing conflicts. `factotum upgrade` never upgrades a pinned `factotum@<version>` formula.
switch to one on purpose with `factotum use`:

```sh
factotum use                  # list installed formulas; * marks the linked one
factotum use 0.3.0            # install factotum@0.3.0 if missing, then link it
factotum use beta             # back to factotum-beta
factotum use stable           # back to factotum
```

`factotum use <version>` prints each brew command before it runs it, and prints
the `brew unlink` and `brew link` pair that goes back before it unlinks anything.
if the switch fails it relinks the formula that was linked before. a version has no
`v` prefix (`0.3.0`, not `v0.3.0`). after a switch the command is still `factotum`
(and `fct`), and a source-clone `~/bin/factotum` earlier on your `PATH` still wins.

versions released before `use` existed have no `use` command. switch back from
one with the printed commands, `brew unlink factotum@<version> && brew link factotum-beta`
(or `factotum` for stable).

the manual route still works. run one by its full path, or link it yourself:

```sh
"$(brew --prefix factotum@<version>)/bin/factotum" --version   # run it without linking
brew unlink factotum                                           # free the names first
brew link --force factotum@<version>                           # put factotum and fct on your PATH
```

`brew unlink factotum@<version>` and `brew link factotum` switch back by hand. every
version reads and writes the same `~/.factotum` folder, so your clients, notes and
settings are shared; an older version may not understand state a newer one wrote.

## source clone

install your harness CLI first, then:

```sh
git clone https://github.com/antch57/factotum.git ~/code/factotum
cd ~/code/factotum
./install.sh
```

install the same [prerequisites](#prerequisites) and run `factotum setup` after `./install.sh`.
the source-clone installer only runs on macos (it stops on any other system) and requires
homebrew, which it uses to install missing dependencies.

the installer:

- checks for python 3, git and the github CLI (`gh`) and installs any missing
  one with homebrew (it needs homebrew itself);
- notes whether the harness CLI is on your `PATH`;
- links the `factotum` launcher into `~/bin`, refusing to replace a different
  file already there;
- outside that, never touches client folders, workspaces or credentials.

it is safe to run again. options:

| option | effect |
|---|---|
| `--check` | report what is missing without changing anything. |
| `--prefix DIR` | put the link in `DIR` instead of `~/bin`. |
| `-h`, `--help` | show usage. |

if your shell cannot find `factotum`, add the link's folder to your `PATH`:

```sh
export PATH="$HOME/bin:$PATH"
```

add that line to `~/.zprofile` to keep it.

!!! note "a checkout has no `fct`"
    `fct` is created by the homebrew formula only. on a checkout install,
    add your own alias if you want it: `alias fct=factotum`.

## update

| installed with | update with |
|---|---|
| homebrew | `factotum upgrade` (or `brew upgrade antch57/tap/factotum`) |
| homebrew beta | `factotum upgrade --beta` (or `brew upgrade antch57/tap/factotum-beta`) |
| source clone | `git pull` in the checkout |

`factotum upgrade` runs `brew update`, so a new release is seen, then only
`brew upgrade factotum`; `--beta` upgrades only `factotum-beta`. brew's own side effects (dependencies, relinking the upgraded keg) still apply. with the plain
`brew upgrade` command, or a version of factotum that does not update first, run
`brew update` yourself. switching between the channels stays with `factotum use`.

nothing updates itself, and nothing runs in the background.

## uninstall

```sh
brew uninstall factotum        # Homebrew
brew uninstall factotum-beta   # Homebrew, if you installed the beta
brew uninstall factotum@<version>   # Homebrew, a specific version
bash uninstall.sh              # source clone: removes the launcher link (~/bin/factotum)
bash uninstall.sh --prefix DIR # the same, when install.sh used --prefix DIR
```

`uninstall.sh` removes only the launcher link, and refuses to remove a file that is
not the factotum launcher (exit 1). it leaves the checkout, client folders, state and
homebrew packages alone.

neither removes `~/.factotum/`, your client folders or your workspaces. delete
those yourself when you are sure; they hold your notes and settings.

## check your install

```sh
factotum --version      # prints "Factotum <version>"
factotum --help
factotum                # lists your clients
```

## plugin install

the repository can also be used as a plugin. see [use as a plugin](guides/plugin.md)
for what that does and does not load. the homebrew or source install is the
recommended way to run factotum, because only it gives you the launcher and
client folders. the plugin install has no setup step; `factotum setup` belongs
to the launcher install.
