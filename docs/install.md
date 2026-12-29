# Install and update

Ways to install Factotum, keep it current, and remove it.

## Prerequisites

- [Claude Code](https://claude.com/claude-code) 2.1.295 or later, the harness
  Factotum starts.
- OpenSpec, the `openspec` CLI, on Node 22.20 or later:
  `npm install -g @fission-ai/openspec@latest`. Factotum is tested with OpenSpec 2.x.
  Only the design group needs it, and it stops and reports when it is missing.
- Python 3 and Git.

Factotum never runs `npm` itself. Install OpenSpec yourself, then run
`factotum setup` (see [Commands](reference/commands.md#setup)).

## Choose an installation mode

| Mode | Install with | You get |
|---|---|---|
| Homebrew (recommended) | `brew install antch57/tap/factotum` | `factotum` and the short alias `fct`, from the latest release |
| Homebrew beta | `brew install antch57/tap/factotum-beta` | The same two commands, from the latest beta prerelease |
| Source clone | Clone the repository and run `./install.sh` | `factotum` linked into `~/bin` (no `fct`) |
| Plugin | Through the harness's plugin system (see [the plugin guide](guides/plugin.md)) | The skill and the blocked-owners hook only; no launcher |

## Homebrew

```sh
brew install antch57/tap/factotum
brew upgrade antch57/tap/factotum     # later, to move to a new release
```

The formula installs the released archive and links `factotum` and `fct` onto
your `PATH`. It depends on `gh`, `git` and `python`, and on macOS. Once the tap
is tapped, `brew install fct` also works, because the tap carries an alias.

After installing, run the setup check once:

```sh
factotum setup
```

It reports the two relied-on plugins (Superpowers and sharp-edges) and the
`openspec` CLI. If a plugin is missing, it prints the exact `claude plugin`
commands and asks before running them. It needs a terminal to ask.

The harness CLI is a separate install. After an upgrade, relaunch your sessions.

### Beta channel

Betas are prereleases (`X.Y.Z-beta.N`) published from the `beta` branch before a
change reaches a stable release. They have their own formula:

```sh
brew unlink factotum                    # only if the stable formula is installed
brew install antch57/tap/factotum-beta
brew upgrade antch57/tap/factotum-beta   # later, to move to a new beta
```

`factotum` and `fct` come from one formula at a time, so the two formulas
conflict and Homebrew refuses to link both. Switch with unlink and link; both
stay installed:

```sh
brew unlink factotum && brew link factotum-beta     # stable -> beta
brew unlink factotum-beta && brew link factotum     # beta -> stable
```

Each formula links `factotum` and `fct` to the same launcher, so `fct --version`
always prints what `factotum --version` prints, and the formula's own test checks
it. A stable release also updates `factotum-beta` when it is newer than the beta
formula's version, so the beta formula is never older than stable (and a
hotfix cannot roll it back). `brew install fct` always installs the stable formula.

## Source clone

Install your harness CLI first, then:

```sh
git clone https://github.com/antch57/factotum.git ~/code/factotum
cd ~/code/factotum
./install.sh
```

Install the same [prerequisites](#prerequisites) and run `factotum setup` after `./install.sh`.

The installer:

- checks for Python 3, Git and the GitHub CLI (`gh`) and installs any missing
  one with Homebrew (it needs Homebrew itself);
- notes whether the harness CLI is on your `PATH`;
- links the `factotum` launcher into `~/bin`, refusing to replace a different
  file already there;
- never touches client folders, workspaces or credentials.

It is safe to run again. Options:

| Option | Effect |
|---|---|
| `--check` | Report what is missing without changing anything. |
| `--prefix DIR` | Put the link in `DIR` instead of `~/bin`. |
| `-h`, `--help` | Show usage. |

If your shell cannot find `factotum`, add the link's folder to your `PATH`:

```sh
export PATH="$HOME/bin:$PATH"
```

Add that line to `~/.zprofile` to keep it.

!!! note "A checkout has no `fct`"
    `fct` is created by the Homebrew formula only. On a checkout install,
    add your own alias if you want it: `alias fct=factotum`.

## Update

| Installed with | Update with |
|---|---|
| Homebrew | `brew upgrade antch57/tap/factotum` |
| Homebrew beta | `brew upgrade antch57/tap/factotum-beta` |
| Source clone | `git pull` in the checkout |

Nothing updates itself, and nothing runs in the background.

## Uninstall

```sh
brew uninstall factotum        # Homebrew
brew uninstall factotum-beta   # Homebrew, if you installed the beta
bash uninstall.sh              # source clone: removes only the launcher link
```

Neither removes `~/.factotum/`, your client folders or your workspaces. Delete
those yourself when you are sure; they hold your notes and settings.

## Check your install

```sh
factotum --version      # prints "Factotum <version>"
factotum --help
factotum                # lists your clients
```

## Plugin install

The repository can also be used as a plugin. See [Use as a plugin](guides/plugin.md)
for what that does and does not load. The Homebrew or source install is the
recommended way to run Factotum, because only it gives you the launcher and
client folders. The plugin install has no setup step; `factotum setup` belongs
to the launcher install.
