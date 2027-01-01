#!/usr/bin/env python3
"""Factotum: coordinate Claude Code and focused sub-agent groups.

Usage:
  factotum.py                                      List clients
  factotum.py <client> [fresh]                     Start the lead in the client's workspace
  factotum.py config <client>                      Every setting, its value and source
  factotum.py list <client>                        List the changes in flight in the client's workspace
  factotum.py switch <client> <change>             Move the client's focus to one change in flight
  factotum.py setup                                Check the relied-on plugins and openspec; install plugins (asks)
  factotum.py use [stable | beta | <version>]      List installed Homebrew versions, or put one on PATH
  factotum.py upgrade [--beta]                     Upgrade the stable (or beta) Homebrew formula
  factotum.py client --new <name> | --edit <name> [file] | --delete <name> | --list
  factotum.py hook <client>                                 PreToolUse guard (reads the payload on stdin)
  factotum.py --help | --version

Settings live in two files, the only locations:
  ~/.factotum/factotum.settings.json                  global
  ~/.factotum/clients/<client>/factotum.settings.json one client (wins over global)
"""
import fnmatch
import glob
import hashlib
import itertools
import json
import os
import re
import shlex
import select
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from urllib.parse import unquote

NAME = "factotum"
SETTINGS_FILE = NAME + ".settings.json"
MIN_CLAUDE = (2, 1, 295)
LOOK_THEME = "custom:factotum-look:factotum"  # look/themes/factotum.json, loaded with --plugin-dir
SPINNER_VERBS = {"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up",
                                             "Checking the spec", "Rounding up the group"]}
FACTOTUM_TIPS = ['Ask "where do we stand?" for the plan\'s progress',
                 "factotum config {client} shows every setting and where it comes from",
                 "Set visuals to false in your Factotum settings for the plain look"]
PROBE_WAIT = 20
PROBE_POLL = 2
PROBE_LIMIT = 25
CONNECTOR_NAME_MAX = 24
NAMES_HEADING = "## Sub-agent names"
PLAN_NAME_MAX = 40
PLAN_READ_MAX = 256 * 1024
PLAN_BOX = re.compile(r"^[ \t]*- \[[ \t]*(?:([xX])[ \t]*)?\]", re.M)
PLAN_ESCAPE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b.?")
STATE_TTL = 45
STATE_SHOW = 180
LOCK_STALE = PROBE_LIMIT + 5
STATUS_REFRESH = 10
CONNECTORS_SHOWN = 4
BAR_CELLS = 10
THEME_BRAND = "109;40;217"  # docs/stylesheets/extra.css --fct-primary, slate: badge background
THEME_HEADING = "196;181;253"  # slate link color --md-typeset-a-color: client and change name
THEME_ACTIVE = "139;92;246"  # --fct-accent, slate: plan bar fill
THEME_MUTED = "169;159;201"  # --fct-dim, slate .fct-land: plan label, no-state dot, +N more
THEME_DIM = "91;75;128"  # --fct-dim, light .fct-land: empty bar cells, separators
THEME_OK = "20;184;166"
THEME_WARN = "245;158;11"
THEME_BAD = "239;68;68"
THEME_TEXT = "255;255;255"
THEME_CODE = re.compile(r"\x1b\[[0-9;]*m")
STATE_WORDS = {"connected": "ok", "needs-auth": "reauth", "failed": "not connected"}
RESERVED = {"client", "config", "connector-state", "fresh", "hook", "help", "list", "setup", "status-line", "switch", "upgrade", "use", "version"}
SEMVER = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-beta\.(?:0|[1-9]\d*))?\Z", re.ASCII)
TAP = "antch57/tap"
CLIENT_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
# One rule for project, repo and change folder names in the focus, list and switch (fullmatch: no trailing newline).
FOCUS_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
KEYS = ("workspaces", "workspace", "model", "models", "plugins", "blocked_owners", "guard_allow",
        "status_line", "visuals")
STRING_KEYS = ("workspaces", "workspace", "model")
MODEL_NAME = re.compile(r"^[A-Za-z0-9._:\[\]-]+$")
PROTECTED = "Factotum settings are changed by the user in their own terminal (factotum client --edit), not by the agent"
WARNED = set()
GLOBAL_ONLY = {"workspaces"}
CLIENT_ONLY = {"workspace"}
RELIED_PLUGINS = {
    "superpowers@claude-plugins-official": ("anthropics/claude-plugins-official", ("design", "build", "review")),
    "sharp-edges@trailofbits": ("trailofbits/skills", ("security",))}
# Built-in Claude plugins that sessions turn on by default; `setup` does not install them.
DEFAULT_ON_PLUGINS = ("cc-plugin-you-should-know@builtin",)
OPENSPEC_INSTALL = "npm install -g @fission-ai/openspec@latest"
DEFAULT_MODELS = {"design": "opus", "build": "sonnet", "review": "sonnet", "security": "sonnet",
                  "docs": "haiku", "triage": "haiku", "research": "sonnet", "planner": "sonnet"}
COMPACT_WINDOW = "150k"


class SettingsError(Exception):
    """A settings problem that stops the command with one stderr line."""


def package_version():
    """Return the version from the root VERSION file (the Homebrew copy keeps it)."""
    return Path(__file__).with_name("VERSION").read_text().strip()


def home_dir():
    """The folder holding global settings and client folders."""
    return Path.home() / ("." + NAME)


def warn_once(message):
    """Print a warning to stderr once per run."""
    if message not in WARNED:
        WARNED.add(message)
        print(message, file=sys.stderr)


def write_private(path, text):
    """Write a file only its owner can read (mode 0600)."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(text)
    os.chmod(path, 0o600)


def private_dir(path):
    """Create a folder and any missing parents under the Factotum home with mode 0700."""
    base = home_dir()
    for folder in reversed([path, *path.parents]):
        if (folder == base or base in folder.parents) and not folder.exists():
            folder.mkdir(mode=0o700)


def load_settings(path, scope):
    """Read one settings file ({} when missing), warning about keys it may not set."""
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as err:
        raise SettingsError("%s: cannot read settings: %s" % (path, err))
    if not isinstance(data, dict):
        raise SettingsError("%s: settings must be a JSON object" % path)
    for key in list(data):
        if key not in KEYS:
            warn_once("warning: %s: ignoring unknown key %s" % (path, key))
        elif (scope == "client" and key in GLOBAL_ONLY) or (scope == "global" and key in CLIENT_ONLY):
            warn_once("warning: %s: ignoring %s, it is read from the %s file only"
                      % (path, key, "global" if key in GLOBAL_ONLY else "client"))
        else:
            continue
        del data[key]
    for key in ("models", "plugins"):
        if key in data and not isinstance(data[key], dict):
            raise SettingsError("%s: %s must be a JSON object" % (path, key))
    for key in STRING_KEYS:
        if key in data and not isinstance(data[key], str):
            raise SettingsError("%s: %s must be a string" % (path, key))
    for key in ("status_line", "visuals"):
        if key in data and not isinstance(data[key], bool):
            raise SettingsError("%s: %s must be true or false" % (path, key))
    owners = data.get("blocked_owners", [])
    if not isinstance(owners, str) and not (isinstance(owners, list) and all(isinstance(o, str) for o in owners)):
        raise SettingsError("%s: blocked_owners must be a string or a list of strings" % path)
    allowed = data.get("guard_allow", [])
    allowed = [allowed] if isinstance(allowed, str) else allowed
    if not isinstance(allowed, list) or not all(isinstance(a, str) and a.startswith("mcp__") for a in allowed):
        raise SettingsError("%s: guard_allow must list connector tools, each starting with mcp__" % path)
    return data


def resolve(client):
    """Merge built-in, global and client settings into rows of (key, value, source)."""
    base = home_dir()
    layers = [("global", load_settings(base / SETTINGS_FILE, "global")),
              (client, load_settings(base / "clients" / client / SETTINGS_FILE, "client"))]

    def nearest(key, default):
        value, source = default, "built-in"
        for name, data in layers:
            if key in data:
                value, source = data[key], name
        return value, source

    workspaces, source = nearest("workspaces", "~/" + NAME)
    rows = [("workspaces", workspaces, source)]
    default = str(Path(workspaces) / client)
    rows.append(("workspace",) + nearest("workspace", default))
    rows.append(("model",) + nearest("model", "sonnet"))
    rows.append(("status_line",) + nearest("status_line", True))
    rows.append(("visuals",) + nearest("visuals", True))
    plugin_defaults = dict({"*": False}, **{key: False for key in RELIED_PLUGINS},
                          **{key: True for key in DEFAULT_ON_PLUGINS})
    for key, builtin in (("models", DEFAULT_MODELS), ("plugins", plugin_defaults)):
        merged = {name: (value, "built-in") for name, value in builtin.items()}
        for name, data in layers:
            merged.update({entry: (value, name) for entry, value in data.get(key, {}).items()})
        rows += [("%s.%s" % (key, entry), value, source) for entry, (value, source) in merged.items()]
    for key in ("blocked_owners", "guard_allow"):
        entries, sources = [], []
        for name, data in layers:
            listed = data.get(key, [])
            listed = [listed] if isinstance(listed, str) else list(listed)
            entries += [e for e in listed if e not in entries]
            if listed:
                sources.append(name)
        rows.append((key, entries, ", ".join(sources) or "built-in"))
    return rows


def resolve_markdown(client, name, builtin):
    """Return the client's copy of a markdown file, else the global one, else the built-in (or None)."""
    base = home_dir()
    for path in (base / "clients" / client / name, base / name, Path(__file__).parent / builtin):
        if path.is_file():
            return path
    return None


def names_section(text):
    """The sub-agent names section of a personality (its heading to the next ## heading), or None."""
    lines, found = [], False
    for line in text.splitlines():
        if found and line.startswith("## "):
            break
        if line.rstrip() == NAMES_HEADING and not found:
            found = True
        if found:
            lines.append(line)
    return "\n".join(lines).rstrip() if found else None


def lead_prompt(client):
    """Build the lead prompt: lead, style, personality, then notes when present and threads always."""
    parts = []
    for name, builtin in (("lead.md", "lead.md"), ("style.md", "styles/conventional.md"),
                          ("personality.md", "personalities/default.md")):
        path = resolve_markdown(client, name, builtin)
        if path:
            parts.append(path.read_text().rstrip())
            if name == "personality.md" and names_section(parts[-1]) is None:
                default = names_section((Path(__file__).parent / "personalities/default.md").read_text())
                if default:
                    parts.append(default)
    for name in ("notes.md", "threads.md"):
        path = home_dir() / "clients" / client / name
        if name == "notes.md" and not path.is_file():
            continue
        text = path.read_text().rstrip("\n") if path.is_file() else ""
        if name == "threads.md" and not text.strip():
            text = "No open threads yet. Create this file when you save the first one."
        parts.append("## %s\n%s" % (path, text))
    flow = resolve_markdown(client, "flow.md", "flow.md")
    if flow:
        parts.append("flow: %s" % flow)
    return "\n\n".join(parts) + "\n"


def read_frontmatter(text):
    """Split a role file into ({key: value} from its --- header, body)."""
    meta, body = {}, text
    if text.startswith("---\n") and "\n---\n" in text[4:]:
        head, body = text[4:].split("\n---\n", 1)
        for line in head.splitlines():
            key, _, value = line.partition(":")
            if key.strip():
                meta[key.strip()] = value.strip()
    return meta, body


def plugin_install_path(plugin):
    """Where an installed plugin lives under ~/.claude/plugins, or None."""
    claude = Path.home() / ".claude" / "plugins"
    try:
        entries = json.loads((claude / "installed_plugins.json").read_text()).get("plugins", {})
    except (OSError, ValueError, AttributeError):
        entries = {}
    for key, versions in sorted(entries.items()):
        if key.partition("@")[0] == plugin:
            for entry in versions if isinstance(versions, list) else []:
                if isinstance(entry, dict) and entry.get("installPath") and Path(entry["installPath"]).is_dir():
                    return Path(entry["installPath"])
    found = sorted(claude.glob("cache/*/%s/*/" % plugin))
    return found[-1] if found else None


SKILL_REF = re.compile(r"\{skill:(\w[\w.-]*):(\w[\w.-]*)(?:@sha256-([0-9a-f]{64}))?\}")


def skill_digest(folder):
    """SHA-256 over every file under a skill folder (path, length, bytes); None if it holds a non-regular entry."""
    folder = Path(folder)
    digest = hashlib.sha256()
    try:
        entries = sorted(folder.rglob("*"), key=lambda p: p.relative_to(folder).as_posix())
        for entry in entries:
            if entry.is_symlink() or not (entry.is_file() or entry.is_dir()):
                return None
            if entry.is_dir():
                continue
            data = entry.read_bytes()
            digest.update(b"%s\0%d\0" % (entry.relative_to(folder).as_posix().encode("utf-8", "surrogateescape"), len(data)))
            digest.update(data)
    except (OSError, ValueError):
        return None
    return digest.hexdigest()


def render_skill_refs(text):
    """Turn {skill:<plugin>:<skill>[@sha256-<digest>]} into an instruction to read that skill's SKILL.md from disk."""
    relied = {key.partition("@")[0] for key in RELIED_PLUGINS}

    def one(match):
        plugin, skill, pin = match.groups()
        root = plugin_install_path(plugin)
        path = root / "skills" / skill / "SKILL.md" if root else None
        if path and path.is_file():
            if pin and skill_digest(path.parent) != pin:
                return ("the %s `%s` skill (installed copy is not the reviewed version, expected sha256 `%s`: "
                        "do not read or use it; say so in your report and follow the rest of this brief)"
                        % (plugin, skill, pin[:12]))
            return ("the %s `%s` skill: read `%s` and follow it "
                    "(files it mentions sit next to it)" % (plugin, skill, path))
        hint = "the user can install it with `factotum setup`; " if plugin in relied else ""
        return ("the %s `%s` skill (not available here: %ssay so in your report and "
                "follow the rest of this brief)" % (plugin, skill, hint))
    return SKILL_REF.sub(one, text)


def builtin_pins():
    """Every {skill:<plugin>:<skill>@sha256-<pin>} in the built-in roles, as {(plugin, skill): pin}."""
    pins = {}
    for path in sorted((Path(__file__).parent / "sub_agents").glob("*.md")):
        for plugin, skill, pin in SKILL_REF.findall(path.read_text()):
            if pin:
                pins[(plugin, skill)] = pin
    return pins


def agents_json(client):
    """Build the --agents JSON: one agent per role file (client, global, built-in layers)."""
    base = home_dir()
    names = {p.stem for d in (Path(__file__).parent / "sub_agents", base / "roles",
                              base / "clients" / client / "roles") if d.is_dir()
             for p in d.glob("*.md")} - {"RULES"}
    models = {key[len("models."):]: value for key, value, source in resolve(client)
              if key.startswith("models.") and source != "built-in"}
    shared = []
    for name, builtin in (("RULES.md", "sub_agents/RULES.md"), ("style.md", "styles/conventional.md")):
        path = resolve_markdown(client, name, builtin)
        if path:
            shared.append(path.read_text().rstrip().replace("{client}", client))
    agents = {}
    for role in sorted(names):
        path = resolve_markdown(client, "roles/%s.md" % role, "sub_agents/%s.md" % role)
        meta, body = read_frontmatter(path.read_text())
        agent = {"description": meta.get("description", role),
                 "prompt": render_skill_refs("\n\n".join([body.strip()] + shared)) + "\n"}
        model = models.get(role) or meta.get("model") or DEFAULT_MODELS.get(role)
        if model:
            agent["model"] = model
        for key in ("tools", "disallowedTools", "skills", "mcpServers"):
            if meta.get(key):
                agent[key] = [t.strip() for t in meta[key].split(",") if t.strip()]
        agents[role] = agent
    return json.dumps(agents)


def factotum_script(path=None):
    """The factotum.py path to write into hooks: Homebrew's version-free opt path (any formula) when it resolves to the same file."""
    resolved = Path(path or __file__).resolve()
    parts = resolved.parts
    for i in range(len(parts) - 3):
        if parts[i] == "Cellar":
            stable = Path(*parts[:i]) / "opt" / parts[i + 1] / Path(*parts[i + 3:])
            try:
                if stable.resolve() == resolved and stable.exists():
                    return stable
            except OSError:
                pass
            break
    return resolved


def installed_plugins():
    """Every plugin key this machine knows about, as name@marketplace."""
    root = Path.home() / ".claude" / "plugins"
    keys = set()
    try:
        data = json.loads((root / "installed_plugins.json").read_text())
        keys |= set(data.get("plugins", data))
    except (OSError, ValueError, AttributeError):
        pass
    for folder in root.glob("cache/*/*"):
        if folder.is_dir():
            keys.add("%s@%s" % (folder.name, folder.parent.name))
    return keys


def visuals_on(client):
    """Is the look on: the client's visuals setting true and NO_COLOR unset or empty?"""
    return not os.environ.get("NO_COLOR") and next(value for key, value, _ in resolve(client) if key == "visuals")


def compact_window_chosen(client):
    """Does the client's or the user's own Claude settings file choose an auto-compact window?"""
    for folder in (home_dir() / "clients" / client, Path.home()):
        try:
            data = json.loads((folder / ".claude" / "settings.json").read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        models = data.get("modelSettings")  # /autocompact saves its size here, per model
        entries = [data] + (list(models.values()) if isinstance(models, dict) else [])
        if any(isinstance(entry, dict) and entry.get("autoCompactWindow") is not None for entry in entries):
            return True
    return False


def chat_dir_name(path):
    """How Claude Code names a folder's chat history: every non-alphanumeric becomes '-'."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def has_chat(workspace):
    """Does Claude have a saved chat for this workspace folder?"""
    folder = Path.home() / ".claude" / "projects" / chat_dir_name(Path(workspace).resolve())
    return any(folder.glob("*.jsonl"))


def is_factotum_hook_group(group):
    """Is this hook group one that runs a factotum.py hook?"""
    return isinstance(group, dict) and any(
        isinstance(h, dict) and re.search(r"factotum\.py'?\s(?:.*\s)?hook\b", str(h.get("command", "")))
        for h in group.get("hooks") or [])


def write_launch_settings(client):
    """Write state/claude-settings.json: the client's Claude settings plus Factotum's hook, plugins and status line."""
    folder = home_dir() / "clients" / client
    base = folder / ".claude" / "settings.json"
    try:
        data = json.loads(base.read_text()) if base.is_file() else {}
    except (OSError, ValueError) as err:
        raise SettingsError("%s: cannot read Claude settings: %s" % (base, err))
    if not isinstance(data, dict):
        raise SettingsError("%s: Claude settings must be a JSON object" % base)
    existing = data.get("hooks", {})
    if not isinstance(existing, dict) or not all(isinstance(g, list) for g in existing.values()):
        raise SettingsError("%s: hooks must map each event to a list" % base)
    hooks = {event: [g for g in groups if not is_factotum_hook_group(g)] for event, groups in existing.items()}
    command = "python3 %s hook %s" % (shlex.quote(str(factotum_script())), client)
    hooks["PreToolUse"] = hooks.get("PreToolUse", []) + [{"matcher": "*", "hooks": [
        {"type": "command", "command": command, "timeout": 5, "onFailure": "block"}]}]
    data["hooks"] = {event: groups for event, groups in hooks.items() if groups}
    own = data.get("enabledPlugins")
    own = own if isinstance(own, dict) else {}
    plugins = {key[len("plugins."):]: value for key, value, source in resolve(client)
               if key.startswith("plugins.") and not (source == "built-in" and key[len("plugins."):] in own)}
    star = plugins.pop("*", None)
    enabled = {key: star for key in installed_plugins()} if star is not None else {}
    enabled.update(own)
    enabled.update(plugins)
    if enabled:
        data["enabledPlugins"] = dict(sorted(enabled.items()))
    data.pop("disableAllHooks", None)
    if not isinstance(data.get("statusLine"), dict) and next(v for k, v, _ in resolve(client) if k == "status_line"):
        command = "%s %s status-line %s 2>/dev/null || printf '%%s\\n' %s" % (
            shlex.quote(sys.executable), shlex.quote(str(factotum_script())), shlex.quote(client),
            shlex.quote("factotum: " + client))
        data["statusLine"] = {"type": "command", "refreshInterval": STATUS_REFRESH, "command": command}
    if visuals_on(client):
        data["theme"] = LOOK_THEME
        data["spinnerVerbs"] = SPINNER_VERBS
        data["spinnerTipsOverride"] = {"label": "Factotum",
                                       "tips": [t.format(client=client) for t in FACTOTUM_TIPS]}
    permissions = data.get("permissions") or {}
    if not isinstance(permissions, dict) or not isinstance(permissions.get("deny") or [], list):
        raise SettingsError("%s: permissions must be an object with a deny list" % base)
    if permissions.get("defaultMode") == "bypassPermissions":
        del permissions["defaultMode"]
    pattern = "/%s/**/%s" % (home_dir(), SETTINGS_FILE)
    deny = list(permissions.get("deny") or [])
    deny += [rule for rule in ("Edit(%s)" % pattern, "Write(%s)" % pattern) if rule not in deny]
    data["permissions"] = dict(permissions, deny=deny)
    out = folder / "state" / "claude-settings.json"
    private_dir(out.parent)
    write_private(out, json.dumps(data, indent=2) + "\n")
    return out


def check_claude_version():
    """Refuse a Claude Code older than MIN_CLAUDE; an unreadable version only warns."""
    minimum = ".".join(map(str, MIN_CLAUDE))
    try:
        done = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=30)
    except FileNotFoundError:
        raise SettingsError("claude was not found on PATH: install Claude Code %s or later" % minimum)
    except (OSError, subprocess.SubprocessError):
        done = None
    found = re.search(r"(\d+)\.(\d+)\.(\d+)", done.stdout) if done and done.returncode == 0 else None
    if not found:
        print("warning: could not read the Claude Code version; Factotum needs %s or later" % minimum,
              file=sys.stderr)
    elif tuple(map(int, found.groups())) < MIN_CLAUDE:
        raise SettingsError("Claude Code %s is too old: Factotum needs %s or later (the hook's onFailure block)"
                            % (found.group(0), minimum))


def mcp_files(client):
    """The connector files that exist: the global one, then the client's."""
    paths = (home_dir() / ".mcp.json", home_dir() / "clients" / client / ".mcp.json")
    return [p for p in paths if p.is_file()]


def clean_connector(name):
    """A connector name that is safe to show: odd runs become one dash, cut short."""
    return re.sub(r"[^A-Za-z0-9._-]+", "-", str(name)).strip("-")[:CONNECTOR_NAME_MAX]


def short_name(cleaned):
    """The themed display name for a cleaned connector name: lowercase, no plugin-/claude.ai- prefix."""
    name = cleaned.lower()
    for prefix in ("plugin-", "claude.ai-"):
        if name.startswith(prefix):
            name = name[len(prefix):]
    return name.replace("_", "-")


def visible(text):
    """The text with SGR color codes removed."""
    return THEME_CODE.sub("", text)


def fit(text, width):
    """Cut text to width visible characters: keep width - 1, then an ellipsis and a reset."""
    if len(visible(text)) <= width:
        return text
    out, seen, pos = [], 0, 0
    while seen < width - 1 and pos < len(text):
        match = THEME_CODE.match(text, pos)
        if match:
            out.append(match.group())
            pos = match.end()
        else:
            out.append(text[pos])
            pos += 1
            seen += 1
    return "".join(out) + "…\x1b[0m"


def bar_names(client):
    """The cleaned connector names for the client, in file order, without repeats; bad files add none."""
    names = []
    for path in mcp_files(client):
        try:
            servers = json.loads(path.read_text()).get("mcpServers")
        except (OSError, ValueError, AttributeError):
            continue
        if not isinstance(servers, dict):
            continue
        for key in servers:
            name = clean_connector(key)
            if name and name not in names:
                names.append(name)
    return names


def probe_states(client):
    """Ask a quiet claude for the connectors' status; return {cleaned name: word}."""
    files = mcp_files(client)
    if not files:
        return {}
    argv = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
            "--strict-mcp-config", "--no-session-persistence", "--settings", '{"disableAllHooks": true}',
            "--mcp-config"] + [str(p) for p in files]
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    cutoff = threading.Timer(PROBE_LIMIT, proc.kill)
    cutoff.start()
    servers = []
    try:
        def send(request_id, subtype):
            line = {"type": "control_request", "request_id": request_id, "request": {"subtype": subtype}}
            proc.stdin.write((json.dumps(line) + "\n").encode())
            proc.stdin.flush()

        send("r0", "initialize")
        fd, pending, end = proc.stdout.fileno(), b"", time.monotonic() + min(PROBE_WAIT, PROBE_LIMIT)
        turn = 0
        while time.monotonic() < end:
            turn += 1
            send("r%d" % turn, "mcp_status")
            answered, until = False, min(end, time.monotonic() + PROBE_POLL)
            while not answered and time.monotonic() < until:
                if not select.select([fd], [], [], max(0, until - time.monotonic()))[0]:
                    break
                chunk = os.read(fd, 65536)
                if not chunk:
                    return {}
                pending += chunk
                while b"\n" in pending:
                    raw, pending = pending.split(b"\n", 1)
                    try:
                        reply = json.loads(raw).get("response", {})
                    except (ValueError, AttributeError):
                        continue
                    found = (reply.get("response") or {}).get("mcpServers") if isinstance(reply, dict) else None
                    if isinstance(found, list):
                        servers, answered = found, True
            if answered and not any(s.get("status") == "pending" for s in servers):
                break
            if answered:
                time.sleep(max(0, min(until, end) - time.monotonic()))
    finally:
        cutoff.cancel()
        proc.kill()
        proc.wait()
        proc.stdin.close()
        proc.stdout.close()
    states = {}
    for server in servers:
        word = STATE_WORDS.get(server.get("status"))
        name = clean_connector(server.get("name", ""))
        if word and name:
            states[name] = word
    return states


def plan_progress(text):
    """Progress of a tasks.md as (done, total, number, title) for the first open box; None without boxes."""
    boxes = list(PLAN_BOX.finditer(text))
    if not boxes:
        return None
    done = sum(1 for box in boxes if box.group(1) in ("x", "X"))
    for box in boxes:
        if box.group(1) in ("x", "X"):
            continue
        line = text[box.end():].split("\n", 1)[0]
        line = " ".join(PLAN_ESCAPE.sub("", line).split())
        line = "".join(ch for ch in line if ch.isprintable()).strip()
        first, _, rest = line.partition(" ")
        if re.fullmatch(r"[0-9.]+", first):
            return done, len(boxes), first.rstrip("."), rest.strip()
        return done, len(boxes), "", line
    return done, len(boxes), None, None


def usable_width(columns):
    """The row width for a COLUMNS value (columns minus 4), or None when it is unset, not a whole number or too small."""
    if columns and columns.isascii() and columns.isdigit():
        try:
            number = int(columns)
        except ValueError:  # thousands of digits exceed int's conversion limit
            return None
        if number > 4:
            return number - 4
    return None


def plan_row(change, text, columns):
    """The plan row for a change's tasks.md text, cut to the terminal width; None without boxes."""
    progress = plan_progress(text)
    if progress is None:
        return None
    done, total, number, title = progress
    nxt = "all done" if number is None else "next " + (number + " " + title if number else title)
    row = "plan: %s %d/%d · %s" % (re.sub(r"[^A-Za-z0-9._-]+", "-", str(change)).strip("-")[:PLAN_NAME_MAX], done, total, nxt)
    width = usable_width(columns)
    return row[:width - 1] + "…" if width and len(row) > width else row


def active_tasks(workspace, focus=None):
    """(change, text) of the focused change's tasks.md, else the newest one under the workspace's projects; None when there is none."""
    if focus:
        folder = Path(workspace).expanduser() / "projects" / focus[0] / "repos" / focus[1] / "openspec" / "changes" / focus[2]
        if folder.is_dir() and not folder.is_symlink():
            path = folder / "tasks.md"
            if path.is_symlink() or not path.is_file():
                return None
            with open(path, "rb") as handle:
                return focus[2], handle.read(PLAN_READ_MAX).decode("utf-8", "replace")
    best, best_time = None, None
    for path in Path(workspace).expanduser().glob("projects/*/repos/*/openspec/changes/*/tasks.md"):
        if path.parent.name == "archive" or path.is_symlink() or not path.is_file():
            continue
        try:
            stamp = path.stat().st_mtime
        except OSError:
            continue
        if best_time is None or stamp > best_time:
            best, best_time = path, stamp
    if best is None:
        return None
    with open(best, "rb") as handle:
        return best.parent.name, handle.read(PLAN_READ_MAX).decode("utf-8", "replace")


def paint(text, rgb, bold=False, bg=None):
    """The text in a 24-bit foreground color (and optional background), reset after."""
    codes = ("1;" if bold else "") + "38;2;" + rgb + (";48;2;" + bg if bg else "")
    return "\x1b[" + codes + "m" + text + "\x1b[0m"


def themed_rows(client, names, states, columns):
    """The themed badge row and connectors, on one row when they fit, each cut to the terminal width."""
    width = usable_width(columns)
    badge = paint(" factotum ", THEME_TEXT, True, THEME_BRAND) + " " + paint(client, THEME_HEADING, True)
    if names is None:
        return [fit(badge, width) if width else badge]
    if not names:
        muted = paint("no connectors", THEME_MUTED)
        if not width:
            return [badge, muted]
        return [fit(badge, width), fit(" " * (width - len("no connectors")) + muted, width)]
    colors = {"ok": THEME_OK, "reauth": THEME_WARN, "not connected": THEME_BAD}
    entries = []
    for name in names[:CONNECTORS_SHOWN]:
        word = states.get(name) if isinstance(states, dict) else None
        label = short_name(name)
        if word in colors:
            entries.append(paint("●", colors[word]) + " " + label + " " + paint(word, colors[word]))
        else:
            entries.append(paint("○", THEME_MUTED) + " " + label)
    extra = len(names) - CONNECTORS_SHOWN
    row = "  ".join(entries) + ("  " + paint("+%d more" % extra, THEME_MUTED) if extra > 0 else "")
    row += "" if row.endswith("\x1b[0m") else "\x1b[0m"
    if not width:
        return [badge, row]
    gap = width - len(visible(badge)) - len(visible(row))
    if gap >= 2:
        return [badge + " " * gap + row]
    pad = width - len(visible(row))
    return [fit(badge, width), fit(" " * pad + row, width)]


def themed_plan_row(change, text, columns):
    """The themed plan row with a progress bar, cut to the terminal width; None without boxes."""
    progress = plan_progress(text)
    if progress is None:
        return None
    done, total, number, _ = progress
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", str(change)).strip("-")[:PLAN_NAME_MAX]
    filled = done * BAR_CELLS // total
    bar = (paint("█" * filled, THEME_OK if number is None else THEME_ACTIVE) if filled else "")
    bar += paint("░" * (BAR_CELLS - filled), THEME_DIM) if filled < BAR_CELLS else ""
    row = " ".join([paint("plan", THEME_MUTED), paint(name, THEME_HEADING), bar, "%d/%d" % (done, total)]) + "\x1b[0m"
    width = usable_width(columns)
    return fit(row, width) if width else row


def bar_lines(client, names, states, columns, plan=None, look="plain"):
    """The status line text: the client row, the connectors row (right-aligned to columns when it fits), then the plan row from plan=(change, tasks text)."""
    rows = themed_rows(client, names, states, columns) if look == "themed" else ["factotum: " + client]
    if look == "themed":
        names = []  # the themed rows already show the connectors, so the plain rows below add none
    if names == [] and look != "themed":
        width = usable_width(columns)
        rows.append("no connectors".rjust(width) if width and len("no connectors") <= width else "no connectors")
    if names:
        words = set(STATE_WORDS.values())
        entries = []
        for name in names:
            word = states.get(name) if isinstance(states, dict) else None
            entries.append(name + " " + word if word in words else name)
        extra = len(entries) - CONNECTORS_SHOWN
        row = "connectors: " + " · ".join(entries[:CONNECTORS_SHOWN]) + (" +%d more" % extra if extra > 0 else "")
        width = usable_width(columns)
        rows.append(row.rjust(width) if width and len(row) <= width else row)
    if plan:
        row = (themed_plan_row if look == "themed" else plan_row)(plan[0], plan[1], columns)
        if row:
            rows.append(row)
    return "\n".join(rows)


def read_states(client):
    """The cached connector states as (states, checked time); ({}, None) when missing or unreadable."""
    try:
        saved = json.loads((home_dir() / "clients" / client / "state" / "connectors.json").read_text())
        checked, states = saved["checked"], saved["states"]
        if isinstance(checked, bool) or not isinstance(checked, (int, float)) or not isinstance(states, dict):
            return {}, None
        return {clean_connector(k): v for k, v in states.items() if isinstance(v, str)}, float(checked)
    except (OSError, ValueError, KeyError, TypeError):
        return {}, None


def status_line(client):
    """Print the status line rows from the cache, then start a detached check when it is stale; never raise."""
    names = None
    if CLIENT_NAME.match(client) and (home_dir() / "clients" / client).is_dir():
        try:
            names = bar_names(client)
        except Exception:
            names = None
    states, checked = {}, None
    try:
        states, checked = read_states(client) if names else ({}, None)
    except Exception:
        pass
    age = time.time() - checked if checked is not None else None
    shown = states if age is not None and 0 <= age < STATE_SHOW else {}
    plan = None
    if CLIENT_NAME.match(client) and (home_dir() / "clients" / client).is_dir():
        try:
            plan = active_tasks(next(value for key, value, _ in resolve(client) if key == "workspace"), read_focus(client))
        except Exception:
            plan = None
    columns = os.environ.get("COLUMNS")
    text = None
    try:
        if CLIENT_NAME.match(client) and visuals_on(client):
            text = bar_lines(client, names, shown, columns, plan, "themed")
    except Exception:
        text = None
    if text is None:
        text = bar_lines(client, names, shown, columns, plan)
    print(text, flush=True)
    try:
        if not names or (age is not None and 0 <= age < STATE_TTL):
            return 0
        lock = home_dir() / "clients" / client / "state" / "connectors.lock"
        try:
            if time.time() - lock.stat().st_mtime < LOCK_STALE:
                return 0
        except OSError:
            pass
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "connector-state", client],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True, close_fds=True)
    except Exception:
        pass
    return 0


def take_lock(folder):
    """Create state/connectors.lock exclusively (an abandoned one is replaced); return its path or None."""
    lock = folder / "connectors.lock"
    for _ in range(2):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            return lock
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime < LOCK_STALE:
                    return None
                lock.unlink()
            except FileNotFoundError:
                pass
    return None


def connector_state(client):
    """Print the connector states as one JSON object ({} on any failure) and cache them; always exit 0."""
    folder = home_dir() / "clients" / client / "state"
    lock = None
    try:
        private_dir(folder)
        lock = take_lock(folder)
    except OSError:
        pass
    if lock is None:
        print("{}")
        return 0
    try:
        try:
            states = probe_states(client)
        except Exception:
            states = {}
        try:
            temp = folder / ("connectors.json.%d.tmp" % os.getpid())
            write_private(temp, json.dumps({"checked": time.time(), "states": states}))
            os.replace(temp, folder / "connectors.json")
        except OSError:
            pass
        print(json.dumps(states))
    finally:
        lock.unlink(missing_ok=True)
    return 0


INDEX_TEMPLATE = """# %(client)s workspace index

Read this first. A map of this workspace, kept by the lead. Live status goes in
`threads.md` and standing facts in `notes.md` (paths in the lead's prompt).

## Layout

- `projects/<project>/repos/<repo>`: main checkouts.
- `projects/<project>/worktrees/<repo>/<branch>`: build copies.
- `projects/<project>/docs/`: project notes.

## Repos

| repo | path | base | docs | test | lint | entry | gotchas |
|---|---|---|---|---|---|---|---|
"""


INDEX_HEAD = ["repo", "path", "base", "docs", "test", "lint", "entry", "gotchas"]
INDEX_HEAD_ROW = "| " + " | ".join(INDEX_HEAD) + " |"
INDEX_SEPARATOR = re.compile(r"^\|[\s:|-]+\|$")
INDEX_CELL_SPLIT = re.compile(r"(?<!\\)\|")


def index_cells(line):
    """Split one Markdown table line into stripped cells; escaped pipes stay as they are."""
    text = line.strip()
    text = text[1:] if text.startswith("|") else text
    text = text[:-1] if text.endswith("|") and not text.endswith("\\|") else text
    return [cell.strip() for cell in INDEX_CELL_SPLIT.split(text)]


def index_table_row(cells):
    """Join cells into one table line."""
    return "| " + " | ".join(cells) + " |"


def map_index_table(table):
    """Turn an old table (its lines, header first) with a Repo column into the repo table."""
    head = index_cells(table[0])
    lower = [cell.lower() for cell in head]
    repo_at = lower.index("repo")
    project_at = lower.index("project") if "project" in lower else None
    base_at = next((lower.index(name) for name in ("base for features", "base") if name in lower), None)
    same = {name: lower.index(name) for name in INDEX_HEAD[1:] if name in lower}
    if base_at is not None:
        same["base"] = base_at
    known = {repo_at} | set(same.values())
    extra = [at for at in range(len(head)) if at not in known]
    out = [index_table_row(INDEX_HEAD + [lower[at] for at in extra]),
           "|" + "---|" * (len(INDEX_HEAD) + len(extra))]
    for line in table[2:]:
        cells = index_cells(line)
        overflow = cells[len(head):]
        cells += [""] * (len(head) - len(cells))
        repo = cells[repo_at]
        project = cells[project_at] if project_at is not None else ""
        computed = "projects/%s/repos/%s" % (project, repo) if project and repo else ""
        mapped = [repo] + [cells[same[name]] if name in same else "" for name in INDEX_HEAD[1:]]
        mapped[1] = mapped[1] or computed
        out.append(index_table_row(mapped + [cells[at] for at in extra] + overflow))
    return out


def migrate_index_text(text):
    """Return the text of an old INDEX.md with its repo table mapped, or added at the end."""
    lines = text.splitlines()
    out, at, mapped = [], 0, False
    fenced = False
    while at < len(lines):
        line = lines[at]
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        is_table = (not fenced and line.lstrip().startswith("|") and at + 1 < len(lines)
                    and INDEX_SEPARATOR.match(lines[at + 1].strip()))
        if not is_table:
            out.append(line)
            at += 1
            continue
        end = at + 2
        while end < len(lines) and lines[end].lstrip().startswith("|"):
            end += 1
        table = lines[at:end]
        if "repo" in [cell.lower() for cell in index_cells(table[0])]:
            out += map_index_table(table)
            mapped = True
        else:
            out += table
        at = end
    if not mapped:
        out += ["", INDEX_HEAD_ROW, "|" + "---|" * len(INDEX_HEAD)]
    return "\n".join(out) + "\n"


def migrate_index(path):
    """Give an INDEX.md without the repo table header a backup and a rewrite; warn and leave it on error."""
    tmp = None
    try:
        text = path.read_text()
        if any(index_cells(line)[:len(INDEX_HEAD)] == INDEX_HEAD for line in text.splitlines()
               if line.lstrip().startswith("|")):
            return
        new_text = migrate_index_text(text)
        backup = None
        for name in [path.name + ".bak"] + ["%s.bak.%d" % (path.name, n) for n in range(1, 1000)]:
            try:
                fd = os.open(path.with_name(name), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                continue
            with os.fdopen(fd, "w") as handle:
                handle.write(text)
            backup = name
            break
        if backup is None:
            raise OSError("no free backup name")
        tmp = path.with_name(path.name + ".tmp")
        write_private(tmp, new_text)
        os.chmod(tmp, path.stat().st_mode & 0o777)
        os.replace(tmp, path)
        tmp = None
        warn_once("migrated %s (backup: %s)" % (path.name, backup))
    except (OSError, ValueError) as err:
        if tmp is not None:
            try:
                tmp.unlink()
            except OSError:
                pass
        warn_once("could not migrate %s: %s" % (path, err))


def seed_index(client, workspace):
    """Give the workspace a starter INDEX.md, or migrate an old one; never overwrite it."""
    path = Path(workspace) / "INDEX.md"
    try:
        with open(path, "x") as handle:
            handle.write(INDEX_TEMPLATE % {"client": client})
    except FileExistsError:
        migrate_index(path)
    except OSError as err:
        warn_once("could not create %s: %s" % (path, err))


def claude_launch(client, fresh=False):
    """Write the launch settings and return (argv, workspace folder) for the lead."""
    settings = {key: value for key, value, _ in resolve(client)}
    workspace = Path(str(settings["workspace"])).expanduser()
    argv = ["claude"]
    model = settings.get("model")
    if model and not MODEL_NAME.match(model):
        raise SettingsError("invalid model %r: use letters, digits and . _ : [ ] - only" % model)
    if not fresh and has_chat(workspace):
        argv.append("--continue")
    if model:
        argv.append("--model=" + model)
    if not compact_window_chosen(client):  # the flag would beat the user's saved size
        argv += ["--autocompact", COMPACT_WINDOW]
    launch_settings = write_launch_settings(client)
    argv += ["--agents", agents_json(client), "--settings", str(launch_settings)]
    if visuals_on(client):
        argv += ["--plugin-dir", str(Path(__file__).resolve().parent / "look")]
    mcp = mcp_files(client)
    if mcp:
        argv += ["--mcp-config"] + [str(p) for p in mcp]
    argv += ["--append-system-prompt", lead_prompt(client)]
    return argv, str(workspace)


def lead_command(client, fresh=False):
    """Build the lead's command; return (argv, workspace folder)."""
    return claude_launch(client, fresh)


def list_clients():
    """Print every client folder, one per line."""
    root = home_dir() / "clients"
    names = sorted(p.name for p in root.iterdir() if p.is_dir()) if root.is_dir() else []
    for name in names:
        print(name)
    if not names:
        print("No clients yet. Create one with: %s client --new <client>" % NAME, file=sys.stderr)
    return 0


EDIT_FILES = {"settings": (SETTINGS_FILE, None), "notes": ("notes.md", None), "threads": ("threads.md", None),
              "lead": ("lead.md", "lead.md"), "flow": ("flow.md", "flow.md"), "personality": ("personality.md", "personalities/default.md"),
              "style": ("style.md", "styles/conventional.md"), "mcp": (".mcp.json", None)}
EMPTY_FILES = {SETTINGS_FILE: "{}\n", ".mcp.json": '{"mcpServers": {}}\n'}


def client_folder(name):
    """Return the client's folder path after checking the name; raise ValueError when it is unsafe."""
    if not CLIENT_NAME.match(name) or name in RESERVED:
        raise ValueError("invalid client name '%s'" % name)
    root = home_dir() / "clients"
    folder = root / name
    if folder.is_symlink() or (folder.exists() and folder.resolve().parent != root.resolve()):
        raise ValueError("%s is a symlink or outside %s" % (folder, root))
    return folder


def ask(question, default=""):
    """Prompt on stdout and return the stripped answer (default on Enter or end of input)."""
    try:
        answer = input("%s%s: " % (question, " [%s]" % default if default else "")).strip()
    except EOFError:
        answer = ""
    return answer or default


def new_client(name):
    """Create a client folder from four skippable questions, never overwriting."""
    folder = client_folder(name)
    if folder.exists():
        print("Client '%s' already exists: %s" % (name, folder), file=sys.stderr)
        return 1
    default = {key: value for key, value, _ in resolve(name)}["workspace"]
    workspace = ask("Workspace folder", default)
    note = ask("A few facts about this client (one line, Enter to skip)")
    personality = ask("Copy the default personality and style to edit? [y/N]").lower().startswith("y")
    mcp = ask("Add an empty MCP file? [y/N]").lower().startswith("y")
    private_dir(folder)
    write_private(folder / SETTINGS_FILE, json.dumps({} if workspace == default else {"workspace": workspace}) + "\n")
    if note:
        write_private(folder / "notes.md", "# %s notes\n\n%s\n" % (name, note))
    if personality:
        for file, builtin in (("personality.md", "personalities/default.md"), ("style.md", "styles/conventional.md")):
            source = resolve_markdown(name, file, builtin)
            if source:
                write_private(folder / file, source.read_text())
    if mcp:
        write_private(folder / ".mcp.json", EMPTY_FILES[".mcp.json"])
    print("\nCreated %s" % folder)
    print("Start it with: %s %s" % (NAME, name))
    print("To switch clients, quit the session and run: %s <other client>" % NAME)
    print("Keep secrets out of the files: use ${VAR} expansion in .mcp.json and never paste tokens.")
    print("Do not commit or sync ~/.%s." % NAME)
    return 0


def edit_client(name, which="settings"):
    """Open one client file in $VISUAL, $EDITOR or vi, creating it first when missing."""
    folder = client_folder(name)
    if which not in EDIT_FILES:
        raise ValueError("unknown file '%s': choose %s" % (which, ", ".join(EDIT_FILES)))
    if not folder.is_dir():
        raise ValueError("No client '%s'. Create it with: %s client --new %s" % (name, NAME, name))
    file, builtin = EDIT_FILES[which]
    path = folder / file
    if not path.exists():
        source = resolve_markdown(name, file, builtin) if builtin else None
        write_private(path, source.read_text() if source else EMPTY_FILES.get(file, ""))
    editor = shlex.split(os.environ.get("VISUAL") or os.environ.get("EDITOR") or "vi")
    return subprocess.call(editor + [str(path)])


def delete_client(name):
    """Remove a client folder after the name is typed back on a terminal."""
    folder = client_folder(name)
    if not folder.is_dir():
        raise ValueError("No client '%s'." % name)
    if not sys.stdin.isatty():
        raise ValueError("Deleting needs a terminal; nothing was removed.")
    if input("Type the client name (%s) to delete %s: " % (name, folder)).strip() != name:
        raise ValueError("Name did not match; nothing was removed.")
    shutil.rmtree(folder)
    print("Deleted %s" % folder)
    return 0


def read_json(path):
    """A JSON file as a dict, or {} when it is missing or unreadable."""
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def openspec_line():
    """The setup status line for the openspec CLI, and whether it was found."""
    try:
        done = subprocess.run(["openspec", "--version"], capture_output=True, text=True, timeout=5)
        version = done.stdout.strip().splitlines()[0] if done.returncode == 0 and done.stdout.strip() else ""
    except (OSError, subprocess.SubprocessError, IndexError):
        version = ""
    if not version:
        return "openspec: not found; install Node 22.20+ and run: %s" % OPENSPEC_INSTALL
    if version.split(".")[0] != "2":
        return "openspec: %s (Factotum is tested with 2.x)" % version
    return "openspec %s" % version


def setup_command():
    """Report the relied-on plugins and openspec; with a yes on a terminal, install the missing plugins."""
    root = Path.home() / ".claude" / "plugins"
    installed = read_json(root / "installed_plugins.json").get("plugins", {})
    installed = installed if isinstance(installed, dict) else {}
    markets = read_json(root / "known_marketplaces.json")
    missing = []
    for key, (source, groups) in RELIED_PLUGINS.items():
        name = key.partition("@")[0]
        listed = installed.get(key)
        entry = listed[0] if isinstance(listed, list) and listed and isinstance(listed[0], dict) else {}
        used = "used by " + ", ".join(groups)
        if isinstance(listed, list) or plugin_install_path(name):
            version, commit = entry.get("version"), str(entry.get("gitCommitSha") or "")[:7]
            detail = " ".join(part for part in (version, "(%s)" % commit if commit else "") if part)
            print("%s: installed %s, %s" % (name, detail, used) if detail else "%s: installed, %s" % (name, used))
        else:
            print("%s: missing, %s" % (name, used))
            missing.append(key)
    print(openspec_line())
    if missing:
        commands = []
        for source in dict.fromkeys(RELIED_PLUGINS[key][0] for key in missing):
            market = [k for k in missing if RELIED_PLUGINS[k][0] == source][0].partition("@")[2]
            if market not in markets:
                commands.append(["claude", "plugin", "marketplace", "add", source])
        commands += [["claude", "plugin", "install", key] for key in missing]
        print("\nSetup would run:")
        for command in commands:
            print("  " + " ".join(command))
        print("They write to ~/.claude/plugins and fetch from GitHub. `claude plugin install` also enables a "
              "plugin at user scope, so plain `claude` sessions will load it; Factotum sessions keep it off by "
              "default and the groups read it from disk. The marketplace tracks upstream HEAD; the reviewed "
              "sharp-edges commit is c8b8821, and its content is checked after install.")
        if not sys.stdin.isatty():
            print("Setup needs a terminal; nothing was installed.")
            return 1
        try:
            answer = input("Install now (this also enables the plugins for plain claude)? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            answer = ""
            print()
        if answer.strip().lower() not in ("y", "yes"):
            print("Nothing was installed.")
            return 0
        for command in commands:
            try:
                done = subprocess.run(command)
            except OSError as err:
                print("%s could not run: %s (is claude on your PATH?)" % (" ".join(command), err))
                return 1
            if done.returncode != 0:
                print("%s failed with exit code %d." % (" ".join(command), done.returncode))
                return done.returncode
    code = 0
    for (plugin, skill), pin in builtin_pins().items():
        base = plugin_install_path(plugin)
        digest = skill_digest(base / "skills" / skill) if base else None
        if base is None:
            continue
        if digest == pin:
            print("%s: verified (sha256 %s)" % (plugin, pin[:12]))
        else:
            print("%s: installed copy is not the reviewed version. It is installed but Factotum will not use it; "
                  "remove it with: claude plugin uninstall %s"
                  % (plugin, next((k for k in RELIED_PLUGINS if k.partition("@")[0] == plugin), plugin)))
            code = 1
    return code


def brew_read(brew, *args):
    """Run a read-only brew command; return its stdout, or None when it fails."""
    try:
        done = subprocess.run([brew, *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def brew_run(brew, *args):
    """Print a brew command, run it, and return its exit code."""
    print("brew " + " ".join(args))
    try:
        return subprocess.run([brew, *args]).returncode
    except OSError:
        return 1


def installed_formulae(brew):
    """Return the installed factotum channel and versioned formula names, or None when the read fails."""
    listed = brew_read(brew, "list", "--formula")
    if listed is None:
        return None
    installed = []
    for name in listed.split():
        name = name.rpartition("/")[2]
        if (name in ("factotum", "factotum-beta") or (name.startswith("factotum@") and SEMVER.fullmatch(name[9:]))) \
                and name not in installed:
            installed.append(name)
    return installed


def read_focus(client):
    """The (project, repo, change) in state/focus.json, or None when it is missing, damaged or names a path trick."""
    try:
        data = json.loads((home_dir() / "clients" / client / "state" / "focus.json").read_text())
        key = tuple(data[name] for name in ("project", "repo", "change"))
    except Exception:
        return None
    if not all(isinstance(part, str) and FOCUS_NAME.fullmatch(part) for part in key) or key[2] == "archive":
        return None
    return key


def scan_changes(workspace):
    """Every change in flight as (project, repo, change, folder), sorted; archive, symlinks and non-folders skipped."""
    found = []
    for folder in Path(workspace).expanduser().glob("projects/*/repos/*/openspec/changes/*"):
        if folder.name == "archive" or folder.is_symlink() or not folder.is_dir():
            continue
        names = (folder.parts[-6], folder.parts[-4], folder.name)
        if all(FOCUS_NAME.fullmatch(part) for part in names):
            found.append((*names, folder))
    return sorted(found)


def change_line(workspace, found, focus):
    """One list line for a scanned change: mark, project/repo/change, progress and next task, branch."""
    project, repo, change, folder = found
    state = "no tasks yet"
    path = folder / "tasks.md"
    try:
        if not path.is_symlink() and path.is_file():
            with open(path, "rb") as handle:
                progress = plan_progress(handle.read(PLAN_READ_MAX).decode("utf-8", "replace"))
            if progress:
                done, total, number, title = progress
                nxt = "all done" if number is None else "next " + (number + " " + title if number else title)
                state = "%d/%d · %s" % (done, total, nxt)
    except OSError:
        pass
    trees = sorted(Path(workspace).expanduser().glob("projects/%s/worktrees/%s/*/%s" % (glob.escape(project), glob.escape(repo), glob.escape(change))))
    branch = " · %s/%s" % (trees[0].parent.name, change) if trees else ""
    return "%s %s/%s/%s %s%s" % ("*" if focus == (project, repo, change) else " ", project, repo, change, state, branch)


def list_command(client):
    """Print one line per change in flight in the client's workspace; never write or start a process."""
    workspace = next(value for key, value, _ in resolve(client) if key == "workspace")
    focus = read_focus(client)
    lines = [change_line(workspace, found, focus) for found in scan_changes(workspace)]
    print("\n".join(lines) if lines else "No changes in flight.")
    return 0


def switch_command(client, name):
    """Point the client's focus at the one change in flight that name matches; refuse none or several."""
    workspace = next(value for key, value, _ in resolve(client) if key == "workspace")
    found = scan_changes(workspace)
    matches = [item for item in found if name in (item[2], "%s/%s" % (item[1], item[2]), "%s/%s/%s" % item[:3])]
    if not matches:
        print("no change '%s' in flight; see: %s list %s" % (name, NAME, client), file=sys.stderr)
        return 1
    if len(matches) > 1:
        print("'%s' matches several changes; name one of:" % name, file=sys.stderr)
        print("\n".join("%s/%s/%s" % item[:3] for item in matches), file=sys.stderr)
        return 1
    project, repo, change, _ = matches[0]
    state = home_dir() / "clients" / client / "state"
    temp = state / ("focus.json.%d.tmp" % os.getpid())
    try:
        private_dir(state)
        write_private(temp, json.dumps({"project": project, "repo": repo, "change": change}))
        os.replace(temp, state / "focus.json")
    except OSError as error:
        print("could not save the focus: %s" % error.strerror, file=sys.stderr)
        return 1
    finally:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
    print(change_line(workspace, matches[0], (project, repo, change)))
    return 0


def use_command(args):
    """List the installed factotum formulae, or link one into Homebrew's bin folder."""
    target = None
    if args:
        word = args[0]
        if len(args) > 1 or not (word in ("stable", "beta") or SEMVER.fullmatch(word)):
            print("usage: %s use [stable | beta | <version>]" % NAME, file=sys.stderr)
            return 2
        target = {"stable": "factotum", "beta": "factotum-beta"}.get(word, "factotum@" + word)
    brew = shutil.which("brew")
    if not brew:
        print("Homebrew is not installed or not on PATH; `%s use` only drives Homebrew." % NAME, file=sys.stderr)
        return 1
    prefix = (brew_read(brew, "--prefix") or "").strip()
    installed = installed_formulae(brew)
    if not prefix or installed is None:
        print("Could not read Homebrew's formula list.", file=sys.stderr)
        return 1
    parts = Path(os.path.realpath(os.path.join(prefix, "bin", "factotum"))).parts
    linked = parts[parts.index("Cellar") + 1] if "Cellar" in parts[:-1] and parts.index("Cellar") + 1 < len(parts) else None
    linked = linked if linked in installed else None
    if target is None:
        for name in installed:
            print("%s %s" % ("*" if name == linked else " ", name))
        return 0
    if target == linked:
        print("%s is already linked." % target)
        return 0
    versioned = target.startswith("factotum@")
    if versioned and target not in installed:
        if brew_run(brew, "install", "%s/%s" % (TAP, target)):
            print("Install failed; nothing was changed.", file=sys.stderr)
            return 1
        installed.append(target)
    flag = ["--force"] if versioned else []
    if linked:
        back = ["--force"] if linked.startswith("factotum@") else []
        print("to go back: brew unlink %s && brew link %s" % (target, " ".join(back + [linked])))
        if brew_run(brew, "unlink", linked):
            print("Unlink failed; nothing else was changed.", file=sys.stderr)
            return 1
    if target in installed:
        failed = brew_run(brew, "link", *flag, target)
    else:
        failed = brew_run(brew, "install", "%s/%s" % (TAP, target))
    if not failed:
        return 0
    print("Switching to %s failed." % target, file=sys.stderr)
    if linked and brew_run(brew, "link", *back, linked):
        print("Could not restore %s; run: brew link %s" % (linked, " ".join(back + [linked])), file=sys.stderr)
    return 1


def upgrade_command(args):
    """Run `brew update`, then `brew upgrade` for the stable formula, or the beta one with --beta."""
    if args not in ([], ["--beta"]):
        print("usage: %s upgrade [--beta]" % NAME, file=sys.stderr)
        return 2
    formula = "factotum-beta" if args else "factotum"
    brew = shutil.which("brew")
    if not brew:
        print("Homebrew is not installed or not on PATH; `%s upgrade` only drives Homebrew." % NAME, file=sys.stderr)
        return 1
    installed = installed_formulae(brew)
    if installed is None:
        print("Could not read Homebrew's formula list.", file=sys.stderr)
        return 1
    if formula not in installed:
        print("%s is not installed; install it with: brew install %s/%s" % (formula, TAP, formula), file=sys.stderr)
        return 1
    if brew_run(brew, "update"):  # brew's own auto-update is throttled and can miss a new release
        print("`brew update` failed; %s was not upgraded." % formula, file=sys.stderr)
        return 1
    if brew_run(brew, "upgrade", formula):
        print("Upgrading %s failed." % formula, file=sys.stderr)
        return 1
    return 0


def client_command(args):
    """Run `client --new|--edit|--delete|--list`; return the exit code."""
    try:
        if args == ["--list"]:
            return list_clients()
        if len(args) == 2 and args[0] == "--new":
            return new_client(args[1])
        if len(args) in (2, 3) and args[0] == "--edit":
            return edit_client(*args[1:])
        if len(args) == 2 and args[0] == "--delete":
            return delete_client(args[1])
    except (ValueError, SettingsError, OSError, EOFError) as err:
        print(err, file=sys.stderr)
        return 1
    print("usage: %s client --new <name> | --edit <name> [file] | --delete <name> | --list" % NAME,
          file=sys.stderr)
    return 2


def launch(client, fresh=False):
    """Replace this process with the lead, running in the client's workspace."""
    if not CLIENT_NAME.match(client) or not (home_dir() / "clients" / client).is_dir():
        print("No client '%s'. Create it with: %s client --new %s" % (client, NAME, client), file=sys.stderr)
        return 1
    try:
        check_claude_version()
        argv, workspace = lead_command(client, fresh)
        Path(workspace).mkdir(parents=True, exist_ok=True)
        seed_index(client, workspace)
        found = shutil.which(argv[0])
        if not found:
            raise SettingsError("%s was not found on PATH" % argv[0])
    except (SettingsError, OSError) as err:
        print(err, file=sys.stderr)
        return 1
    argv[0] = os.path.abspath(found)
    os.chdir(workspace)
    os.execv(argv[0], argv)


def show_config(client):
    """Print every setting with its value and where it comes from."""
    for key, value, source in resolve(client):
        shown = ", ".join(value) if isinstance(value, list) else json.dumps(value) if not isinstance(value, str) else value
        print("%-32s %-24s %s" % (key, shown, source))


def owner_list(path):
    """Read blocked_owners from one settings file: a string or a list of strings, lowercased."""
    data = load_settings(path, "global" if path.parent == home_dir() else "client")
    listed = data.get("blocked_owners", [])
    if isinstance(listed, str):
        listed = [listed]
    if not isinstance(listed, list) or not all(isinstance(o, str) for o in listed):
        raise SettingsError("%s: blocked_owners must be a string or a list of strings" % path)
    return [o.lower() for o in listed if o]


def owner_match(text, owners):
    """Return the first blocked owner named in text (case-insensitive, also percent-decoded), or None."""
    lowered = text.lower()
    decoded = unquote(text).lower()
    for owner in owners:
        if owner in lowered or owner in decoded:
            return owner
    return None


def remote_urls(cwd):
    """The git remote URLs of the repo holding cwd; none outside a repo; any other git failure raises."""
    env = dict(os.environ, LC_ALL="C")
    done = subprocess.run(["git", "-C", cwd, "remote", "-v"], capture_output=True, text=True, timeout=2, env=env)
    if done.returncode == 128 and "not a git repository" in done.stderr:
        return ""
    if done.returncode != 0:
        raise RuntimeError("git remote -v exited %d: %s" % (done.returncode, done.stderr.strip()))
    return done.stdout


def names_settings_file(text):
    """Does the text name a Factotum settings file, or a client's Claude settings or .mcp.json?"""
    lowered = text.lower()
    return SETTINGS_FILE in lowered or ("." + NAME in lowered and (".claude/settings.json" in lowered
                                                                  or ".mcp.json" in lowered))


FILE_PATH_KEYS = ("file_path", "notebook_path", "path")
INTERPRETER = re.compile(r"^(eval|node|perl|python[\d.]*|ruby|bash|dash|ksh|sh|zsh)$")
REDIRECT = re.compile(r"^\d*[<>]+&?")


def expand_home(path):
    """The path with ~ and $HOME written out."""
    path = str(path)
    for var in ("${HOME}", "$HOME"):
        path = path.replace(var, str(Path.home()))
    if path == "~" or path.startswith("~/"):
        path = str(Path.home()) + path[1:]
    return path


def expand_path(path, cwd):
    """The real path of a tool path or shell word, with ~ and $HOME expanded, resolved against cwd."""
    return Path(os.path.realpath(os.path.join(cwd, expand_home(path))))


def protected_path(path, cwd):
    """Is the path, resolved against cwd, a Factotum or client settings or MCP file under the Factotum home?"""
    real = expand_path(path, cwd)
    if real.name.casefold() == SETTINGS_FILE:
        return True
    parts, home = [p.casefold() for p in real.parts], [p.casefold() for p in expand_path(home_dir(), "/").parts]
    if parts[:len(home)] != home:
        return False
    parts = parts[len(home):]
    if len(parts) == 1:
        return parts[0] == ".mcp.json"
    return len(parts) >= 3 and parts[0] == "clients" and "/".join(parts[2:]) in (SETTINGS_FILE, ".claude/settings.json", ".mcp.json")


def touches_home(path, cwd):
    """Is the path the Factotum home folder, inside it, or a folder holding it?"""
    real, home = expand_path(path, cwd), expand_path(home_dir(), "/")
    return real == home or home in real.parents or real in home.parents


def word_names_file(word):
    """Is this one word (no spaces, so not prose) a path ending in a protected settings or MCP file name?"""
    lowered = word.casefold()
    if any(char.isspace() for char in lowered):
        return False
    return lowered.endswith(SETTINGS_FILE) or (lowered.endswith((".claude/settings.json", ".mcp.json"))
                                               and "." + NAME in lowered)


CODE_FLAG = re.compile(r"^(-[a-zA-Z]*[ceEp]|--(eval|print|command|exec|code)\b)")
RECURSIVE = re.compile(r"^(-[a-zA-Z]*[rRa]|--recursive|--archive)")
GLOB_CHARS = "*?["
TEXT_OPTIONS = {"commit": ("-m", "--message"), "tag": ("-m", "--message"),
                "create": ("-b", "-t", "--body", "--title"), "edit": ("-b", "-t", "--body", "--title"),
                "comment": ("-b", "--body")}
FILE_OPTIONS = {"commit": ("-F", "--file"), "tag": ("-F", "--file"),
                "create": ("-F", "--body-file"), "edit": ("-F", "--body-file"), "comment": ("-F", "--body-file")}
ALL_FILE_OPTIONS = tuple(sorted({o for options in FILE_OPTIONS.values() for o in options}))
INTERPRETER_WORD = re.compile(r"\b(eval|node|perl|python[\d.]*|ruby|bash|dash|ksh|sh|zsh)\b")


def inside(real, folder):
    """Is real inside folder, or the folder itself, comparing case-insensitively?"""
    parts, base = [p.casefold() for p in real.parts], [p.casefold() for p in folder.parts]
    return parts[:len(base)] == base


def in_factotum_tree(real):
    """Is the real path the Factotum home itself or inside its clients folder?"""
    home = expand_path(home_dir(), "/")
    return inside(real, home / "clients") or [p.casefold() for p in real.parts] == [p.casefold() for p in home.parts]


def glob_prefix(pattern, cwd):
    """The real path of the part of a glob pattern before its first wildcard."""
    path = re.split(r"[*?\[]", expand_home(pattern), 1)[0]
    return Path(os.path.realpath(os.path.join(cwd, path or ".")))


def case_pattern(pattern):
    """A glob pattern that also matches any letter case, when it has no [set] of its own."""
    return pattern if "[" in pattern else "".join("[%s%s]" % (c.lower(), c.upper()) if c.isalpha() else c
                                                 for c in pattern)


def glob_protected(word, cwd):
    """Does a wildcard word match a protected file, or point into the Factotum home without naming a file?"""
    pattern = os.path.join(cwd, expand_home(word))
    home = expand_path(home_dir(), "/")
    if inside(glob_prefix(word, cwd), home):
        return True
    return any(protected_path(match, "/") or inside(expand_path(match, "/"), home)
               for match in glob.glob(case_pattern(pattern)) + glob.glob(pattern))


def exempt_options(words):
    """Indexes of git commit/tag and gh pr/issue text values (no name match) and file values (path check only)."""
    program = program_words(words)
    head, plain = (program[0] if program else ""), plain_words(program[1:])
    sub = plain[1] if head == "gh" and len(plain) > 1 and plain[0] in ("pr", "issue") else (
        plain[0] if head == "git" and plain and plain[0] in ("commit", "tag") else "")
    texts, files = TEXT_OPTIONS.get(sub, ()), FILE_OPTIONS.get(sub, ())
    skip, only_path, offset = set(), set(), len(words) - len(program)
    for i, arg in enumerate(program):
        for options, target in ((texts, skip), (files, only_path)):
            if arg in options and i + 1 < len(program):
                target.add(offset + i + 1)
            elif i > 0 and any(arg.startswith(o + "=") or (len(o) == 2 and arg.startswith(o) and len(arg) > 2)
                               for o in options):
                target.add(offset + i)
    return skip, only_path


def option_value(word, options):
    """The value of an attached option word (-Fpath, --file=path), else the word itself."""
    for option in options:
        if word.startswith(option + "=") and len(word) > len(option) + 1:
            return word[len(option) + 1:]
        if len(option) == 2 and word.startswith(option) and len(word) > 2:
            return word[2:].lstrip("=")
    return word


def code_names_file(command, calls):
    """Does code the shell runs (interpreter -c/--eval, eval, piped-in text, interpreter heredocs) name a settings file?"""
    for words in calls:
        program = program_words(words)
        head = program[0] if program else ""
        if INTERPRETER.match(head):
            code = head == "eval" or any(CODE_FLAG.match(arg) for arg in program[1:])
            if (code and names_settings_file(" ".join(program[1:]))) or ("|" in command and names_settings_file(command)):
                return True
    return any(INTERPRETER_WORD.search(m.group(1)) and names_settings_file(m.group(5)) for m in HEREDOC.finditer(command))


def script_run_names_file(calls, cwd):
    """Does the command name a settings file outside exempt prose and also run a script file (interpreter FILE, source, ./x)?"""
    named = runs = False
    for words, _, _, _ in tracked_calls(calls, cwd):
        skip, only_path = exempt_options(words)
        named = named or any(names_settings_file(w) for i, w in enumerate(words) if i not in skip | only_path)
        program = program_words(words)
        head = program[0] if program else ""
        first = next((w for w in words if w not in SHELL_WORDS and not re.match(r"^\w+=", w)), "")
        if head in ("source", ".") or first.startswith(("./", "../")):
            runs = True
        elif INTERPRETER.match(head) and head != "eval" and not any(CODE_FLAG.match(a) for a in program[1:]):
            runs = runs or any(not a.startswith("-") for a in program[1:])
    return named and runs


def substitute(word, env):
    """The word with known shell variables replaced by their values."""
    return re.sub(r"\$(?:\{(\w+)\}|(\w+))", lambda m: env.get(m.group(1) or m.group(2), m.group(0)), word)


def word_protected(part, cwd):
    """Does one shell word, resolved against cwd, name or reach a protected file?"""
    if word_names_file(part):
        return True
    if any(mark in part.replace("${HOME}", "").replace("$HOME", "") for mark in "$`"):
        return names_settings_file(part)
    if any(mark in part for mark in GLOB_CHARS):
        return glob_protected(part, cwd) or names_settings_file(part)
    return protected_path(part, cwd)


def tracked_calls(calls, cwd):
    """Yield (words, program, cwds, here) per call, with known variables substituted and cd and pushd followed."""
    env, cwds, here, prev, stack = {}, [cwd], cwd, cwd, []
    for words in calls:
        words = [substitute(w, env) for w in words]
        program = program_words(words)
        head = program[0] if program else ""
        if head == "popd" and stack:
            here = stack.pop()
            cwds.append(here)
        elif head in ("cd", "pushd"):
            target = next((a for a in program[1:] if a == "-" or not a.startswith("-")), "~")
            if not any(mark in target.replace("${HOME}", "").replace("$HOME", "") for mark in "$`" + GLOB_CHARS):
                if head == "pushd":
                    stack.append(here)
                here, prev = (prev if target == "-" else str(expand_path(target, here))), here
                cwds.append(here)
        for word in (words[1:] if head == "export" else words):
            found = re.match(r"^(\w+)=(.*)$", word)
            if found and (head == "export" or not program):
                env[found.group(1)] = found.group(2)
        yield words, program, cwds, here


WALKERS = {"grep": r"^(-[a-zA-Z]*[rR]|--(dereference-)?recursive|--directories=recurse)", "rg": None, "find": None,
           "du": None, "ls": r"^(-[a-zA-Z]*R|--recursive)", "xargs": None, "cat": None, "head": None, "tail": None}
WHOLE_TREE_ONLY = ("cat", "head", "tail")


def walker_reaches_tree(words, here):
    """Does a directory-walking call (grep -r, rg, find, du, ls -R, xargs) start in the Factotum home or clients?"""
    for i, word in enumerate(words):
        head, rest = word.rsplit("/", 1)[-1], words[i + 1:]
        if head not in WALKERS or head in WHOLE_TREE_ONLY or any(
                w not in SHELL_WORDS and not re.match(r"^\w+=", w) and w.rsplit("/", 1)[-1] not in WRAPPERS
                and not w.startswith("-") for w in words[:i]):
            continue
        if WALKERS[head] and not any(re.match(WALKERS[head], a) for a in rest):
            continue
        args = [a for a in rest if not a.startswith("-")]
        paths = args[1:] if head in ("grep", "rg") and not any(a in ("-e", "-f") for a in rest) else args
        if head == "find":
            paths = list(itertools.takewhile(lambda a: not a.startswith(("-", "(", "!")), rest))
        if not paths and head != "xargs":
            paths = ["."]
        home = expand_path(home_dir(), "/")
        for path in paths:
            real = expand_path(path, here)
            if not real.is_file() and (in_factotum_tree(real) or (head != "xargs" and inside(home, real))):
                return True
    return False


def shell_touches_protected(command, cwd):
    """Walk the shell words tracking cd and variables: does any word reach a protected file or the Factotum home?"""
    calls = shell_calls(command)
    if code_names_file(command, calls) or script_run_names_file(calls, cwd):
        return True
    for words, program, cwds, here in tracked_calls(calls, cwd):
        head = program[0] if program else ""
        if walker_reaches_tree(words, here):
            return True
        if head in ("ln", "mount", "tar") or (head in ("cp", "rsync") and any(RECURSIVE.match(a) for a in program[1:])):
            if any(not arg.startswith("-") and touches_home(arg, c) for arg in program[1:] for c in cwds):
                return True
        skip, only_path = exempt_options(words)
        for index, word in enumerate(words):
            if index in skip:
                continue
            for part in {word, REDIRECT.sub("", word), word.split("=", 1)[-1], re.split(r"[<>]", word)[-1]}:
                if not part:
                    continue
                if index in only_path:
                    part = option_value(part, ALL_FILE_OPTIONS)
                    if any(mark in part for mark in "$`"):
                        continue
                    if any(mark in part for mark in "*?["):
                        if any(glob_protected(part, c) for c in cwds):
                            return True
                    elif any(protected_path(part, c) for c in cwds):
                        return True
                elif any(word_protected(part, c) for c in cwds):
                    return True
    return False


def search_tool_reaches_tree(name, tool_input, cwd):
    """Does a Grep or Glob call search the Factotum home or the clients folder?"""
    base = str(expand_path(tool_input["path"] if isinstance(tool_input.get("path"), str) else ".", cwd))
    pattern = tool_input.get("pattern")
    home = expand_path(home_dir(), "/")
    spots = [Path(base)] + ([glob_prefix(pattern, base)] if name == "Glob" and isinstance(pattern, str) else [])
    return any(in_factotum_tree(spot) or inside(home, spot) for spot in spots)


def touches_protected(name, tool_input, cwd):
    """Does the call touch a protected settings path: a file tool path, or a shell word or redirect target?"""
    if not isinstance(tool_input, dict):
        return False
    if name.startswith("mcp__"):
        return names_settings_file(name + " " + json.dumps(tool_input))
    if name in ("Grep", "Glob") and (any(isinstance(tool_input.get(key), str) and names_settings_file(tool_input[key])
                                         for key in ("glob", "pattern")) or search_tool_reaches_tree(name, tool_input, cwd)):
        return True
    if any(isinstance(tool_input.get(key), str) and protected_path(tool_input[key], cwd) for key in FILE_PATH_KEYS):
        return True
    command = tool_input.get("command")
    return name == "Bash" and isinstance(command, str) and shell_touches_protected(command, cwd)


GIT_CONFIG_WRITERS = {"cp", "dd", "install", "ln", "mv", "rm", "tee", "truncate"}


def git_config_path(path, cwd):
    """Is the path a git config file (.git/config or a config.worktree), where the review marker could be forged?"""
    parts = [p.casefold() for p in expand_path(path, cwd).parts]
    return parts[-1:] == ["config.worktree"] or (parts[-2:] == [".git", "config"])


def touches_git_config(name, tool_input, cwd):
    """Does a file tool or a shell write (redirect, tee, sed -i, cp...) target a git config file?"""
    if not isinstance(tool_input, dict):
        return False
    if name in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        return any(isinstance(tool_input.get(key), str) and git_config_path(tool_input[key], cwd)
                   for key in FILE_PATH_KEYS)
    command = tool_input.get("command")
    if name != "Bash" or not isinstance(command, str):
        return False
    for words in shell_calls(command):
        program = program_words(words)
        head = program[0] if program else ""
        targets = []
        for i, word in enumerate(words):
            found = re.match(r"^\d*>+&?(.*)$", word)
            if found:
                targets.append(found.group(1) or (words[i + 1] if i + 1 < len(words) else ""))
        if head in GIT_CONFIG_WRITERS or (head in ("sed", "perl") and any(re.match(r"^-[a-zA-Z]*i", a) for a in program[1:])):
            targets += [a.split("=", 1)[-1] for a in program[1:] if not a.startswith("-")]
        if any(t and git_config_path(t, cwd) for t in targets):
            return True
    return False


def owner_deny(payload, owners):
    """Return a deny reason when the tool call reaches a blocked owner, else None."""
    if not isinstance(payload, dict):
        raise ValueError("hook payload is not a JSON object")
    name = str(payload.get("tool_name", ""))
    text = name + " " + json.dumps(payload.get("tool_input", {}))
    cwd = payload.get("cwd") or os.getcwd()
    if not isinstance(cwd, str):
        raise ValueError("cwd is not a string")
    if touches_protected(name, payload.get("tool_input", {}), cwd):
        return "the tool call touches a Factotum settings file. " + PROTECTED
    if not owners:
        return None
    owner = owner_match(text, owners)
    if owner:
        return "the tool call names the blocked owner %s" % owner
    if name == "Bash":
        owner = owner_match(remote_urls(cwd), owners)
        if owner:
            return "the git remote of %s names the blocked owner %s" % (cwd, owner)
    return None


# ---------- the outward guard: nothing leaves the machine without the user's yes ----------

READ_WORDS = {"aggregate", "analyze", "count", "describe", "discover", "fetch", "find", "get", "info", "list", "load",
              "lookup", "query", "read", "search", "show", "validate", "view", "whoami"}
WRITE_WORDS = {"add", "apply", "approve", "archive", "assign", "authenticate", "begin", "bulk", "cancel", "close",
               "comment", "complete", "connect", "copy", "create", "delete", "deploy", "disconnect", "edit", "forward",
               "generate", "import", "insert", "invite", "label", "mark", "merge", "move", "pin", "post", "publish",
               "purchase", "release", "remove", "rename", "replace", "reply", "resolve", "restore", "run",
               "save", "schedule", "send", "set", "share", "start", "stop", "submit", "transition", "trash", "update",
               "upload", "upsert", "write"}
# These mean a write wherever they stand in a tool name, as in get_or_create_user.
ALWAYS_WRITE = {"create", "delete", "remove", "replace", "send", "update", "upsert", "write"}
SHELLS = {"bash", "dash", "ksh", "sh", "zsh"}
SHELL_WORDS = {"!", "{", "do", "elif", "else", "if", "then", "until", "while"}
WRAPPERS = {"builtin", "bundle", "bunx", "command", "env", "exec", "find", "nice", "nohup", "npx", "stdbuf", "sudo",
            "time", "timeout", "xargs"}
JS_TOOLS = {"npm", "pnpm", "yarn", "bun"}
# Programs whose first plain word decides: installs, publishes, infrastructure changes and migrations.
OUTWARD_VERBS = dict({tool: {"add", "ci", "i", "install", "publish", "update", "upgrade"} for tool in JS_TOOLS}, **{
    "alembic": {"downgrade", "upgrade"}, "brew": {"install", "reinstall", "uninstall", "upgrade"},
    "cargo": {"add", "install", "publish"}, "cdk": {"deploy", "destroy"}, "docker": {"push"},
    "factotum": {"upgrade"}, "factotum-beta": {"upgrade"}, "factotum.py": {"upgrade"}, "fct": {"upgrade"},
    "fct-beta": {"upgrade"}, "flyway": {"clean", "migrate"}, "gem": {"install", "push"}, "go": {"get", "install"},
    "helm": {"install", "push", "rollback", "uninstall", "upgrade"},
    "kubectl": {"apply", "create", "delete", "drain", "edit", "exec", "patch", "replace", "rollout", "scale", "set"},
    "liquibase": {"rollback", "update"}, "pip": {"install"}, "pip3": {"install"}, "podman": {"push"},
    "poetry": {"add", "install", "publish"}, "terraform": {"apply", "destroy", "import"},
    "tofu": {"apply", "destroy", "import"}, "twine": {"upload"}, "uv": {"add", "publish", "sync"}})
MIGRATORS = {"artisan", "knex", "manage.py", "php", "prisma", "python", "python3", "rails", "rake", "sequelize",
             "sequelize-cli", "typeorm"}
MIGRATION = re.compile(r"^(db:)?migrate(:.*)?$|^migration:run$")
KNOWN_PROGRAMS = (SHELLS | set(OUTWARD_VERBS) | MIGRATORS | {"aws", "curl", "eval", "gh", "git", "glab", "wget"})
# Options that take a separate value, so the value is not mistaken for the subcommand.
VALUED = {"-C", "-c", "-F", "-R", "-n", "-w", "--ca-bundle", "--cli-binary-format", "--cli-connect-timeout",
          "--cli-read-timeout", "--color", "--context", "--cwd", "--dir", "--endpoint-url", "--exec-path", "--filter",
          "--git-dir", "--hostname", "--kubeconfig", "--namespace", "--output", "--prefix", "--profile", "--query",
          "--region", "--repo", "--work-tree", "--workspace"}
FORGE_READS = {"checkout", "checks", "clone", "diff", "download", "list", "status", "view", "watch"}
AWS_READS = re.compile(r"^(batch-get|describe|filter|get|head|help|list|lookup|ls|query|scan|search|start-query|tail"
                       r"|wait)(-|$)")
HEREDOC = re.compile(r"^([^\n]*?)(?<!<)<<(?!<)-?[ \t]*(['\"\\]?)([A-Za-z_]\w*)['\"]?([^\n]*)\n(.*?)^[ \t]*\3[ \t]*"
                     r"(?=\n|\)|\Z)", re.M | re.S)
SHELL_LINE = re.compile(r"(^|[\s;|&/])(ba|da|k|z)?sh(\s|$)")
CURL_FLAGS = "[#0-9OSfgikLlNnsv]*"
LOCAL_URL = re.compile(r"^(https?://)?(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])([:/]|$)")


def shell_calls(text):
    """Split shell text into calls (lists of words), including those in $(...), backticks and heredocs."""
    inner = []

    def cut(match):
        before, quoted, _, after, body = match.groups()
        if SHELL_LINE.search(before + " " + after):
            inner.append(body)
        elif not quoted:
            inner.append('"%s"' % body.replace('"', ""))  # plain text, but $(...) in it still runs
        return before + after

    text = HEREDOC.sub(cut, text)
    calls, words, word, quote, i = [], [], None, "", 0
    while i < len(text):
        char = text[i]
        if quote == "'":
            quote, word = ("", word) if char == "'" else (quote, word + char)
        elif char == "\\":
            i += 1
            if text[i:i + 1] != "\n":
                word = (word or "") + text[i:i + 1]
        elif char == "`":
            end = text.find("`", i + 1)
            end = len(text) if end < 0 else end
            inner.append(text[i + 1:end])
            word, i = (word or "") + "`", end
        elif text.startswith("$(", i):
            end, depth = i + 2, 1
            while end < len(text) and depth:
                depth += {"(": 1, ")": -1}.get(text[end], 0)
                end += 1
            inner.append(text[i + 2:end if depth else end - 1])
            word, i = (word or "") + "$", end - 1
        elif quote:
            quote, word = ("", word) if char == quote else (quote, word + char)
        elif char in "'\"":
            quote, word = char, word or ""
        elif char == "#" and word is None:
            end = text.find("\n", i)
            i = (len(text) if end < 0 else end) - 1
        elif char in " \t\r" or (char in ";&|()\n" and not (char == "&" and (word or "").endswith(">"))):
            if word is not None:
                words.append(word)
            word = None
            if char not in " \t\r" and words:
                calls.append(words)
                words = []
        else:
            word = (word or "") + char
        i += 1
    if word is not None:
        words.append(word)
    if words:
        calls.append(words)
    for part in inner:
        calls += shell_calls(part)
    return calls


def program_words(words):
    """The program that runs and its arguments, past assignments, shell keywords and wrappers such as sudo."""
    for i, word in enumerate(words):
        name = word.rsplit("/", 1)[-1]
        if name in WRAPPERS:
            rest = words[i + 1:]
            if name == "command" and rest[:1] in (["-v"], ["-V"]):
                return []  # only looks the program up
            return next((program_words(rest[j:]) for j, w in enumerate(rest)
                         if w.rsplit("/", 1)[-1] in KNOWN_PROGRAMS), [])
        if word not in SHELL_WORDS and not re.match(r"^\w+=", word):
            return [name] + words[i + 1:]
    return []


def plain_words(args):
    """The arguments that are not options or option values."""
    out, skip = [], False
    for arg in args:
        if skip:
            skip = False
        elif arg.startswith("-"):
            skip = arg in VALUED
        else:
            out.append(arg)
    return out


def python_script(args):
    """The index of the script in a python call's arguments, read by Python's option rules, or None."""
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--":
            return i + 1 if i + 1 < len(args) else None
        if arg == "-" or not arg.startswith("-"):
            return None if arg == "-" else i
        if arg.startswith("--"):
            i += 2 if arg == "--check-hash-based-pycs" else 1
            continue
        letters = arg[1:]
        taken = next((n for n, c in enumerate(letters) if c in "cmWX"), None)
        i += 2 if taken is not None and taken == len(letters) - 1 else 1
    return None


def forge_api_write(args):
    """Is this `gh api` or `glab api` call anything but a GET? Fields without a method make it a POST."""
    method, fields = None, False
    for i, arg in enumerate(args):
        found = re.match(r"^(?:-X|--method)=?(.*)$", arg)
        if found:
            method = found.group(1) or (args[i + 1] if i + 1 < len(args) else "")
        fields = fields or bool(re.match(r"^(-f|-F|--field|--raw-field|--input)", arg))
    return method.upper() != "GET" if method is not None else fields


def http_write(args):
    """Does this curl or wget call send a write to anything but this machine?"""
    method, data, get, local, remote = None, False, False, False, False
    for i, arg in enumerate(args):
        found = re.match(r"^(?:-%sX|--request|--method)=?(.*)$" % CURL_FLAGS, arg)
        if found:
            method = found.group(1) or (args[i + 1] if i + 1 < len(args) else "")
        elif re.match(r"^(-%sG|--get)$" % CURL_FLAGS, arg):
            get = True
        elif re.match(r"^(-%s[dFT]|--data|--form|--json|--upload-file|--post-|--body-)" % CURL_FLAGS, arg):
            data = True
        elif LOCAL_URL.match(arg):
            local = True
        elif re.match(r"^https?://", arg):
            remote = True
    write = method.upper() not in ("GET", "HEAD", "OPTIONS") if method is not None else data and not get
    return write and (remote or not local)


def git_reason(args):
    """Why this git call needs the user: it pushes, or throws work away."""
    words = plain_words(args)
    sub = words[0] if words else ""
    rest = args[args.index(sub) + 1:] if sub else []
    if sub in ("push", "send-pack") or (sub in ("lfs", "subtree") and "push" in words[1:2]):
        return "git push"
    if sub == "branch" and any(re.match(r"^(-[a-zA-Z]*[dD]|--delete)$", a) for a in rest):
        return "deleting a branch"
    if sub == "worktree" and "remove" in words[1:2]:
        return "removing a worktree"
    if sub == "reset" and "--hard" in rest:
        return "throwing away local changes"
    if sub == "clean" and any(re.match(r"^(-[a-zA-Z]*f|--force)", a) for a in rest):
        return "deleting untracked files"
    return None


def call_reason(words):
    """Why one shell call needs the user's yes, or None."""
    if not words:
        return None
    program, args = words[0], words[1:]
    plain = plain_words(args)
    first = plain[0] if plain else ""
    if program in SHELLS:
        at = next((i for i, a in enumerate(args) if re.match(r"^-[a-zA-Z]*c$", a)), None)
        return shell_reason(" ".join(args[at + 1:at + 2])) if at is not None else None
    if program == "eval":
        return shell_reason(" ".join(args))
    if program == "git":
        return git_reason(args)
    if program in ("gh", "glab"):
        if first == "api":
            return "a write through %s api" % program if forge_api_write(args) else None
        if len(plain) < 2 or first in ("help", "search") or plain[1] in FORGE_READS:
            return None
        return "%s %s %s" % (program, first, plain[1])
    if program == "aws":
        if len(plain) < 2 or first in ("configure", "help", "sso") or AWS_READS.match(plain[1]):
            return None
        return "aws %s %s" % (first, plain[1])
    if program in ("curl", "wget"):
        return "an HTTP write" if http_write(args) else None
    is_python = re.fullmatch(r"python(3(\.\d+)?t?)?", program) is not None
    if is_python and "-m" in args:
        return call_reason(args[args.index("-m") + 1:])
    script = python_script(args) if is_python else None
    if script is not None and args[script].rsplit("/", 1)[-1] == "factotum.py":
        return call_reason(["factotum.py"] + args[script + 1:])
    if program in MIGRATORS and (any(MIGRATION.match(a) for a in plain)
                                 or (program == "prisma" and plain[:2] == ["db", "push"])):
        return "a database migration"
    if first in OUTWARD_VERBS.get(program, ()) or (
            program == "yarn" and not plain and not {"--version", "-v", "--help", "-h"}.intersection(args)):
        return "%s %s" % (program, first or "install")
    if program in JS_TOOLS or program in ("docker", "podman", "poetry", "uv"):  # yarn prisma, docker exec app npm
        return next((call_reason(args[i:]) for i, a in enumerate(args) if a in KNOWN_PROGRAMS), None)
    return None


def shell_reason(command):
    """Why this shell text needs the user's yes (the first call that does), or None."""
    return next((why for why in (call_reason(program_words(words)) for words in shell_calls(command)) if why), None)


def connector_reason(tool, allowed):
    """Why this connector tool needs the user's yes: its name says it writes, or does not say it reads."""
    if any(fnmatch.fnmatchcase(tool, pattern) for pattern in allowed):
        return None
    words = [w.lower() for w in re.split(r"[_\-\s]+|(?<=[a-z])(?=[A-Z])", tool.split("__")[-1])]
    verb = next((w for w in words if w in READ_WORDS or w in WRITE_WORDS), "")
    if verb in READ_WORDS and not ALWAYS_WRITE.intersection(words):
        return None
    return "%s (it may change something outside this machine)" % tool


def outward_reason(payload, allowed):
    """Why this tool call leaves the machine or is hard to undo, or None."""
    name = str(payload.get("tool_name", ""))
    if name.startswith("mcp__"):
        return connector_reason(name, allowed)
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    return shell_reason(command) if isinstance(command, str) else None


def git_out(where, *args):
    """Run git in where with a 2 s limit; the exit code and its output."""
    done = subprocess.run(["git", "-C", where, *args], capture_output=True, text=True, timeout=2,
                          env=dict(os.environ, LC_ALL="C"))
    return done.returncode, done.stdout.strip()


PUSH_VALUED = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}


def push_branches(args, where):
    """The local branches a git push or send-pack (its arguments, after the program) sends; an error text instead."""
    at, skip, plain = None, False, []
    for i, arg in enumerate(args):
        if skip:
            skip = False
        elif arg.startswith("-"):
            skip = arg in VALUED
        else:
            at = i
            break
    sub = args[at] if at is not None else ""
    rest = args[at + (2 if sub in ("lfs", "subtree") else 1):] if at is not None else []
    skip = False
    for arg in rest:
        if skip:
            skip = False
        elif arg.startswith("-"):
            skip = arg in PUSH_VALUED
        else:
            plain.append(arg)
    refs = plain if any(a == "--repo" or a.startswith("--repo=") for a in rest) else plain[1:]
    if {"--all", "--mirror", "--branches"}.intersection(rest):
        code, listed = git_out(where, "for-each-ref", "--format=%(refname:short)", "refs/heads")
        return [b for b in listed.split("\n") if b] if code == 0 else "the push sends every branch but they cannot be listed"
    if {"--delete", "-d"}.intersection(rest) or ("--tags" in rest and not refs):
        return []
    branches, tag = [], False
    for ref in refs:
        if tag or ref.startswith(("refs/tags/", ":", "+:")):
            tag = False
        elif ref == "tag":
            tag = True
        else:
            branches.append(ref.split(":")[0].lstrip("+").removeprefix("refs/heads/"))
    if not refs:
        branches = ["HEAD"]
    return branches


def marker_problem(where, branch):
    """Why this branch has no valid review marker, or None."""
    if branch == "HEAD":
        code, branch = git_out(where, "symbolic-ref", "--short", "HEAD")
        if code != 0:
            return "the push has no branch to check for a review marker (detached HEAD?)"
    if branch.startswith("chore/archive-"):
        return None
    command_hint = ('After the code review and security review, run: git config branch.%s.fct-reviewed '
                    '"$(git rev-parse HEAD) <base>"' % branch)
    code, marker = git_out(where, "config", "--get", "branch.%s.fct-reviewed" % branch)
    sha = marker.split(" ")[0]
    if code != 0 or not re.fullmatch(r"[0-9a-f]{7,64}", sha):
        return "branch %s has no review marker. %s" % (branch, command_hint)
    if git_out(where, "merge-base", "--is-ancestor", sha, "refs/heads/" + branch)[0] != 0:
        return "the review marker of branch %s is not an ancestor of it. %s" % (branch, command_hint)
    return None


def push_gate(command, cwd):
    """Why the lead's git push has no review marker yet for one of its branches, or None when exempt or reviewed."""
    for words in shell_calls(command):
        words = program_words(words)
        if words[:1] != ["git"] or git_reason(words[1:]) != "git push":
            continue
        args = words[1:]
        where = os.path.join(cwd, args[args.index("-C") + 1]) if "-C" in args and args.index("-C") + 1 < len(args) else cwd
        branches = push_branches(args, where)
        if isinstance(branches, str):
            return branches
        for branch in branches:
            problem = marker_problem(where, branch)
            if problem:
                return problem
    return None


def git_config_word(word, cwd):
    """Does a shell word, with globs expanded, name a git config file?"""
    for part in {word, REDIRECT.sub("", word), word.split("=", 1)[-1], re.split(r"[<>]", word)[-1]}:
        if any(mark in part for mark in GLOB_CHARS):
            pattern = os.path.join(cwd, expand_home(part))
            if any(git_config_path(m, "/") for m in glob.glob(case_pattern(pattern)) + glob.glob(pattern)):
                return True
        elif part and git_config_path(part, cwd):
            return True
    return False


def marker_write(command, cwd):
    """Does this shell text run git config on a review marker key, edit git config, or pull in an include?"""
    for words, program, cwds, _ in tracked_calls(shell_calls(command), cwd):
        if program[:1] == ["git"] and "config" in plain_words(program[1:])[:1]:
            for word in (w.casefold() for w in program[1:]):
                if (word.endswith(".fct-reviewed") or word.startswith("include")
                        or word in ("-e", "--edit", "-f", "--file", "--worktree") or word.startswith(("--file=", "--edit="))):
                    return True
        if any(git_config_word(w, c) for w in words for c in cwds):
            return True
    return False


def marker_forgery(command):
    """Could this Bash text forge the review marker: it names the key or a git config file, or runs git config in -c code?"""
    lowered = command.casefold()
    if any(mark in lowered for mark in (".fct-reviewed", ".git/config", "config.worktree")):
        return True
    for words in shell_calls(command):
        program = program_words(words)
        head = program[0] if program else ""
        if (head == "eval" or (INTERPRETER.match(head) and any(CODE_FLAG.match(a) for a in program[1:]))) and \
                re.search(r"git\s+config", " ".join(program[1:]).casefold()):
            return True
    return False


def run_guard(client):
    """Read a PreToolUse payload on stdin and print a deny or, for the lead's outward calls, a prompt to the user."""
    decision = "deny"
    try:
        if not CLIENT_NAME.match(client):
            raise ValueError("invalid client name '%s'" % client)
        paths = [home_dir() / SETTINGS_FILE, home_dir() / "clients" / client / SETTINGS_FILE]
        owners = []
        for path in paths:
            owners += owner_list(path)
        payload = json.loads(sys.stdin.read())
        reason = owner_deny(payload, owners)
        tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
        if not reason and payload.get("tool_name") in ("Agent", "Task"):
            base = home_dir()
            roles = {p.stem for d in (Path(__file__).parent / "sub_agents", base / "roles",
                                      base / "clients" / client / "roles") if d.is_dir()
                     for p in d.glob("*.md")} - {"RULES"}
            first = str(tool_input.get("prompt") or "").split("\n", 1)[0]
            if tool_input.get("name"):
                reason = ("a named agent stays alive after its job, so launch helpers without a name "
                          "(leave the name field out)")
            elif tool_input.get("subagent_type") in roles and not re.match(
                    r"subagent: \S+ / repo: (\S+|-) / change: (\S+|-) / task( [\w.]+)?: .+", first):
                reason = ("a role brief starts with the header line 'subagent: <name> / repo: <repo or -> / "
                          "change: <change or -> / task: <text>' (or 'task <n>: <text>')")
        command = tool_input.get("command") if isinstance(tool_input.get("command"), str) else ""
        cwd = str(payload.get("cwd") or os.getcwd())
        tool = str(payload.get("tool_name"))
        if not reason and payload.get("agent_id") and (
                marker_write(command, cwd) or marker_forgery(command) or touches_git_config(tool, tool_input, cwd)):
            reason = "only the lead records the review marker (a .fct-reviewed git config key) or edits git config"
        if reason:
            reason += ". Do not retry or work around it."
        else:
            reason = outward_reason(payload, next(v for k, v, _ in resolve(client) if k == "guard_allow"))
            if reason and payload.get("agent_id"):
                reason += (" is for the lead, with the user's yes. Do not retry or work around it: put the exact "
                           "action you wanted in your report")
            elif reason:
                decision, reason = "ask", reason + " needs your yes"
                gate = push_gate(command, cwd) if "git push" in reason else None
                if gate:
                    decision, reason = "deny", gate + ". Do not retry or work around it"
        if not reason:
            return 0
    except BaseException as err:
        reason = "the guard hit an error (%s: %s), so it denies. Do not retry." % (type(err).__name__, err)
    try:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": decision,
            "permissionDecisionReason": "%s %s: %s" % ("Blocked by" if decision == "deny" else "Asked by",
                                                       NAME, reason)}}))
        sys.stdout.flush()
        return 0
    except BaseException:
        print(reason, file=sys.stderr)
        return 2


def main(argv):
    """Run the command line; return the exit code."""
    args = list(argv)
    if not args:
        return list_clients()
    if args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    if args[0] in ("--version", "version"):
        print("Factotum " + package_version())
        return 0
    if args[0] == "hook" and len(args) == 2:
        return run_guard(args[1])
    if args[0] == "setup" and len(args) == 1:
        return setup_command()
    if args[0] == "use":
        return use_command(args[1:])
    if args[0] == "upgrade":
        return upgrade_command(args[1:])
    if args[0] in ("list", "switch"):
        if len(args) != (2 if args[0] == "list" else 3):
            print("usage: %s.py list <client> | switch <client> <change>" % NAME, file=sys.stderr)
            return 2
        if not CLIENT_NAME.match(args[1]) or not (home_dir() / "clients" / args[1]).is_dir():
            print("No client '%s'. Create it with: %s client --new %s" % (args[1], NAME, args[1]), file=sys.stderr)
            return 1
        try:
            return list_command(args[1]) if args[0] == "list" else switch_command(args[1], args[2])
        except SettingsError as err:
            print(err, file=sys.stderr)
            return 1
    if args[0] == "status-line" and len(args) == 2:
        return status_line(args[1])
    if args[0] == "connector-state" and len(args) == 2:
        ok = CLIENT_NAME.match(args[1]) and (home_dir() / "clients" / args[1]).is_dir()
        return connector_state(args[1]) if ok else (print("{}") or 0)
    if args[0] == "client":
        return client_command(args[1:])
    if args[0] == "config" and len(args) == 2:
        if not CLIENT_NAME.match(args[1]) or not (home_dir() / "clients" / args[1]).is_dir():
            print("No client '%s'. Create it with: %s client --new %s" % (args[1], NAME, args[1]), file=sys.stderr)
            return 1
        try:
            show_config(args[1])
        except SettingsError as err:
            print(err, file=sys.stderr)
            return 1
        return 0
    if args[0] not in RESERVED and (len(args) == 1 or (len(args) == 2 and args[1] == "fresh")):
        return launch(args[0], len(args) == 2)
    if args[0] == "setup":
        print("usage: factotum.py setup (takes no arguments)", file=sys.stderr)
        return 2
    print("usage: factotum.py <client> [fresh] | config <client> | list <client> | switch <client> <change> | setup | use | upgrade", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
